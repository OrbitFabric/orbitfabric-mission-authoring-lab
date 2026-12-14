"""Private child entry point for bounded M1 operations on operator-owned snapshots."""
import json
import os
from pathlib import Path
import resource
import sys
import time

from jsonschema import ValidationError

from m1 import binding, contract
from m2.admission import ART


def main():
    resource.setrlimit(resource.RLIMIT_AS, (768 << 20, 768 << 20))
    resource.setrlimit(resource.RLIMIT_FSIZE, (4 << 20, 4 << 20))
    resource.setrlimit(resource.RLIMIT_CPU, (25, 26))
    job = json.load(sys.stdin)
    injection = os.environ.get("M2_TEST_WORKER")
    if injection == "crash":
        os._exit(73)
    if injection == "timeout":
        time.sleep(60)
    root = Path(job["snapshot"])
    core = Path(job["core"])
    context = json.loads((root / "context.json").read_bytes())
    if job["operation"] == "validate":
        bound, report = binding.inspect_candidate(root / "workspace", core, ART, context)
        result = {"bound": bound, "report": report}
    else:
        try:
            binding.check_acceptance(root / "workspace", core, ART, context, job["bound"],
                                     job["report"], job["reference"])
        except (ValueError, ValidationError) as exc:
            message = str(exc) if type(exc) is ValueError else "invalid acceptance reference"
            result = {"refusal": message[:120]}
        else:
            result = {"checked": True}
    sys.stdout.buffer.write(contract.encode(result))


if __name__ == "__main__":
    main()
