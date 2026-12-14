"""Trusted operator review and Linux no-replace export."""
import os
from pathlib import Path
import shutil
import tempfile

from m1 import binding, contract
from m2.admission import directory, require
from m2.gateway import Gateway, validation, worker
from m2.store import fault, flush_tree, private, publish_new, verify_files


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def check_reviews(values, ids, label):
    require(isinstance(values, dict) and set(values) == set(ids) and all(nonempty(v) for v in values.values()),
            "REVIEW", "incomplete " + label + " dispositions")


def check_review(review, validation_id, bound, report, context):
    expected = {"validation_id": validation_id, "candidate_sha256": contract.identity(bound),
                "report_sha256": contract.identity(report), "context_sha256": bound["context_sha256"],
                "core": bound["core"], "contract_sha256": bound["contract_sha256"], "policy": binding.POLICY}
    required = {"decision", "warning_reviews", "decision_reviews", "issue_reviews",
                "source_review", "engineering_fidelity", "scenario_scope", "scope"}
    require(isinstance(review, dict) and set(review) == set(expected) | required,
            "REVIEW", "incomplete review fields")
    require(all(review[k] == v for k, v in expected.items()), "CONFLICT", "stale review binding")
    require(review["scope"] == "STATIC_DECLARATIONS" and review["engineering_fidelity"] == "ENGINEER_REVIEWED"
            and nonempty(review["source_review"]), "REVIEW", "static source fidelity review required")
    scenario_scope = "MISSION_ONLY_NOT_RUN" if report["scenario_status"] == "NOT_RUN" else "STATIC_SCENARIOS"
    require(review["scenario_scope"] == scenario_scope, "REVIEW", "explicit scenario scope required")
    check_reviews(review["decision_reviews"], [d["id"] for d in context["decisions"]], "claimed decision")
    check_reviews(review["issue_reviews"], [i["id"] for i in context["issues"]], "engineering issue")
    ref = {k: review[k] for k in ("candidate_sha256", "report_sha256", "context_sha256", "policy",
                                  "scope", "engineering_fidelity", "warning_reviews", "decision")}
    return ref


class OperatorGateway(Gateway):
    def _checked(self, j, revision, review):
        path, bound, context = j.snapshot(revision)
        key, evidence = validation(j, revision)
        require(evidence and evidence["status"] in {"VALIDATED", "VALIDATED_WITH_WARNINGS"},
                "REVIEW", "successful stored validation required")
        report = evidence["report"]
        ref = check_review(review, key, bound, report, context)
        result = worker(self.core, path, "accept", bound=bound, report=report, reference=ref)
        j.snapshot(revision)
        require(result.get("checked") is True, "REVIEW", result.get("refusal", "acceptance check failed"))
        return ref, key

    def accept(self, session, revision, review):
        with self.locked(session) as j:
            require(not j.accepted and revision == j.current and revision is not None,
                    "CONFLICT", "closed session or superseded revision")
            ref, key = self._checked(j, revision, review)
            receipt = j.record("accept", revision=revision, validation_id=key, reference=ref, review=review)
            return {"session": session, "revision": revision, "acceptance_id": receipt}

    def export(self, session, revision, acceptance_id, destination):
        with self.locked(session) as j:
            require(j.accepted and j.accepted == acceptance_id and j.current == revision,
                    "CONFLICT", "accepted exact session revision and receipt required")
            event = j.events[j.accepted]
            ref, key = self._checked(j, revision, event["review"])
            require(ref == event["reference"] and key == event["validation_id"]
                    and revision == event["revision"], "INTEGRITY", "acceptance evidence mismatch")
            path, bound, _ = j.snapshot(revision)
            dest = Path(destination).absolute()
            require(dest.name and not dest.name.startswith(".") and self.root != dest
                    and self.root not in dest.parents, "REQUEST", "new destination outside custody required")
            with directory(dest.parent):
                private(dest.parent)
            require(not os.path.lexists(dest), "CONFLICT", "destination exists")
            with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".m2-export-") as temp:
                stage = Path(temp)
                shutil.copytree(path / "workspace", stage / "workspace")
                verify_files(stage / "workspace", bound["files"])
                evidence = stage / "evidence"
                evidence.mkdir()
                records = {"candidate.json": j.events[revision], "validation.json": j.events[key],
                           "acceptance.json": event}
                for name, value in records.items():
                    (evidence / name).write_bytes(contract.encode(value))
                shutil.copyfile(path / "context.json", evidence / "context.json")
                expected = {"candidate.json": revision, "validation.json": key, "acceptance.json": acceptance_id,
                            "context.json": j.events[revision]["context_bytes_sha256"]}
                require(all(contract.digest((evidence / name).read_bytes()) == digest
                            for name, digest in expected.items()), "INTEGRITY", "export evidence changed")
                receipt = {"session": session, "revision": revision, "acceptance_id": acceptance_id,
                           "files": bound["files"], "evidence": expected}
                (evidence / "export.json").write_bytes(contract.encode(receipt))
                flush_tree(stage)
                fault("export-before")
                publish_new(stage, dest)
                fault("export-after")
            return receipt
