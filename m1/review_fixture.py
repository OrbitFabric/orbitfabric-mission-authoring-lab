"""Synthetic engineering decisions for published qualification examples only."""
from m1 import binding, contract


def decision(id_):
    return {"id": id_, "authority": "Synthetic engineering review fixture",
            "reference": "fixture:review/" + id_, "rationale": "Review of declared spacecraft class"}


def claim(state, reference, value, locator, decision_id=None):
    return {"disposition": state, "decision_id": decision_id, "value": value,
            "evidence": [{"reference": reference, "locator": locator}]}


def context(contract_digest):
    affected = "mission/spacecraft.yaml#/spacecraft/class"
    source = {"reference": "source:synthetic-brief", "locator": "class table, row 1"}
    issue = {"id": "B-1", "kind": "AUTHORING_BLOCKER", "affected": [affected],
             "sources": [source], "finding": "Two synthetic catalogues assign different classes.",
             "state": "CLOSED", "resolution": {"kind": "AUTHORIZED_RESOLUTION", "decision_id": "D-1",
                                               "disposition": "Engineering chose cubesat."}}
    deferred = {"id": "Q-1", "kind": "DEFERRED_ENGINEERING_QUESTION", "affected": ["runtime/boot_latency"],
                "sources": [source], "finding": "Startup timing requires a later run.",
                "state": "OPEN", "resolution": None}
    return {"issues": [issue, deferred], "decisions": [decision("D-1")], "facts": [
        {"declaration": affected, "history": [
            claim("SOURCE_DECLARED", "source:synthetic-brief", "cubesat", "class table"),
            claim("UNRESOLVED", "source:second-catalogue", None, "conflict B-1"),
            claim("AI_PROPOSED", "proposal:P-1", "cubesat", "draft rationale"),
            claim("ENGINEER_CONFIRMED", "decision:D-1", "cubesat", "resolution B-1", "D-1")]},
        {"declaration": "mission/spacecraft.yaml#/spacecraft/form_factor",
         "history": [claim("CONTRACT_DEFAULT", "contract:" + contract_digest, None,
                           "mission.schema.json#/$defs/Spacecraft/properties/form_factor/default")]},
        {"declaration": "runtime/boot_latency",
         "history": [claim("UNRESOLVED", "source:synthetic-brief", None, "Q-1")]}]}


def synthetic_reference(bound, report, ctx):
    """Test data only. The consumer never synthesizes this decision."""
    return {"decision": decision("SYNTHETIC-STATIC-REVIEW"),
            "candidate_sha256": contract.identity(bound), "report_sha256": contract.identity(report),
            "context_sha256": contract.identity(ctx), "policy": binding.POLICY,
            "scope": "STATIC_DECLARATIONS", "engineering_fidelity": "ENGINEER_REVIEWED", "warning_reviews": []}
