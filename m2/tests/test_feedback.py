import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml
from m1 import consumer
from m2.admission import ART, CONTRACT, GatewayError
from m2.gateway import AuthorOperations, Gateway


class Feedback(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root = base / "author"
        self.scenario = consumer.construct(ART, self.root)
        (self.root / "context.json").write_text('{"issues":[],"facts":[],"decisions":[]}')
        self.app = Gateway(base / "store", os.environ["M1_CORE"])
        self.sid = self.app.create()["session"]
        self.author = AuthorOperations(self.app, self.sid, self.root)

    def test_discovery_feedback_and_history(self):
        self.assertEqual(self.author.discover()["value"]["content_sha256"], CONTRACT)
        refs = self.author.discover(section="examples.json")["value"]["scenario"]
        self.assertIn("steps:", self.author.discover(reference=refs[0])["text"])
        for args in ({"section":"../x"}, {"reference":"../x"}):
            with self.assertRaises(GatewayError):
                self.author.discover(**args)
        good = self.scenario.read_bytes()
        data = yaml.safe_load(good)
        data["initial_state"]["mode"] = "MISSING"
        consumer.write_yaml(self.scenario, data)
        first = self.author.submit(self.sid, None)["revision"]
        rejected = self.author.validate(self.sid, first)
        self.assertEqual(rejected["status"], "SCENARIO_FAILURE")
        self.assertEqual(rejected["report"]["scenarios"][0]["diagnostics"][0]["code"], "OF-SCN-006")
        self.scenario.write_bytes(good)
        second = self.author.submit(self.sid, first)["revision"]
        with patch.dict(os.environ, M2_TEST_WORKER="crash"), self.assertRaises(GatewayError) as err:
            self.author.validate(self.sid, second)
        self.assertEqual(err.exception.code, "INFRASTRUCTURE")
        self.assertEqual(self.author.inspect(self.sid, second)["validation"], "INFRASTRUCTURE")
        self.assertEqual(self.author.validate(self.sid, second)["status"], "VALIDATED")
        self.assertEqual(self.author.validate(self.sid, first), rejected)
        self.assertEqual(self.author.history(self.sid)["total"], 2)

    def test_structural_and_lint(self):
        mode = self.root / "mission/modes.yaml"
        data = yaml.safe_load(mode.read_bytes())
        data["modes"]["READY"]["initial"] = False
        consumer.write_yaml(mode, data)
        rev = self.author.submit(self.sid, None)["revision"]
        lint = self.author.validate(self.sid, rev)
        self.assertEqual(lint["status"], "LINT_FAILURE")
        self.assertIn("OF-MODE-001", [d["code"] for d in lint["report"]["diagnostics"]])
        (self.root / "mission/spacecraft.yaml").unlink()
        rev = self.author.submit(self.sid, rev)["revision"]
        failure = self.author.validate(self.sid, rev)
        self.assertEqual(failure["status"], "STRUCTURAL_FAILURE")
        self.assertIn("OF-SYN-002", [d["code"] for d in failure["report"]["diagnostics"]])
