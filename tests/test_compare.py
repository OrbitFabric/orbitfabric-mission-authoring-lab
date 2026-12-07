import unittest
from evaluation.compare import compare, index_mission

class CompareTest(unittest.TestCase):
    def test_inventory_order(self):
        a = {"telemetry": [{"id": "a", "value": 1}, {"id": "b", "value": 2}]}
        b = {"telemetry": list(reversed(a["telemetry"]))}
        self.assertTrue(compare(index_mission(a), index_mission(b))["exact_match"])

    def test_missing_extra_and_changed(self):
        r = compare({"a": 1, "b": 2, "c": True}, {"b": 3, "c": 1, "d": 4})
        self.assertEqual(len(r["missing"]), 1)
        self.assertEqual(len(r["extra"]), 1)
        self.assertEqual(len(r["different"]), 2)
        self.assertFalse(r["exact_match"])

    def test_timeline_order_is_retained(self):
        self.assertFalse(compare({"steps": [{"t": 0}, {"t": 1}]},
                                 {"steps": [{"t": 1}, {"t": 0}]})["exact_match"])

    def test_duplicate_identity_rejected(self):
        with self.assertRaises(ValueError):
            index_mission({"telemetry": [{"id": "a"}, {"id": "a"}]})

if __name__ == "__main__":
    unittest.main()
