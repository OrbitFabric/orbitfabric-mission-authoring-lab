"""Consistency checks for separately authored M1 records; no admission side effects."""
import json
from jsonschema import Draft202012Validator

from m1.contract import ROOT, identity, verify
from prototype.validate import preflight, validate

INTERFACES = ROOT / "m1/interfaces"
POLICY = "m1-static-review-v1"


def check_shape(name, value):
    schema = json.loads((INTERFACES / (name + ".schema.json")).read_bytes())
    Draft202012Validator(schema).validate(value)


def unique(items, key):
    values = [item[key] for item in items]
    if len(set(values)) != len(values):
        raise ValueError(f"duplicate {key}")
    return set(values)


def verified_default(evidence, artifact, event):
    name, separator, pointer = evidence["locator"].partition("#/")
    if not separator or name not in ("factory-defaults.json", "mission.schema.json", "scenario.schema.json"):
        return False
    if name != "factory-defaults.json" and not pointer.endswith("/default"):
        return False
    value = json.loads((artifact / name).read_bytes())
    for part in pointer.split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(value, dict) or part not in value:
            return False
        value = value[part]
    return identity(value) == identity(event["value"])


def check_context(context, contract_hash, artifact):
    check_shape("engineering-context", context)
    decisions = unique(context["decisions"], "id")
    unique(context["issues"], "id")
    unique(context["facts"], "declaration")
    spec = json.loads((INTERFACES / "dispositions.json").read_bytes())
    for fact in context["facts"]:
        previous = None
        for event in fact["history"]:
            state = event["disposition"]
            if previous and state not in spec["transitions"][previous]:
                raise ValueError("unpermitted provenance transition")
            prefix = spec["evidence_prefix"][state]
            references = [e["reference"] for e in event["evidence"]]
            if not any(r.startswith(prefix) and len(r) > len(prefix) for r in references):
                raise ValueError("missing disposition evidence")
            if state == "CONTRACT_DEFAULT" and not any(
                e["reference"] == "contract:" + contract_hash and verified_default(e, artifact, event)
                for e in event["evidence"]
            ):
                raise ValueError("default refers to another contract")
            if state == "ENGINEER_CONFIRMED":
                if event["decision_id"] not in decisions or "decision:" + event["decision_id"] not in references:
                    raise ValueError("missing confirmation authority")
            previous = state
    for issue in context["issues"]:
        if issue["state"] == "CLOSED" and issue["resolution"]["decision_id"] not in decisions:
            raise ValueError("missing resolution authority")


def manifest(root, contract, context, artifact):
    check_context(context, contract["content_sha256"], artifact)
    core = contract["core"]
    value = {"files": preflight(root), "core": {k: core[k] for k in
             ("version", "commit", "installed_package_sha256")},
             "contract_sha256": contract["content_sha256"], "context_sha256": identity(context),
             "policy": POLICY, "decision_ids": sorted(d["id"] for d in context["decisions"])}
    check_shape("candidate", value)
    return value


def inspect_candidate(root, core, artifact, context):
    """The caller supplies an isolated workspace with no concurrent writers."""
    contract = verify(artifact, core)
    bound = manifest(root, contract, context, artifact)
    raw = validate(root)
    if raw.get("files") != bound["files"] or preflight(root) != bound["files"]:
        raise ValueError("workspace changed during validation")
    mission = raw["mission"]
    structural = mission["status"] == "STRUCTURAL_FAILURE"
    scenarios = [{"diagnostics": []} | item for item in raw["scenarios"]]
    report = {"candidate_sha256": identity(bound), "policy": POLICY,
              "structure": "FAIL" if structural else "PASS",
              "lint": {"STRUCTURAL_FAILURE": "NOT_RUN", "PASSED": "PASS",
                       "PASSED WITH WARNINGS": "WARNING", "FAILED": "FAIL"}[mission["status"]],
              "scenario_status": ("FAIL" if any(s["status"] == "FAILED" for s in scenarios)
                                  else "PASS" if scenarios else "NOT_RUN"),
              "scenarios": scenarios, "diagnostics": mission["diagnostics"],
              "engineering_fidelity": "UNKNOWN", "runtime": "NOT_RUN", "human_acceptance": "PENDING"}
    check_shape("validation-report", report)
    return bound, report


def check_acceptance(root, core, artifact, context, bound, report, acceptance):
    """Validate an explicit human-authored example reference against current bytes."""
    check_shape("acceptance-reference", acceptance)
    actual_bound, actual_report = inspect_candidate(root, core, artifact, context)
    if bound != actual_bound or report != actual_report:
        raise ValueError("stale candidate or validation report")
    if (acceptance["candidate_sha256"], acceptance["report_sha256"], acceptance["context_sha256"]) != (
            identity(bound), identity(report), identity(context)):
        raise ValueError("stale acceptance reference")
    if report["structure"] != "PASS" or report["lint"] not in ("PASS", "WARNING") or report["scenario_status"] == "FAIL":
        raise ValueError("static validation failed")
    if any(i["kind"] == "AUTHORING_BLOCKER" and i["state"] == "OPEN" for i in context["issues"]):
        raise ValueError("open engineering blocker")
    if any(f["history"][-1]["disposition"] == "AI_PROPOSED" for f in context["facts"]):
        raise ValueError("unconfirmed proposal")
    deferred = {a for issue in context["issues"] if issue["kind"] == "DEFERRED_ENGINEERING_QUESTION"
                and issue["state"] == "OPEN" for a in issue["affected"]}
    if any(f["history"][-1]["disposition"] == "UNRESOLVED" and f["declaration"] not in deferred
           for f in context["facts"]):
        raise ValueError("unclassified unresolved fact")
    warnings = {identity(d) for d in report["diagnostics"] if d["severity"] == "WARNING"}
    if warnings != unique(acceptance["warning_reviews"], "warning_sha256"):
        raise ValueError("warning disposition mismatch")
