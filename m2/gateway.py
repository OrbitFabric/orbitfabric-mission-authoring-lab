"""Local application operations. Construction and path selection belong to the operator."""
import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from m1 import contract
from m2.admission import ART, GatewayError, require
from m2.store import Store, index_for


def worker(core, snapshot, operation, **inputs):
    request = dict(core=str(core), snapshot=str(snapshot), operation=operation, **inputs)
    with tempfile.TemporaryFile() as output:
        try:
            process = subprocess.run([sys.executable, "-m", "m2.worker"], input=contract.encode(request),
                                     stdout=output, stderr=subprocess.DEVNULL, cwd=contract.ROOT,
                                     timeout=30, check=False)
        except subprocess.TimeoutExpired:
            raise GatewayError("TIMEOUT", "Core worker exceeded 30 seconds") from None
        require(process.returncode == 0, "INFRASTRUCTURE", "Core worker failed")
        output.seek(0)
        raw = output.read((4 << 20) + 1)
        require(len(raw) <= 4 << 20, "INFRASTRUCTURE", "worker output limit")
        try:
            return json.loads(raw)
        except (ValueError, UnicodeError):
            raise GatewayError("INFRASTRUCTURE", "invalid worker output") from None


def validation_status(report):
    if report["structure"] == "FAIL":
        return "STRUCTURAL_FAILURE"
    if report["lint"] == "FAIL":
        return "LINT_FAILURE"
    if report["scenario_status"] == "FAIL":
        return "SCENARIO_FAILURE"
    return "VALIDATED_WITH_WARNINGS" if report["lint"] == "WARNING" else "VALIDATED"


def validation(j, revision):
    for key, event in reversed(j.events.items()):
        if event["kind"] == "validate" and event["revision"] == revision:
            return key, event
    return None, None


def summary(j, revision):
    _, event = validation(j, revision)
    accepted = bool(j.accepted and j.events[j.accepted]["revision"] == revision)
    context = json.loads((j.objects / revision / "context.json").read_bytes())
    blocked = any(i["kind"] == "AUTHORING_BLOCKER" and i["state"] == "OPEN" for i in context["issues"])
    review = "ACCEPTED" if accepted else "BLOCKED" if blocked else "PENDING"
    return {"revision": revision, "predecessor": j.events[revision]["predecessor"],
            "custody": "CURRENT" if revision == j.current else "SUPERSEDED",
            "validation": event["status"] if event else "NOT_RUN",
            "engineering_review": review, "runtime": "NOT_RUN"}


class Gateway(Store):
    def discover(self, section="contract.json", reference=None):
        index = index_for(self.core)
        if reference is not None:
            refs = json.loads((ART / "core-references.json").read_bytes())
            require(isinstance(reference, str) and reference in refs, "REQUEST", "unknown reference")
            raw = (self.core / reference).read_bytes()
            require(contract.digest(raw) == refs[reference], "INTEGRITY", "reference digest mismatch")
            return {"reference": reference, "sha256": refs[reference], "text": raw.decode()}
        require(isinstance(section, str) and (section == "contract.json" or section in index["sections"]),
                "REQUEST", "unknown section")
        return {"section": section, "value": json.loads((ART / section).read_bytes())}

    def validate(self, session, revision):
        with self.locked(session) as j:
            path, bound, _ = j.snapshot(revision)
            key, event = validation(j, revision)
            if event and "report" in event:
                index_for(self.core)
                return {"validation_id": key, **event}
            try:
                result = worker(self.core, path, "validate")
            except GatewayError as exc:
                j.snapshot(revision)
                j.record("validate", revision=revision, status=exc.code)
                raise
            j.snapshot(revision)
            require(result["bound"] == bound, "INTEGRITY", "worker candidate binding mismatch")
            report = result["report"]
            data = dict(revision=revision, candidate_sha256=contract.identity(bound),
                        report_sha256=contract.identity(report), report=report,
                        status=validation_status(report))
            key = j.record("validate", **data)
            return {"validation_id": key, "kind": "validate", "session": session, "previous": j.head, **data}

    def inspect(self, session, revision, include_bytes=False, attempt_offset=0):
        require(type(attempt_offset) is int and attempt_offset >= 0, "REQUEST", "invalid attempt offset")
        require(isinstance(include_bytes, bool), "REQUEST", "include_bytes requires boolean")
        with self.locked(session) as j:
            path, bound, context = j.snapshot(revision)
            key, event = validation(j, revision)
            result = dict(session=session, **summary(j, revision), bound=bound, context=context,
                          candidate_sha256=contract.identity(bound), validation_id=key, evidence=event,
                          acceptance=j.events[j.accepted] if j.accepted and revision == j.current else None)
            attempts = [{"validation_id": k, "status": e["status"]} for k, e in j.events.items()
                        if e["kind"] == "validate" and e["revision"] == revision]
            result["validation_attempts"] = attempts[attempt_offset:attempt_offset+32]
            result["total_attempts"] = len(attempts)
            if include_bytes:
                result["yaml_base64"] = {f["path"]: base64.b64encode(
                    (path / "workspace" / f["path"]).read_bytes()).decode() for f in bound["files"]}
            return result

    def history(self, session, offset=0, limit=32):
        require(type(offset) is int and offset >= 0 and type(limit) is int and 1 <= limit <= 64,
                "REQUEST", "invalid history page")
        with self.locked(session) as j:
            revisions = [k for k, e in j.events.items() if e["kind"] == "submit"]
            return {"session": session, "current": j.current, "accepted": j.accepted,
                    "total": len(revisions), "revisions": [summary(j, k) for k in revisions[offset:offset+limit]]}


class AuthorOperations:
    """Operator-mediated facade. The operator supplies the exchange path separately."""
    def __init__(self, gateway, session, source):
        self._session = session
        self._gateway = gateway
        self._source = Path(source)

    def _check(self, session):
        require(session == self._session, "REQUEST", "session outside exchange scope")

    def submit(self, session, predecessor):
        self._check(session)
        return self._gateway.submit(session, predecessor, self._source)

    def discover(self, **selection):
        return self._gateway.discover(**selection)

    def validate(self, session, revision):
        self._check(session)
        return self._gateway.validate(session, revision)

    def inspect(self, session, revision):
        self._check(session)
        return self._gateway.inspect(session, revision)

    def history(self, session, **page):
        self._check(session)
        return self._gateway.history(session, **page)
