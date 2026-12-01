import unittest
from rongduan import RedlineGuard


class T(unittest.TestCase):
    def setUp(self):
        self.g = RedlineGuard()
        self.ok_req = {"principal": "node-a", "params": {"target": "work/new.py"}}
        self.ok_state = {"quota": {"api_calls": 10, "limit": 100}, "locked_files": [], "ledger_hash": "x"}

    def test_clean_request_passes(self):
        r = self.g.check(self.ok_req, self.ok_state)
        self.assertEqual(r["verdict"], "pass")
        self.assertEqual(r["violations"], [])

    def test_missing_principal_rejected(self):
        req = {"params": {"target": "work/new.py"}}
        r = self.g.check(req, self.ok_state)
        self.assertEqual(r["verdict"], "reject")
        self.assertTrue(any(v["check"] == "permission" for v in r["violations"]))

    def test_quota_over_margin_rejected(self):
        state = {"quota": {"api_calls": 95, "limit": 100}, "locked_files": [], "ledger_hash": "x"}
        r = self.g.check(self.ok_req, state)
        self.assertEqual(r["verdict"], "reject")
        self.assertTrue(any(v["check"] == "quota" for v in r["violations"]))

    def test_locked_target_rejected(self):
        state = {"quota": {"api_calls": 10, "limit": 100}, "locked_files": ["work/locked"], "ledger_hash": "x"}
        req = {"principal": "node-a", "params": {"target": "work/locked/inner.py"}}
        r = self.g.check(req, state)
        self.assertEqual(r["verdict"], "reject")
        self.assertTrue(any(v["check"] == "asset_protect" for v in r["violations"]))

    def test_missing_ledger_hash_rejected(self):
        state = {"quota": {"api_calls": 10, "limit": 100}, "locked_files": []}
        r = self.g.check(self.ok_req, state)
        self.assertEqual(r["verdict"], "reject")
        self.assertTrue(any(v["check"] == "single_source" for v in r["violations"]))

    def test_describe_metadata(self):
        d = self.g.describe()
        self.assertEqual(d["name"], "rongduan")
        self.assertEqual(d["stage"], "m2")
        self.assertIn("permission", d["checks"])


if __name__ == "__main__":
    unittest.main()
