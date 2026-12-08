import copy
import json
import os
from pathlib import Path
import tempfile
import unittest

from jsonschema import ValidationError
import yaml

from m1 import binding, consumer, contract

CORE = Path(os.environ["M1_CORE"]).resolve()
ART = contract.ROOT / "m1/artifact"


from m1.review_fixture import context, synthetic_reference


class Bindings(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "candidate"
        self.scenario = consumer.construct(ART, self.root)
        digest = json.loads((ART / "contract.json").read_bytes())["content_sha256"]
        self.ctx = context(digest)

    def bind(self):
        b, r = binding.inspect_candidate(self.root, CORE, ART, self.ctx)
        return b, r, synthetic_reference(b, r, self.ctx)

    def check(self, b, r, a):
        binding.check_acceptance(self.root, CORE, ART, self.ctx, b, r, a)

    def test_q08_revision_and_acceptance(self):
        b, r, a = self.bind()
        self.assertEqual(r["human_acceptance"], "PENDING")
        self.check(b, r, a)
        for missing in ("decision", "warning_reviews"):
            broken = dict(a)
            del broken[missing]
            with self.assertRaises(ValidationError):
                self.check(b, r, broken)
        before = self.scenario.read_bytes()
        self.scenario.write_bytes(before + b"# same YAML meaning\n")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check(b, r, a)
        self.scenario.write_bytes(before)
        renamed = self.scenario.with_name("renamed.yaml")
        self.scenario.rename(renamed)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check(b, r, a)
        renamed.rename(self.scenario)
        self.ctx["decisions"][0]["reference"] += "/later"
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check(b, r, a)
        self.ctx["decisions"][0]["reference"] = "fixture:review/D-1"
        for key, value in (("contract_sha256", "0"*64), ("core", dict(b["core"], commit="f"*40)),
                           ("policy", "another-policy"), ("files", b["files"][:-1])):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "stale"):
                self.check(dict(b, **{key:value}), r, a)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check(b, dict(r, lint="FAIL"), a)
        for key in ("candidate_sha256", "report_sha256", "context_sha256"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "stale"):
                self.check(b, r, dict(a, **{key:"f"*64}))

    def test_q09_authority_and_history(self):
        original = copy.deepcopy(self.ctx)
        b, r, a = self.bind()
        self.check(b, r, a)
        self.assertEqual(self.ctx, original)
        self.ctx["issues"][0].update(state="OPEN", resolution=None)
        with self.assertRaisesRegex(ValueError, "open engineering blocker"):
            self.check(*self.bind())
        self.ctx = copy.deepcopy(original)
        self.ctx["facts"][0]["history"].pop()
        with self.assertRaisesRegex(ValueError, "unconfirmed proposal"):
            self.check(*self.bind())
        self.ctx = copy.deepcopy(original)
        self.ctx["issues"].pop()
        with self.assertRaisesRegex(ValueError, "unclassified unresolved"):
            self.check(*self.bind())
        for target in ("confirmation", "resolution", "decision", "transition", "evidence", "default"):
            self.ctx = copy.deepcopy(original)
            if target == "confirmation":
                self.ctx["facts"][0]["history"][-1]["decision_id"] = "absent"
            elif target == "resolution":
                self.ctx["issues"][0]["resolution"]["decision_id"] = "absent"
            elif target == "decision":
                self.ctx["decisions"][0]["authority"] = ""
            elif target == "transition":
                self.ctx["facts"][0]["history"].reverse()
            elif target == "default":
                self.ctx["facts"][1]["history"][0]["value"] = "6U"
            else:
                self.ctx["facts"][0]["history"][0]["evidence"][0]["reference"] = "proposal:invalid"
            with self.subTest(target=target), self.assertRaises((ValueError, ValidationError)):
                self.bind()

    def test_q09_warning_disposition(self):
        mission = self.root / "mission"
        consumer.write_yaml(mission / "subsystems.yaml", {"subsystems":[{"id":"obc","name":"OBC","type":"core","criticality":"low"}]})
        consumer.write_yaml(mission / "events.yaml", {"events":[{"id":"boot","source":"obc","severity":"info","description":"Boot"}]})
        b, r, a = self.bind()
        self.assertEqual(r["lint"], "WARNING")
        self.assertEqual({d["code"] for d in r["diagnostics"]}, {"OF-EVT-002","OF-EVT-003"})
        with self.assertRaisesRegex(ValueError, "warning disposition"):
            self.check(b, r, a)
        a["warning_reviews"] = [{"warning_sha256": contract.identity(d), "disposition":"Reviewed synthetic omission for static fixture"}
                                for d in r["diagnostics"]]
        self.check(b, r, a)
        declaration = yaml.safe_load(self.scenario.read_bytes())
        consumer.write_yaml(self.scenario, dict(declaration, initial_state={"mode":"MISSING"}))
        with self.assertRaisesRegex(ValueError, "static validation failed"):
            self.check(*self.bind())
