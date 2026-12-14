"""Operator CLI. Use python -m m2 OP with one JSON request on stdin."""
import inspect
import json
import os
import sys

from m2.admission import GatewayError, require, strict_json
from m2.review import OperatorGateway

OPERATIONS = {"create", "discover", "submit", "validate", "inspect", "history", "accept", "export"}


def main():
    try:
        require(len(sys.argv) == 2 and sys.argv[1] in OPERATIONS, "REQUEST", "unknown operation")
        raw = sys.stdin.buffer.read(65537)
        require(len(raw) <= 65536, "REQUEST", "request size limit")
        try:
            args = strict_json(raw)
        except (ValueError, RecursionError):
            raise GatewayError("REQUEST", "malformed request") from None
        require(isinstance(args, dict), "REQUEST", "object required")
        app = OperatorGateway(os.environ["M2_STORE"], os.environ["M1_CORE"])
        op = getattr(app, sys.argv[1])
        try:
            inspect.signature(op).bind(**args)
        except TypeError:
            raise GatewayError("REQUEST", "unknown or missing operation argument") from None
        result = op(**args)
        print(json.dumps({"ok": True, "result": result}, allow_nan=False))
        return 1 if sys.argv[1] == "validate" and not result["status"].startswith("VALIDATED") else 0
    except GatewayError as exc:
        code, message = exc.code, str(exc)
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
        code, message = "INFRASTRUCTURE", type(exc).__name__
    print(json.dumps({"ok": False, "error": {"code": code, "message": message}}))
    return 3 if code in {"CONFIG", "INTEGRITY", "INFRASTRUCTURE", "TIMEOUT"} else 2


if __name__ == "__main__":
    sys.exit(main())
