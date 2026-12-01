import unittest
from jiheng import Metrics

class T(unittest.TestCase):
    def test_counter_accumulates(self):
        m = Metrics()
        for _ in range(5):
            m.incr("体检班次")
        m.incr("体检班次", 3)
        self.assertEqual(m.snapshot()["counters"]["体检班次"], 8)

    def test_observations_stats(self):
        m = Metrics()
        for v in (4, 2, 9, 2):
            m.observe("时延", v)
        s = m.snapshot()["observations"]["时延"]
        self.assertEqual(s["count"], 4)
        self.assertEqual(s["sum"], 17)
        self.assertEqual(s["min"], 2)
        self.assertEqual(s["max"], 9)

    def test_snapshot_isolation(self):
        m = Metrics()
        m.incr("c", 1)
        m.gauge("g", 10)
        m.observe("o", 5)
        snap = m.snapshot()
        snap["counters"]["c"] = 999        # 篡改快照
        snap["gauges"]["g"] = -1
        snap["observations"]["o"]["max"] = -1
        fresh = m.snapshot()
        self.assertEqual(fresh["counters"]["c"], 1)
        self.assertEqual(fresh["gauges"]["g"], 10)
        self.assertEqual(fresh["observations"]["o"]["max"], 5)

    def test_unknown_observe_auto_bucket(self):
        m = Metrics()
        b = m.observe("新指标", 3.5)
        self.assertEqual(b["count"], 1)
        self.assertEqual(b["min"], 3.5)
        self.assertEqual(m.snapshot()["observations"]["新指标"]["sum"], 3.5)

    def test_gauge_overwrites_current_value(self):
        m = Metrics()
        m.gauge("队列", 3)
        m.gauge("队列", 7)
        self.assertEqual(m.snapshot()["gauges"]["队列"], 7)

    def test_invalid_types_rejected(self):
        m = Metrics()
        with self.assertRaises(ValueError):
            m.incr("c", 1.5)
        with self.assertRaises(TypeError):
            m.observe("o", "不是数")

if __name__ == "__main__":
    unittest.main()
