"""Hash-linked per-session event store. All reachable mutations occur under flock."""
from contextlib import contextmanager
import ctypes
import errno
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import uuid

from m1 import contract
from m2.admission import acquire, acquire_file, directory, ART, CONTRACT, GatewayError, require

HEX = re.compile("[0-9a-f]{64}")
SID = re.compile("[0-9a-f]{32}")


def stored_bytes(path, limit):
    try:
        with directory(path.parent) as fd:
            return acquire_file(fd, path.name, limit)
    except (ValueError, OSError) as exc:
        raise GatewayError("INTEGRITY", "unsafe or unreadable custody entry") from exc


def sync(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def flush_tree(root):
    for base, _, files in os.walk(root, topdown=False):
        for name in files:
            sync(Path(base) / name)
        sync(base)


def publish_new(src, dst):
    libc = ctypes.CDLL(None, use_errno=True)
    rename = libc.renameat2
    if rename(-100, os.fsencode(src), -100, os.fsencode(dst), 1):
        err = ctypes.get_errno()
        if err in (errno.EEXIST, errno.ENOTEMPTY):
            raise GatewayError("CONFLICT", "destination exists")
        raise OSError(err, os.strerror(err))
    sync(dst.parent)


def private(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
            and info.st_mode & 0o077 == 0, "CONFIG", "private operator directory required")


def fault(point):
    """Process-death hook configured solely by the operator's test environment."""
    if os.environ.get("M2_TEST_INTERRUPT") == point:
        os._exit(86)


def index_for(core):
    index = contract.verify(ART, core)
    require(index["content_sha256"] == CONTRACT, "CONFIG", "unexpected contract identity")
    return index


class Store:
    def __init__(self, root, core):
        self.root = Path(os.path.abspath(root))
        self.core = Path(core).resolve()
        self.root.mkdir(mode=0o700, exist_ok=True)
        private(self.root)

    def create(self):
        session = uuid.uuid4().hex
        with tempfile.TemporaryDirectory(dir=self.root, prefix=".init-") as temp:
            path = Path(temp) / session
            path.mkdir(mode=0o700)
            (path / "objects").mkdir()
            (path / "lock").touch()
            (path / "HEAD").write_text("null\n")
            flush_tree(path)
            publish_new(path, self.root / session)
        return {"session": session}

    @contextmanager
    def locked(self, session):
        require(isinstance(session, str) and SID.fullmatch(session), "REQUEST", "invalid session")
        path = self.root / session
        require(path.is_dir(), "MISSING", "unknown session")
        private(path)
        with (path / "lock").open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            journal = Journal(path)
            yield journal

    def submit(self, session, predecessor, source):
        index = index_for(self.core)
        with self.locked(session) as j:
            require(not j.accepted and predecessor == j.current, "CONFLICT", "closed or stale predecessor")
            with j.stage() as stage:
                try:
                    bound = acquire(source, stage, index)
                except GatewayError as exc:
                    # One bounded, operator-private transport receipt outside the event chain.
                    receipt = {"session": session, "predecessor": predecessor,
                               "code": exc.code, "reason": str(exc)}
                    scratch = stage / "rejection.json"
                    scratch.write_bytes(contract.encode(receipt))
                    sync(scratch)
                    os.replace(scratch, j.path / "last-rejection.json")
                    sync(j.path)
                    raise
                raw = contract.digest((stage / "context.json").read_bytes())
                if predecessor:
                    last = j.events[predecessor]
                    require((bound, raw) != (last["bound"], last["context_bytes_sha256"]),
                            "CONFLICT", "duplicate current submission")
                rev = j.append(stage, "submit", predecessor=predecessor, bound=bound,
                               context_bytes_sha256=raw)
                return {"session": session, "revision": rev, "predecessor": predecessor}


class Journal:
    def __init__(self, path):
        self.path = path
        self.objects = path / "objects"
        self.events = {}
        self.current = self.accepted = None
        try:
            self.head = json.loads(stored_bytes(path / "HEAD", 80))
            key = self.head
            while key is not None:
                require(isinstance(key, str) and HEX.fullmatch(key) and key not in self.events,
                        "INTEGRITY", "invalid event link")
                raw = stored_bytes(self.objects / key / "event.json", 8 << 20)
                require(contract.digest(raw) == key, "INTEGRITY", "event digest mismatch")
                event = json.loads(raw)
                require(event["session"] == path.name, "INTEGRITY", "session mismatch")
                self.events[key] = event
                key = event["previous"]
            self.events = dict(reversed(self.events.items()))
            for key, event in self.events.items():
                if event["kind"] == "submit":
                    require(event["predecessor"] == self.current, "INTEGRITY", "broken revision chain")
                    self.current = key
                    self.snapshot(key)
                if event["kind"] == "accept":
                    self.accepted = key
            # Reclaim only recognized uncommitted publication debris under the lock.
            for obj in self.objects.iterdir():
                if obj.name not in self.events and (HEX.fullmatch(obj.name) or obj.name.startswith(".stage-")):
                    shutil.rmtree(obj)
            (path / ".next").unlink(missing_ok=True)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            raise GatewayError("INTEGRITY", "unreadable custody record") from exc

    def snapshot(self, revision):
        event = self.events.get(revision)
        require(event and event["kind"] == "submit", "MISSING", "unknown session revision")
        path = self.objects / revision
        raw = stored_bytes(path / "context.json", 65536)
        bound = event["bound"]
        require(contract.digest(raw) == event["context_bytes_sha256"] and
                contract.identity(json.loads(raw)) == bound["context_sha256"], "INTEGRITY", "context changed")
        verify_files(path / "workspace", bound["files"])
        return path, bound, json.loads(raw)

    @contextmanager
    def stage(self):
        with tempfile.TemporaryDirectory(dir=self.objects, prefix=".stage-") as temp:
            yield Path(temp)

    def append(self, stage, kind, **data):
        event = dict(session=self.path.name, previous=self.head, kind=kind, **data)
        raw = contract.encode(event)
        key = contract.digest(raw)
        (stage / "event.json").write_bytes(raw)
        flush_tree(stage)
        publish_new(stage, self.objects / key)
        fault(kind + "-before")
        tip = self.path / ".next"
        tip.write_text(json.dumps(key) + "\n")
        sync(tip)
        os.replace(tip, self.path / "HEAD")
        sync(self.path)
        fault(kind + "-after")
        return key

    def record(self, kind, **data):
        with self.stage() as stage:
            return self.append(stage, kind, **data)


def verify_files(root, files):
    require(not root.is_symlink() and {p.name for p in root.iterdir()} == {"mission", "scenarios"},
            "INTEGRITY", "workspace layout changed")
    actual = []
    for folder in ("mission", "scenarios"):
        directory = root / folder
        require(not directory.is_symlink() and directory.is_dir(), "INTEGRITY", "directory changed")
        for p in sorted(directory.iterdir()):
            info = p.lstat()
            require(stat.S_ISREG(info.st_mode) and info.st_size <= 131072, "INTEGRITY", "file type changed")
            actual.append({"path": folder + "/" + p.name, "sha256": contract.digest(p.read_bytes())})
    require(actual == files, "INTEGRITY", "workspace bytes or paths changed")
