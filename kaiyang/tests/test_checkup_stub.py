"""开阳体检班接口桩测试：形状校验、fail-closed、升级纪律。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from kaiyang.checkup import (
    CheckupItem,
    CheckupReport,
    CheckupStub,
    HealOrder,
    Severity,
    validate_checkup_item,
    validate_heal_order,
    validate_report,
)


class TestCheckupStub(unittest.TestCase):
    def test_item_shape(self):
        """体检项形状：合法通过，空名/空对象被拒。"""
        ok, problems = validate_checkup_item(
            CheckupItem(name="账本链校验", scope="ledger", probe="P1", cadence="每日")
        )
        self.assertTrue(ok)
        self.assertEqual(problems, ())

        ok, problems = validate_checkup_item(CheckupItem(name="", scope=" "))
        self.assertFalse(ok)
        self.assertEqual(len(problems), 2)

    def test_severity_order(self):
        """轻重刻度有序，只定刻度不定阈值。"""
        self.assertLess(Severity.INFO, Severity.MAJOR)
        self.assertLess(Severity.MAJOR, Severity.CRITICAL)

    def test_report_shape(self):
        """报告形状：合法通过；坏发现结构、坏结论被拒。"""
        report = CheckupReport(
            day="2026-12-01",
            items=("a",),
            findings=(("a", Severity.MINOR, "F1"),),
        )
        ok, problems = validate_report(report)
        self.assertTrue(ok)
        self.assertEqual(problems, ())
        self.assertEqual(report.verdict, "STUB")

        bad = CheckupReport(day="", items=None, findings=(("a", "MINOR", "F"),), verdict="MAYBE")
        ok, problems = validate_report(bad)
        self.assertFalse(ok)
        self.assertEqual(len(problems), 4)

    def test_heal_order_escalate_always_true(self):
        """派单升级纪律：桩上 escalate 恒为 True，改假即拒。"""
        ok, problems = validate_heal_order(HealOrder(target="t1"))
        self.assertTrue(ok)
        self.assertEqual(problems, ())

        bad = HealOrder(target="t1", escalate=False)
        ok, problems = validate_heal_order(bad)
        self.assertFalse(ok)
        self.assertEqual(len(problems), 1)

    def test_stub_fail_closed(self):
        """桩上体检/诊断/排班恒拒（fail-closed）。"""
        stub = CheckupStub()
        items = (CheckupItem(name="n", scope="s"),)
        with self.assertRaises(NotImplementedError):
            stub.run_checkup(items)
        with self.assertRaises(NotImplementedError):
            stub.diagnose(CheckupReport(day="d"))
        with self.assertRaises(NotImplementedError):
            stub.schedule(items)


if __name__ == "__main__":
    unittest.main(verbosity=2)
