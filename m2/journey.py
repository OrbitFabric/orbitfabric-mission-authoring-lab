"""Reproducible CLI qualification against public synthetic sources in a fresh directory."""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys

import yaml
from m1 import consumer, contract, review_fixture
from m2.admission import CONTRACT


class Witness:
    def __init__(self, base):
        self.base = base
        self.store = base / "store"
        self.transcript = base / "transcript.jsonl"
        self.source = base / "submission"
        self.exports = base / "exports"
        self.exports.mkdir(mode=0o700)

    def cli(self, op, args, expected=0, hook=None):
        env = dict(os.environ, M2_STORE=str(self.store))
        if hook:
            env["M2_TEST_INTERRUPT"] = hook
        result = subprocess.run([sys.executable, "-m", "m2", op], input=contract.encode(args),
                                cwd=contract.ROOT, capture_output=True, env=env, timeout=60)
        response = json.loads(result.stdout) if result.stdout else None
        record = {"operation": op, "request": args, "exit": result.returncode, "response": response,
                  "interrupt": hook, "stderr": result.stderr.decode()[:500]}
        with self.transcript.open("ab") as log:
            log.write(json.dumps(record, separators=(",", ":")).encode() + b"\n")
        assert result.returncode == expected, (op, expected, result.returncode, response, result.stderr)
        if expected == 86:
            return None
        return response["result"] if response["ok"] else response["error"]


def synthetic_review(info):
    event, bound = info["evidence"], info["bound"]
    report = event["report"]
    return {"validation_id": info["validation_id"], "candidate_sha256": info["candidate_sha256"],
            "report_sha256": event["report_sha256"], "context_sha256": bound["context_sha256"],
            "core": bound["core"], "contract_sha256": CONTRACT, "policy": bound["policy"],
            "decision": {"authority": "Synthetic qualification operator", "id": "M2-STATIC-1",
                         "reference": "fixture:M2/class-review", "rationale": "Reviewed both catalogues and the fixture decision."},
            "source_review": "Reviewed native class against both catalogues and the complete ordered fact history.",
            "scope": "STATIC_DECLARATIONS", "engineering_fidelity": "ENGINEER_REVIEWED",
            "scenario_scope": "MISSION_ONLY_NOT_RUN" if report["scenario_status"] == "NOT_RUN" else "STATIC_SCENARIOS",
            "decision_reviews": {d["id"]: "Reviewed claimed authority and its cited source."
                                 for d in info["context"]["decisions"]},
            "issue_reviews": {i["id"]: ("Deferred boot timing to runtime qualification." if i["kind"] ==
                              "DEFERRED_ENGINEERING_QUESTION" else "Reviewed both class sources and decision.")
                              for i in info["context"]["issues"]},
            "warning_reviews": [{"warning_sha256": contract.identity(d),
                                 "disposition": "Reviewed synthetic boot event omission for static scope."}
                                for d in report["diagnostics"] if d["severity"] == "WARNING"]}


def golden(base):
    w = Witness(base)
    cli = w.cli
    index = cli("discover", {})["value"]
    assert index["content_sha256"] == CONTRACT and index["format_version"] == "1.0.0"
    discovery = base / "discovery"
    discovery.mkdir()
    (discovery / "contract.json").write_bytes(contract.encode(index))
    for section in ("layout.json", "mission.schema.json"):
        value = cli("discover", {"section": section})["value"]
        (discovery / section).write_bytes(contract.encode(value))
    scenario = consumer.construct(discovery, w.source)
    good = scenario.read_bytes()
    declaration = yaml.safe_load(good)
    declaration["initial_state"]["mode"] = "MISSING"
    consumer.write_yaml(scenario, declaration)
    ctx = review_fixture.context(CONTRACT)
    opened = json.loads(json.dumps(ctx))
    opened["issues"][0].update(state="OPEN", resolution=None)
    opened["facts"][0]["history"] = opened["facts"][0]["history"][:2]
    opened["decisions"] = []
    opened["issues"][0]["finding"] = "Source one requires cubesat. Source two requires microsatellite."
    ctx["issues"][0]["finding"] = opened["issues"][0]["finding"]
    sidecar = w.source / "context.json"
    sidecar.write_bytes(contract.encode(opened))
    session = cli("create", {})["session"]
    submit = {"session": session, "source": str(w.source), "predecessor": None}
    first = cli("submit", submit)["revision"]
    a = {"session": session, "revision": first}
    destination = str(w.exports / "native")
    def export_args(candidate, receipt=None):
        return dict(candidate, destination=destination, acceptance_id=receipt)
    assert cli("accept", dict(a, review={}), 2)["code"] == "REVIEW"
    negative = cli("validate", a, 1)
    assert negative["report"]["scenarios"][0]["diagnostics"][0]["code"] == "OF-SCN-006"
    first_files = cli("inspect", a)["bound"]["files"]
    assert cli("accept", dict(a, review={}), 2)["code"] == "REVIEW"
    assert cli("export", export_args(a), 2)["code"] == "CONFLICT"

    scenario.write_bytes(good)
    consumer.write_yaml(w.source / "mission/subsystems.yaml", {"subsystems": [
        {"id":"obc", "name":"OBC", "type":"core", "criticality":"low"}]})
    consumer.write_yaml(w.source / "mission/events.yaml", {"events": [
        {"id":"boot", "source":"obc", "severity":"info", "description":"Boot"}]})
    second = cli("submit", dict(submit, predecessor=first))["revision"]
    b = dict(a, revision=second)
    valid = cli("validate", b)
    assert valid["status"] == "VALIDATED_WITH_WARNINGS"
    assert {d["code"] for d in valid["report"]["diagnostics"]} == {"OF-EVT-002", "OF-EVT-003"}
    assert valid["report"]["engineering_fidelity"] == "UNKNOWN" and valid["report"]["runtime"] == "NOT_RUN"
    info = cli("inspect", b)
    refusal = cli("accept", dict(b, review=synthetic_review(info)), 2)
    assert "open engineering blocker" in refusal["message"], refusal
    assert cli("export", export_args(b), 2)["code"] == "CONFLICT"
    assert cli("accept", dict(a, review={}), 2)["code"] == "CONFLICT"
    assert cli("validate", a, 1) == negative and cli("inspect", a)["bound"]["files"] == first_files

    sidecar.write_bytes(contract.encode(ctx))
    third = cli("submit", dict(submit, predecessor=second))["revision"]
    c = dict(a, revision=third)
    cli("validate", c)
    reviewed = cli("inspect", dict(c, include_bytes=True))
    review = synthetic_review(reviewed)
    accept = dict(c, review=review)
    for field, missing in (("warning_reviews", []), ("decision_reviews", {}), ("issue_reviews", {}),
                           ("engineering_fidelity", ""), ("scenario_scope", ""), ("source_review", "")):
        assert cli("accept", dict(c, review=dict(review, **{field:missing})), 2)["code"] == "REVIEW"
    assert cli("accept", dict(c, review=synthetic_review(info)), 2)["code"] == "CONFLICT"
    hist = cli("history", {"session": session})
    assert [r["revision"] for r in hist["revisions"]] == [first, second, third]
    assert hist["accepted"] is None
    cli("accept", accept, 86, "accept-before")
    assert cli("history", {"session": session})["accepted"] is None
    cli("accept", accept, 86, "accept-after")
    receipt = cli("history", {"session": session})["accepted"]
    assert receipt and cli("inspect", c)["acceptance"]["reference"]["decision"] == review["decision"]
    assert cli("accept", accept, 2)["code"] == "CONFLICT"
    assert cli("submit", dict(submit, predecessor=third), 2)["code"] == "CONFLICT"
    assert cli("export", export_args(c, negative["validation_id"]), 2)["code"] == "CONFLICT"
    assert cli("export", export_args(b, receipt), 2)["code"] == "CONFLICT"
    export = export_args(c, receipt)
    cli("export", export, 86, "export-before")
    assert not Path(destination).exists()
    cli("export", export, 86, "export-after")
    assert cli("export", export, 2)["code"] == "CONFLICT"
    workspace = Path(destination) / "workspace"
    def digests(root):
        return {str(p.relative_to(root)): contract.digest(p.read_bytes()) for p in root.glob("*/*.yaml")}
    assert digests(workspace) == digests(w.source) == {f["path"]: f["sha256"] for f in reviewed["bound"]["files"]}
    assert {str(p.relative_to(workspace)) for p in workspace.rglob("*") if p.is_file()} == set(digests(w.source))
    race = dict(export, destination=str(w.exports / "race"))
    def compete():
        env = dict(os.environ, M2_STORE=str(w.store))
        result = subprocess.run([sys.executable, "-m", "m2", "export"], input=contract.encode(race),
                                cwd=contract.ROOT, capture_output=True, env=env)
        return result.returncode, json.loads(result.stdout)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        outcomes = list(pool.map(lambda _: compete(), range(2)))
    assert sorted(rc for rc, _ in outcomes) == [0, 2]
    assert next(obj for rc, obj in outcomes if rc == 2)["error"]["code"] == "CONFLICT"
    # Restore only qualification copies between independent tamper controls.
    objects = w.store / session / "objects"
    for label, path in (("receipt", objects / receipt / "event.json"),
                        ("report", objects / reviewed["validation_id"] / "event.json"),
                        ("context", objects / third / "context.json"),
                        ("yaml", objects / third / "workspace/scenarios/review.yaml")):
        original = path.read_bytes()
        path.write_bytes(original + b" ")
        fresh = w.exports / label
        assert cli("export", dict(export, destination=str(fresh)), 3)["code"] == "INTEGRITY"
        assert not fresh.exists()
        path.write_bytes(original)
    summary = {"session": session, "revisions": [first, second, third], "acceptance_id": receipt,
               "export_sha256": digests(workspace), "race": outcomes, "runtime": "NOT_RUN",
               "decision": "SYNTHETIC_QUALIFICATION_ONLY"}
    (base / "golden.json").write_bytes(contract.encode(summary))
    print("Golden CLI journey PASS", session, first, second, third)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    target = p.parse_args().output.resolve()
    target.mkdir(mode=0o700)
    golden(target)
