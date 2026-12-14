import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from m1 import consumer, contract, review_fixture
from m2.admission import ART, CONTRACT, GatewayError
from m2.gateway import AuthorOperations
from m2.journey import synthetic_review
from m2.review import OperatorGateway


class OperatorReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.source = base / "author"
        self.scenario = consumer.construct(ART, self.source)
        self.operator = OperatorGateway(base / "private", os.environ["M1_CORE"])
        self.sid = self.operator.create()["session"]
        self.author = AuthorOperations(self.operator, self.sid, self.source)

    def test_scoped_operator_decisions(self):
        self.assertFalse(hasattr(self.author, "accept") or hasattr(self.author, "export"))
        other = self.operator.create()["session"]
        with self.assertRaisesRegex(GatewayError, "outside exchange scope"):
            self.author.history(other)
        ctx = review_fixture.context(CONTRACT)
        self.scenario.unlink()
        ctx["facts"][0]["history"].pop()
        sidecar = self.source / "context.json"
        parent = None
        for expected in ("unconfirmed proposal", "unclassified unresolved", "explicit scenario scope", None):
            if expected == "unclassified unresolved":
                ctx = review_fixture.context(CONTRACT)
                ctx["issues"].pop()
            elif expected == "explicit scenario scope":
                ctx = review_fixture.context(CONTRACT)
            if expected:
                sidecar.write_bytes(contract.encode(ctx))
                parent = self.author.submit(self.sid, parent)["revision"]
                report = self.author.validate(self.sid, parent)
                self.assertEqual(report["report"]["scenario_status"], "NOT_RUN")
            info = self.author.inspect(self.sid, parent)
            self.assertIsNone(info["acceptance"])
            review = synthetic_review(info)
            if expected == "explicit scenario scope":
                review["scenario_scope"] = "STATIC_SCENARIOS"
            if expected:
                with self.assertRaisesRegex(GatewayError, expected):
                    self.operator.accept(self.sid, parent, review)
            else:
                self.assertTrue(self.operator.accept(self.sid, parent, review)["acceptance_id"])

    def test_worker_timeout(self):
        (self.source / "context.json").write_bytes(contract.encode(review_fixture.context(CONTRACT)))
        revision = self.author.submit(self.sid, None)["revision"]
        with patch.dict(os.environ, M2_TEST_WORKER="timeout"), self.assertRaises(GatewayError) as err:
            self.author.validate(self.sid, revision)
        self.assertEqual(err.exception.code, "TIMEOUT")
        self.assertEqual(self.author.inspect(self.sid, revision)["validation"], "TIMEOUT")
        with self.assertRaisesRegex(GatewayError, "successful stored validation"):
            self.operator.accept(self.sid, revision, {})
        self.assertEqual(self.author.validate(self.sid, revision)["status"], "VALIDATED")
