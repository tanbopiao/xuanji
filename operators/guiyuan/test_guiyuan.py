import unittest
from guiyuan import Guiyuan


class T(unittest.TestCase):
    def test_same_physical_point_same_token_across_hardware(self):
        """跨硬件泛化：两套不同布局硬件，同一物理点的令牌同位。"""
        g = Guiyuan()
        # 硬件A：4 通道方阵（磁触觉风格）
        g.register_source("mag_4x1", [(0.0, 0.5), (0.34, 0.5), (0.67, 0.5), (1.0, 0.5)])
        # 硬件B：3 通道异布局（视触觉风格），但第2通道物理位置与A的第2通道一致
        g.register_source("vis_3x1", [(0.1, 0.2), (0.34, 0.5), (0.9, 0.9)])
        ta = g.encode("mag_4x1", 1)
        tb = g.encode("vis_3x1", 1)
        self.assertEqual(ta["pos"], tb["pos"])
        self.assertTrue(g.align(ta, tb))

    def test_unknown_source_rejected(self):
        """未登记的源不得凭空编码（先登记后行事）。"""
        g = Guiyuan()
        with self.assertRaises(KeyError):
            g.encode("没见过", 0)

    def test_re_register_forbidden(self):
        """只增不覆盖：同名源重复登记必须拒绝。"""
        g = Guiyuan()
        g.register_source("s", [(0.0, 0.0)])
        with self.assertRaises(ValueError):
            g.register_source("s", [(0.5, 0.5)])

    def test_channel_bounds_and_coords(self):
        """通道越界与非归一化坐标都要拦住。"""
        g = Guiyuan()
        g.register_source("s", [(0.0, 0.0), (1.0, 1.0)])
        with self.assertRaises(IndexError):
            g.encode("s", 2)
        with self.assertRaises(ValueError):
            g.register_source("bad", [(1.2, 0.0)])

    def test_token_is_quantized_grid(self):
        """令牌是量化坐标：下游只认令牌，不认硬件。"""
        g = Guiyuan()
        g.register_source("s", [(0.5, 0.5)])
        t = g.encode("s", 0, value=0.7)
        self.assertEqual(t["token"], "GY.128.128")
        self.assertAlmostEqual(t["value"], 0.7)

    def test_registry_only_grows(self):
        """登记台账只增不覆盖。"""
        g = Guiyuan()
        g.register_source("a", [(0.0, 0.0)])
        g.register_source("b", [(0.0, 0.0)])
        self.assertEqual(len(g.registry()), 2)


if __name__ == "__main__":
    unittest.main()
