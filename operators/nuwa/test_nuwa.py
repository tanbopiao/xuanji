import unittest
from nuwa import NuwaEngine, LAYERS

class T(unittest.TestCase):
    def test_nesting_invariant(self):
        # 五层闭球嵌套：内层严格属于外层，顺序不可乱
        self.assertEqual(LAYERS, ("金", "木", "水", "火", "土"))
    def test_emergency_is_temporary(self):
        e = NuwaEngine()
        self.assertEqual(e.emergency_patch(), "patched-temporary")
        self.assertFalse(e.converged())          # 链环堵漏≠稳态收敛
    def test_full_pipeline_converges(self):
        e = NuwaEngine()
        self.assertEqual(e.repair(), "converged")
        self.assertEqual(e.nested, list(LAYERS))
        self.assertEqual(len(e.stages_done), 6)  # 六段流水线不跳步
        self.assertTrue(e.converged())
    def test_halfway_not_converged(self):
        e = NuwaEngine()
        e.nested = list(LAYERS)                  # 只组装不缝合
        self.assertFalse(e.converged())

if __name__ == "__main__":
    unittest.main()
