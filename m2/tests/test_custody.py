import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from m1 import consumer
from m2.admission import ART, GatewayError
from m2.store import publish_new, Store


class Custody(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.source = self.base / "source"
        self.scenario = consumer.construct(ART, self.source)
        self.context = self.source / "context.json"
        self.context.write_text('{"facts":[],"decisions":[],"issues":[]}')
        self.store = Store(self.base / "private", os.environ["M1_CORE"])
        self.sid = self.store.create()["session"]

    def submit(self, parent=None):
        return self.store.submit(self.sid, parent, self.source)["revision"]

    def test_persistence_isolation_conflicts_and_tamper(self):
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(self.submit) for _ in range(2)]
        self.assertEqual(sum(f.exception() is None for f in jobs), 1)
        self.assertEqual([f.exception().code for f in jobs if f.exception()], ["CONFLICT"])
        rev = next(f.result() for f in jobs if not f.exception())
        with self.assertRaisesRegex(GatewayError, "duplicate"):
            self.submit(rev)
        other = self.store.create()["session"]
        rev2 = self.store.submit(other, None, self.source)["revision"]
        self.assertNotEqual(rev, rev2)
        with self.store.locked(other) as j, self.assertRaisesRegex(GatewayError, "unknown"):
            j.snapshot(rev)
        reopen = Store(self.base / "private", os.environ["M1_CORE"])
        with reopen.locked(self.sid) as j:
            path, bound, _ = j.snapshot(rev)
        self.scenario.write_text("# author edited after submission")
        with reopen.locked(self.sid) as j:
            self.assertEqual(j.snapshot(rev)[1], bound)
        (path / "workspace/scenarios/review.yaml").write_text("# changed")
        with self.assertRaisesRegex(GatewayError, "changed"), reopen.locked(self.sid):
            pass

    def test_new_destination_created_after_precheck(self):
        stage = self.base / "ready"
        stage.mkdir()
        (stage / "payload").write_text("prepared")
        dest = self.base / "destination"
        self.assertFalse(dest.exists())
        # A concurrent creator reserved even an empty directory after precheck.
        subprocess.run(["mkdir", str(dest)], check=True)
        ino = dest.stat().st_ino
        with self.assertRaisesRegex(GatewayError, "destination exists"):
            publish_new(stage, dest)
        self.assertEqual(dest.stat().st_ino, ino)
        self.assertEqual(list(dest.iterdir()), [])
        self.assertEqual((stage / "payload").read_text(), "prepared")

    def test_interrupted_submit_and_restart(self):
        code = ("from m2.store import publish_new, Store; import os, sys; "
                "Store(sys.argv[1], os.environ['M1_CORE']).submit(sys.argv[2], None, sys.argv[3])")
        for point, expected in (("submit-before", 0), ("submit-after", 1)):
            proc = subprocess.run([sys.executable, "-c", code, self.store.root, self.sid, self.source],
                                  env=dict(os.environ, M2_TEST_INTERRUPT=point))
            self.assertEqual(proc.returncode, 86)
            with self.store.locked(self.sid) as j:
                self.assertEqual(len(j.events), expected)
                self.assertEqual(len(list(j.objects.iterdir())), expected)

    def test_rejections_leave_history_unchanged(self):
        rev = self.submit()
        native = self.scenario.read_bytes()
        original = self.context.read_bytes()
        cases = [
            (self.scenario, b"x: &a 1\ny: *a"), (self.scenario, b"!!str bad"),
            (self.scenario, b"mission: {path: ../mission, path: ../mission}"),
            (self.scenario, b"mission: {path: ../../elsewhere}"),
            (self.scenario, b"[" * 33 + b"]" * 33), (self.scenario, b"#" * 131073),
            (self.context, b'{"a":1,"a":2}'), (self.context, b'{"x":NaN}'),
            (self.context, b'{"x":1e9999}'), (self.context, b" " * 65537),
            (self.context, b"[" * 33 + b"]" * 33),
            (self.context, b'{"facts":[],"decisions":[],"issues":[],"accepted":true}'),
        ]
        for path, data in cases:
            with self.subTest(data=data[:30]):
                path.write_bytes(data)
                with self.assertRaises(GatewayError) as err:
                    self.submit(rev)
                self.assertEqual(err.exception.code, "PREFLIGHT")
                path.write_bytes(native if path == self.scenario else original)
        for p in (self.source / "receipt.json", self.source / "mission/extra.yaml"):
            p.touch()
            with self.assertRaises(GatewayError):
                self.submit(rev)
            p.unlink()
        for kind in ("fifo", "symlink", "directory", "hardlink"):
            p = self.scenario.with_name("bad.yaml")
            if kind == "fifo":
                os.mkfifo(p)
            elif kind == "symlink":
                p.symlink_to(self.context)
            elif kind == "directory":
                p.mkdir()
            else:
                os.link(self.scenario, p)
            with self.assertRaises(GatewayError):
                self.submit(rev)
            p.rmdir() if kind == "directory" else p.unlink()
        alias = self.base / "alias"
        alias.symlink_to(self.base)
        for path in (alias / "source", self.source / ".." / "source"):
            with self.assertRaises(GatewayError):
                self.store.submit(self.sid, rev, path)
        for count, size in ((32, 0), (9, 127000)):
            for n in range(count):
                self.scenario.with_name(f"x{n}.yaml").write_bytes(native + b"#" + b"x" * size)
            with self.assertRaises(GatewayError):
                self.submit(rev)
            for p in self.scenario.parent.glob("x*.yaml"):
                p.unlink()
        with self.store.locked(self.sid) as j:
            self.assertEqual(list(j.events), [rev])
            receipt = json.loads((j.path / "last-rejection.json").read_bytes())
            self.assertEqual((receipt["code"], receipt["predecessor"]), ("PREFLIGHT", rev))
