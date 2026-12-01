import unittest

from paihang import classify, Queue


class T(unittest.TestCase):
    def _rule(self, **over):
        d = {
            "proposal_id": "P-1", "type": "RULE_CANDIDATE", "layer": "L2",
            "verdict": "PROPOSE_ONLY", "statement": "规则层候选",
            "severity": "medium", "violation_effect": "混入队列",
            "evidence": ["e1"], "checks": [{"expr": "has_expr == true"}],
        }
        d.update(over)
        return d

    def test_rule_core_complete_goes_queue(self):
        bucket, missing, _ = classify(self._rule())
        self.assertEqual(bucket, "QUEUE_ADJUDICATION")
        self.assertEqual(missing, [])

    def test_missing_expr_goes_supplement(self):
        d = self._rule(checks=[])
        bucket, missing, _ = classify(d)
        self.assertEqual(bucket, "NEEDS_SUPPLEMENT")
        self.assertIn("check_expr", missing)

    def test_block_goes_human(self):
        bucket, _, _ = classify(self._rule(verdict="BLOCK"))
        self.assertEqual(bucket, "BLOCK_HUMAN")

    def test_terminal_state_done(self):
        bucket, _, _ = classify(self._rule(lifecycle_state="applied"))
        self.assertEqual(bucket, "DONE")

    def test_evolution_candidate(self):
        bucket, _, _ = classify({"verdict": "EVOLVE", "trigger": "t", "decision_basis": "b"})
        self.assertEqual(bucket, "QUEUE_EVOLUTION")

    def test_queue_summary_and_copy_isolation(self):
        q = Queue()
        q.add(self._rule())
        q.add(self._rule(proposal_id="P-2", checks=[]))
        s = q.summary()
        self.assertEqual(s["QUEUE_ADJUDICATION"], 1)
        self.assertEqual(s["NEEDS_SUPPLEMENT"], 1)
        recs = q.records()
        recs[0]["bucket"] = "TAMPERED"
        self.assertEqual(q.records()[0]["bucket"], "QUEUE_ADJUDICATION")

    def test_describe(self):
        d = Queue().describe()
        self.assertEqual(d["name"], "paihang")
        self.assertEqual(d["stage"], "m1")


if __name__ == "__main__":
    unittest.main()
