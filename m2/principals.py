"""Exercise operator/author separation using an existing unprivileged Linux account."""
import json
import os
from pathlib import Path
import pwd
import shutil
import subprocess
import sys
import tempfile

from m1 import contract
from m2.review import OperatorGateway


def as_author(args):
    # CI runs the Gateway as the runner. Docker reproduction runs it as root.
    if os.geteuid() == 0:
        prefix = ["runuser", "-u", "nobody", "--"]
    else:
        prefix = ["sudo", "-n", "-u", "nobody", "--"]
    return subprocess.run(prefix + args, cwd="/tmp", capture_output=True, check=True).stdout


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
        evidence = json.loads(as_author(["/usr/bin/python3", "-c", probe, str(base), session]))
        assert evidence["author_uid"] == nobody.pw_uid
        assert (exchange / "proposal").read_bytes() == b"synthetic author proposal"
        assert gateway.history(session)["accepted"] is None and not list(exports.iterdir())
        evidence.update(operator_uid=os.geteuid(), session=session, status="PASS")
        Path(output).write_bytes(contract.encode(evidence))
        # Remove the author's private contents with its identity before operator cleanup.
        as_author(["rm", str(exchange / "proposal")])
        print(json.dumps(evidence))


if __name__ == "__main__":
    run(sys.argv[1])
