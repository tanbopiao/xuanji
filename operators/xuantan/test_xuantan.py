import unittest
from xuantan import Sentinel

class T(unittest.TestCase):
    def test_default_deny(self):
        s = Sentinel()
        self.assertFalse(s.check("访客", "档案库", "读"))

    def test_deny_beats_allow(self):
        s = Sentinel()
        s.add_rule("工蜂", "中枢", "写", True)
        s.add_rule("工蜂", "中枢", "写", False)     # 后到的 deny
        self.assertFalse(s.check("工蜂", "中枢", "写"))
        # 反向顺序：先 deny 后 allow，deny 仍优先
        s2 = Sentinel()
        s2.add_rule("工蜂", "中枢", "写", False)
        s2.add_rule("工蜂", "中枢", "写", True)
        self.assertFalse(s2.check("工蜂", "中枢", "写"))

    def test_allow_path(self):
        s = Sentinel()
        s.add_rule("守卫", "中枢", "读", True)
        self.assertTrue(s.check("守卫", "中枢", "读"))
        self.assertFalse(s.check("守卫", "中枢", "写"))   # 未登记动作仍默认拒绝

    def test_audit_append_only(self):
        s = Sentinel()
        s.add_rule("工蜂", "中枢", "读", True)
        s.check("工蜂", "中枢", "读")
        s.check("工蜂", "中枢", "写")
        log = s.audit()
        self.assertEqual([e["seq"] for e in log], [1, 2])
        self.assertFalse(log[1]["allowed"])
        # 篡改副本不影响原账
        log[0]["allowed"] = not log[0]["allowed"]
        self.assertFalse(s.audit()[0]["allowed"])   # 原账不受副本篡改影响
        self.assertEqual(len(s.audit()), 2)               # 只增不覆盖

if __name__ == "__main__":
    unittest.main()
