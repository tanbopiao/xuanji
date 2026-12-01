# -*- coding: utf-8 -*-
"""透明度标尺算子测试：S1–S7 逐条命中与全过。"""
import unittest

from toumingdu import lint


def good_report():
    return {"dataset": "d", "dataset_version": "1.0", "answer_model": "a", "judge_model": "j",
            "eval_config": "c", "eval_commit": "abc", "run_date": "2026-12-01",
            "items": [{"question": "q", "verdict": "pass", "reason": "r"}],
            "weakest_reported": True, "reproducible": True}


class TestLint(unittest.TestCase):
    def test_clean_report_passes(self):
        self.assertTrue(lint(good_report())["ok"])

    def test_s1_missing_declaration(self):
        r = good_report()
        r.pop("judge_model")
        out = lint(r)
        self.assertFalse(out["ok"])
        self.assertEqual(out["findings"][0]["clause"], "S1")

    def test_s2_total_only_rejected(self):
        r = good_report()
        r["items"] = []
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S2", clauses)

    def test_s2_incomplete_item_records(self):
        r = good_report()
        r["items"] = [{"question": "q", "verdict": "pass"}]
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S2", clauses)

    def test_s3_weakest_hidden(self):
        r = good_report()
        r["weakest_reported"] = False
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S3", clauses)

    def test_s4_undeclared_exclusion_impact(self):
        r = good_report()
        r["exclusions"] = ["adversarial"]
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S4", clauses)

    def test_s5_mixed_comparison(self):
        r = good_report()
        r["competitor_scores_mixed"] = True
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S5", clauses)

    def test_s6_silent_failure(self):
        r = good_report()
        r["silent_failures_cached"] = True
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S6", clauses)

    def test_s7_neither_reproducible_nor_marked(self):
        r = good_report()
        r["reproducible"] = False
        clauses = {f["clause"] for f in lint(r)["findings"]}
        self.assertIn("S7", clauses)

    def test_s7_marked_not_reproducible_is_honest(self):
        r = good_report()
        r["reproducible"] = False
        r["marked_not_reproducible"] = True
        self.assertTrue(lint(r)["ok"])


if __name__ == "__main__":
    unittest.main()
