# -*- coding: utf-8 -*-
"""正反合三关算子测试：三关全过、逐关缺项命中。"""
import unittest

from zhengfanhe import validate


def good_review():
    return {
        "gate1_line_check": {"checked_count": 12, "fixed": 2, "conclusion": "通过"},
        "gate2_ai_flavor_removed": True,
        "gate3_four_questions": {"evidence": "实测复现", "strength": "逐行追踪",
                                 "overreach": "无", "challenge": "已补对照"},
    }


class TestValidate(unittest.TestCase):
    def test_all_gates_pass(self):
        self.assertTrue(validate(good_review())["ok"])

    def test_gate1_missing(self):
        r = good_review()
        r.pop("gate1_line_check")
        out = validate(r)
        self.assertIn("第一关", out["findings"][0])

    def test_gate1_no_conclusion(self):
        r = good_review()
        r["gate1_line_check"] = {"checked_count": 5}
        out = validate(r)
        self.assertTrue(any("第一关" in f for f in out["findings"]))

    def test_gate2_missing(self):
        r = good_review()
        r["gate2_ai_flavor_removed"] = False
        out = validate(r)
        self.assertTrue(any("第二关" in f for f in out["findings"]))

    def test_gate3_partial(self):
        r = good_review()
        r["gate3_four_questions"] = {"evidence": "实测复现"}
        out = validate(r)
        self.assertTrue(any("第三关" in f for f in out["findings"]))
        self.assertIn("strength", out["findings"][-1])

    def test_empty_review_fails_all(self):
        out = validate({})
        self.assertFalse(out["ok"])
        self.assertEqual(len(out["findings"]), 3)


if __name__ == "__main__":
    unittest.main()
