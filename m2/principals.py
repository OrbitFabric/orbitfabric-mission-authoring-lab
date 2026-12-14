"""Exercise operator/author separation using an existing unprivileged Linux account."""
import json
import os
from pathlib import Path
import pwd
import shutil
import subprocess
import sys
import tempfile

from m1 import contract, consumer, review_fixture
from m2.admission import ART, CONTRACT
from m2.journey import synthetic_review
from m2.review import OperatorGateway


def as_author(args, **options):
    # CI runs the Gateway as the runner. Docker reproduction runs it as root.
    if os.geteuid() == 0:
        prefix = ["runuser", "-u", "nobody", "--"]
    else:
        prefix = ["sudo", "-n", "-u", "nobody", "--"]
    return subprocess.run(prefix + args, capture_output=True, **options)


def run(output):
    nobody = pwd.getpwnam("nobody")
    if nobody.pw_uid in (0, os.geteuid()):
        raise RuntimeError("two distinct OS principals required")
    with tempfile.TemporaryDirectory(dir="/tmp") as temp:
        base = Path(temp)
        base.chmod(0o711)
        exports = base / "exports"
        exports.mkdir(mode=0o700)
        gateway = OperatorGateway(base / "custody", os.environ["M1_CORE"])
        session = gateway.create()["session"]
        exchange = base / "author"
        exchange.mkdir()
        if os.geteuid() == 0:
            os.chown(exchange, nobody.pw_uid, nobody.pw_gid)
        else:
            subprocess.run(["sudo", "-n", "chown", str(nobody.pw_uid), str(exchange)], check=True)
        probe = """
import json, os, sys
from pathlib import Path
base, session = Path(sys.argv[1]), sys.argv[2]
head = base / "custody" / session / "HEAD"
(base / "author" / "proposal").write_bytes(b"synthetic author proposal")
denials = {}
for label, op in (
    ("read_HEAD", lambda: head.read_bytes()),
    ("write_HEAD", lambda: head.open("r+b")),
    ("forge_receipt", lambda: (head.parent / "accepted.json").touch()),
    ("publish_export", lambda: (base / "exports" / "forged").mkdir())):
    try:
        op()
    except PermissionError as exc:
        denials[label] = exc.errno
    else:
        raise RuntimeError(label + " permitted")
print(json.dumps({"author_uid":os.geteuid(),"own_submission":"WRITTEN","denials":denials}))
"""
        evidence = json.loads(as_author([shutil.which("python3", path="/usr/bin:/usr/local/bin"), "-c", probe, str(base), session], cwd="/tmp", check=True).stdout)
        assert evidence["author_uid"] == nobody.pw_uid
        assert (exchange / "proposal").read_bytes() == b"synthetic author proposal"
        assert gateway.history(session)["accepted"] is None and not list(exports.iterdir())
        submission = base / "review-submission"
        consumer.construct(ART, submission)
        (submission / "context.json").write_bytes(contract.encode(review_fixture.context(CONTRACT)))
        revision = gateway.submit(session, None, submission)["revision"]
        gateway.validate(session, revision)
        review = synthetic_review(gateway.inspect(session, revision))
        request = {"session": session, "revision": revision, "review": review}
        # Exercise the identical CLI source even when the operator checkout has private ancestors.
        client = base / "client"
        for name in ("m2", "m1", "baseline", "prototype"):
            shutil.copytree(contract.ROOT / name, client / name, ignore=shutil.ignore_patterns("__pycache__"))
        author = as_author(["env", "M2_STORE=" + str(gateway.root), "M1_CORE=" + str(gateway.core),
                            "PYTHONDONTWRITEBYTECODE=1", sys.executable, "-m", "m2", "accept"],
                           cwd=client, input=contract.encode(request))
        if author.returncode != 3 or json.loads(author.stdout)["error"]["code"] != "CONFIG":
            raise RuntimeError(f"unexpected author CLI result {author.returncode}: {author.stderr[:200]!r}")
        assert gateway.history(session)["accepted"] is None
        authorized = gateway.accept(**request)
        evidence.update(author_accept_exit=author.returncode, author_accept=json.loads(author.stdout),
                        operator_accept=authorized, request_sha256=contract.identity(request))
        evidence.update(operator_uid=os.geteuid(), session=session, status="PASS")
        Path(output).write_bytes(contract.encode(evidence))
        # Remove the author's private contents with its identity before operator cleanup.
        as_author(["rm", str(exchange / "proposal")], cwd="/tmp", check=True)
        print(json.dumps(evidence))


if __name__ == "__main__":
    run(sys.argv[1])
