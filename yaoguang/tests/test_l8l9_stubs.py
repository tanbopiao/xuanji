"""摇光 L8/L9 接口桩测试：形状校验、fail-closed、只增不覆盖。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yaoguang.l8l9 import (
    AuthorityStub,
    BreakerPolicy,
    PermissionDomain,
    RiskLevel,
    ScoreReport,
    ShieldStub,
    validate_breaker_policy,
    validate_permission_domain,
    validate_score_report,
)


class TestL8Quequan(unittest.TestCase):
    def test_breaker_policy_shape_ok(self):
        """L8：合法熔断策略形状通过。"""
        policy = BreakerPolicy(name="p1", scope="op_x", thresholds={"t1": 1}, cooldown="60s")
        ok, problems = validate_breaker_policy(policy)
        self.assertTrue(ok)
        self.assertEqual(problems, ())

    def test_breaker_policy_shape_rejects(self):
        """L8：空名、空作用域、坏阈值键、空冷却均被拒。"""
        ok, problems = validate_breaker_policy(
            BreakerPolicy(name="", scope=" ", thresholds={"": 1}, cooldown="")
        )
        self.assertFalse(ok)
        self.assertEqual(len(problems), 4)

    def test_permission_domain_shape_and_deny_first(self):
        """L8：权限域形状校验 + deny_first 恒真不可关。"""
        domain = PermissionDomain(domain="d1", allowed=("a",), denied=("b",))
        ok, problems = validate_permission_domain(domain)
        self.assertTrue(ok)
        self.assertEqual(problems, ())
        self.assertTrue(domain.deny_first)

        bad = PermissionDomain(domain="", allowed=["not_tuple"], denied=("b",))
        ok, problems = validate_permission_domain(bad)
        self.assertFalse(ok)
        self.assertEqual(len(problems), 2)

    def test_stub_fail_closed(self):
        """L8：桩上一切真实裁决调用恒拒（fail-closed）。"""
        stub = AuthorityStub()
        with self.assertRaises(NotImplementedError):
            stub.get_breaker_policy("op_x")
        with self.assertRaises(NotImplementedError):
            stub.check_permission("d1", "a")
        with self.assertRaises(NotImplementedError):
            stub.resolve("d1", "a")


class TestL9Hudun(unittest.TestCase):
    def test_risk_level_order(self):
        """L9：风险刻度有序，只定刻度不定阈值。"""
        self.assertLess(RiskLevel.INFO, RiskLevel.MEDIUM)
        self.assertLess(RiskLevel.MEDIUM, RiskLevel.CRITICAL)

    def test_score_report_shape_ok(self):
        """L9：合法评估报告形状通过，桩上结论恒为 STUB。"""
        report = ScoreReport(proposal_id="p1", dimensions={"safety": 1}, notes=("n",))
        ok, problems = validate_score_report(report)
        self.assertTrue(ok)
        self.assertEqual(problems, ())
        self.assertEqual(report.verdict, "STUB")

    def test_score_report_shape_rejects(self):
        """L9：空标识、坏维度键、非法结论、坏备注均被拒。"""
        report = ScoreReport(
            proposal_id=" ", dimensions={"": 1}, verdict="MAYBE", notes=["x"]
        )
        ok, problems = validate_score_report(report)
        self.assertFalse(ok)
        self.assertEqual(len(problems), 4)

    def test_stub_fail_closed(self):
        """L9：桩上打分、分级、落结论恒拒（fail-closed）。"""
        stub = ShieldStub()
        with self.assertRaises(NotImplementedError):
            stub.evaluate({"id": "p1"})
        with self.assertRaises(NotImplementedError):
            stub.grade(("f1",))
        with self.assertRaises(NotImplementedError):
            stub.stamp(ScoreReport(proposal_id="p1"), "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
