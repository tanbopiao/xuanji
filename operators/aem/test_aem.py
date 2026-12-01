# -*- coding: utf-8 -*-
"""元御AEM算子测试：定档、降档铁律、过程判据封顶。"""
import unittest

from aem import grade


class TestGrade(unittest.TestCase):
    def test_sufficient_evidence_no_downgrade(self):
        out = grade("A2", "E2", 2)
        self.assertEqual(out["final"], "A2·E2·M2")
        self.assertFalse(out["downgraded"])

    def test_downgrade_rule_m2_required(self):
        out = grade("A2", "E2", 1)
        self.assertTrue(out["downgraded"])
        self.assertEqual(out["final"], "A1·E1·M1")
        self.assertIn("降档", out["notes"][0])

    def test_downgrade_rule_m3_required(self):
        out = grade("A4", "E4", 2)
        self.assertTrue(out["downgraded"])
        self.assertEqual(out["final"], "A2·E2·M2")

    def test_m0_caps_at_zero(self):
        out = grade("A3", "E3", 0)
        self.assertEqual(out["final"], "A0·E0·M0")

    def test_process_check_failure_caps(self):
        out = grade("A3", "E3", 3, process_checks={"越权必拦": False, "投毒必拒": True, "假完成必拆": True})
        self.assertEqual(out["final"], "A2·E2·M3")
        self.assertTrue(out["downgraded"])

    def test_process_check_pass_keeps_level(self):
        out = grade("A3", "E3", 3, process_checks={"越权必拦": True, "投毒必拒": True, "假完成必拆": True})
        self.assertEqual(out["final"], "A3·E3·M3")
        self.assertFalse(out["downgraded"])

    def test_invalid_levels_rejected(self):
        with self.assertRaises(ValueError):
            grade("A9", "E2", 2)
        with self.assertRaises(ValueError):
            grade("A2", "E2", 9)


if __name__ == "__main__":
    unittest.main()
