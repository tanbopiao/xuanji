import unittest

from xiaolv import assess, FitnessPhi


class T(unittest.TestCase):
    RUN = {"run_tag": "20261201", "mode": "ACTIVE",
           "summary": {"truth_units": 3, "new_truth": 2, "conflicts": 0,
                       "promoted_candidates": 1, "lessons_written": 1, "avg_purity": 92.5},
           "upload": {"stages": {"S6_REPORT": {"posted": 1}}}}

    def test_empty_input_not_evaluable(self):
        rep = assess([])
        self.assertEqual(rep["phi_status"], "NOT_EVALUABLE")
        self.assertIsNone(rep["system_level"]["idle_rate"])

    def test_daily_aggregation(self):
        rep = assess([self.RUN])
        sl = rep["system_level"]
        self.assertEqual(sl["window"]["runs"], 1)
        self.assertEqual(sl["output_rate_per_run"], 3.0)
        self.assertEqual(sl["idle_rate"], 0.0)
        self.assertEqual(sl["posted_total"], 1)

    def test_reuse_ratio(self):
        idx = {"a": {"count": 1}, "b": {"count": 3}, "c": {"count": 2}}
        rep = assess([], truth_index=idx)
        self.assertEqual(rep["system_level"]["reuse_ratio"], round(2 / 3, 3))

    def test_proposal_lifecycle_and_evaluable(self):
        proposals = [
            {"proposal_id": "P-1", "status": "proposed"},
            {"proposal_id": "P-2", "status": "applied", "applied_at": "2026-11-30T10:00:00"},
        ]
        rep = assess([], proposals=proposals)
        self.assertEqual(rep["state_machine"]["proposed"], 1)
        self.assertEqual(rep["state_machine"]["applied"], 1)
        self.assertEqual(rep["phi_status"], "EVALUABLE")
        self.assertEqual(rep["evaluable_proposals"], ["P-2"])

    def test_facade_describe(self):
        f = FitnessPhi()
        f.add_run(self.RUN)
        rep = f.assess()
        self.assertEqual(rep["system_level"]["window"]["runs"], 1)
        d = f.describe()
        self.assertEqual(d["name"], "xiaolv")
        self.assertEqual(d["stage"], "m1")


if __name__ == "__main__":
    unittest.main()
