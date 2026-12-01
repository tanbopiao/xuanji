"""开阳仓测试：守护自愈闭环三算子串联。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from operators.jiushu.jiushu import ESCALATION_THRESHOLD, Incident, JiushuMachine
from operators.nuwa.nuwa import LAYERS, NuwaEngine
from operators.tiangang.guard import TiangangGuard


class TestKaiyangLoop(unittest.TestCase):
    def test_guard_green_sweep(self):
        """天罡：探针全绿一巡空台账。"""
        guard = TiangangGuard(probes={"健康": lambda: (True, 0, "正常")})
        self.assertEqual(guard.sweep(), [])

    def test_jiushu_seven_steps_in_order(self):
        """九枢：轻症七步定序不跳步。"""
        machine = JiushuMachine()
        inc = machine.handle(Incident(kind="缓存抖动", severity=3))
        self.assertTrue(inc.resolved)
        self.assertFalse(inc.escalated)
        self.assertTrue(machine.audit_order(inc))

    def test_jiushu_escalation(self):
        """九枢：重症逾阈不做自治，上报人工。"""
        machine = JiushuMachine()
        inc = machine.handle(Incident(kind="哈希漂移", severity=ESCALATION_THRESHOLD))
        self.assertTrue(inc.escalated)
        self.assertFalse(inc.resolved)

    def test_nuwa_convergence(self):
        """女娲：应急堵漏是瞬态，五层修复后四真收敛。"""
        nuwa = NuwaEngine()
        self.assertEqual(nuwa.emergency_patch(), "patched-temporary")
        self.assertFalse(nuwa.converged())
        self.assertEqual(nuwa.repair(), "converged")
        self.assertEqual(nuwa.nested, list(LAYERS))
        self.assertTrue(nuwa.converged())

    def test_full_loop(self):
        """全链路：巡检→治乱→修复，重症上报件由女娲收口。"""
        guard = TiangangGuard(probes={"服务假死": lambda: (False, 9, "重症")})
        results = guard.sweep()
        self.assertEqual(len(guard.reports), 1)
        nuwa = NuwaEngine()
        nuwa.emergency_patch()
        nuwa.repair()
        self.assertTrue(nuwa.converged())
        self.assertEqual(results[0]["escalated"], True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
