import unittest
import tempfile, os, json
from evolution_tree import EvolutionTree


class T(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.__enter__()
        self.tree = EvolutionTree(self.td, stability_threshold=0.6)

    def tearDown(self):
        self._td.__exit__(None, None, None)

    def test_good_branch_merged(self):
        r = self.tree.commit("good-1", {"append_only": True, "data": "A"}, 0.9)
        self.assertEqual(r["action"], "merged")
        self.assertEqual(self.tree.last_trusted(), "good-1")

    def test_low_score_quarantined(self):
        r = self.tree.commit("bad-1", {"append_only": True, "data": "B"}, 0.3)
        self.assertEqual(r["action"], "quarantined+rollback")
        self.assertEqual(self.tree.last_trusted(), "genesis")
        self.assertTrue(len(os.listdir(os.path.join(self.td, "quarantine"))) == 1)

    def test_axiom_violation_quarantined(self):
        r = self.tree.commit("violate", {"append_only": False, "destructive": True}, 0.95)
        self.assertEqual(r["action"], "quarantined+rollback")
        self.assertEqual(r["axiom_check"], "FAIL")

    def test_manual_rollback_keeps_archive(self):
        self.tree.commit("good-1", {"append_only": True}, 0.9)
        self.tree.commit("good-2", {"append_only": True}, 0.8)
        rb = self.tree.rollback_to("good-1")
        self.assertEqual(rb["action"], "rollback")
        self.assertEqual(rb["dropped"], 1)
        self.assertEqual(self.tree.last_trusted(), "good-1")
        quarantine = os.listdir(os.path.join(self.td, "quarantine"))
        self.assertEqual(len(quarantine), 1)
        with open(os.path.join(self.td, "quarantine", quarantine[0]), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["branch_id"], "good-2")

    def test_switch_off_zero_touch(self):
        off = EvolutionTree(self.td, enabled=False)
        r = off.commit("off-1", {"append_only": True}, 0.9)
        self.assertEqual(r["action"], "switch-off: no-op")
        self.assertEqual(self.tree.read_chain()["chain"], [])


if __name__ == "__main__":
    unittest.main()
