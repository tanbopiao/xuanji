"""逆元算子单测：注册配对 / 冲销成 I / 域边界 / 可撤销演化 / 重复登记拒绝。"""
import importlib.util
import os
import unittest

_s = importlib.util.spec_from_file_location(
    "niyuan_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "niyuan.py"))
_n = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_n)


class T(unittest.TestCase):
    def setUp(self):
        self.state = {"truth": [], "pool": []}
        self.n = _n.Niyuan()
        # 正向：写入真值；逆元：撤销该写入
        self.n.register("skill_write",
                        forward=lambda t: self.state["truth"].append(t) or t,
                        inverse_fn=lambda: self.state["truth"].pop())

    def test_describe(self):
        d = self.n.describe()
        self.assertEqual(d["name"], "niyuan")
        self.assertEqual(d["stage"], "m1")

    def test_apply_undo_identity(self):
        """F ∘ F⁻¹ = I：冲销后回到作用前稳态。"""
        before = list(self.state["truth"])
        self.n.apply("skill_write", "新真值A")
        self.assertEqual(len(self.state["truth"]), 1)
        undone = self.n.undo()
        self.assertEqual(undone, ["skill_write"])
        self.assertEqual(self.state["truth"], before)
        self.assertEqual(self.n.describe()["active"], 0)

    def test_stack_order(self):
        """后进先冲销：逆元按作用逆序执行。"""
        self.n.apply("skill_write", "A")
        self.n.apply("skill_write", "B")
        self.n.undo(2)
        self.assertEqual(self.state["truth"], [])

    def test_undo_empty_safe(self):
        self.assertEqual(self.n.undo(), [])

    def test_duplicate_register_rejected(self):
        with self.assertRaises(ValueError):
            self.n.register("skill_write", lambda: None, lambda: None)

    def test_unregistered_apply(self):
        with self.assertRaises(KeyError):
            self.n.apply("ghost")

    def test_settled_threshold(self):
        """稳态打分 79 → 应逆变换；80 → 固化。"""
        self.assertTrue(self.n.settled(79))
        self.assertFalse(self.n.settled(80))

    def test_revert_trial(self):
        """可撤销演化：低分试错全冲销，不固化；达标试错保留。"""
        self.n.apply("skill_write", "试错结论X")
        r = self.n.revert_trial(60)
        self.assertTrue(r["reverted"])
        self.assertEqual(self.state["truth"], [])
        self.n.apply("skill_write", "达标结论Y")
        r = self.n.revert_trial(95)
        self.assertFalse(r["reverted"])
        self.assertEqual(self.state["truth"], ["达标结论Y"])


if __name__ == "__main__":
    unittest.main()
