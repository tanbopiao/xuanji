"""天玑仓测试：智能体工程流水线八算子串联。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from operators.hengzheng.hengzheng import Heartbeat
from operators.jiheng.jiheng import Metrics
from operators.tianzhuan.tianzhuan import Edict
from operators.wailian.wailian import Wailian
from operators.xingyuan.xingyuan import Xingyuan
from operators.xunheng.xunheng import Xunheng
from operators.yunzhuan.yunzhuan import Deploy


class TestTianjiPipeline(unittest.TestCase):
    def test_edict_compile_order(self):
        """天转：指令保序编译，未知动词拒绝。"""
        edict = Edict()
        steps = edict.compile("巡查 甲\n上报 乙")
        self.assertEqual([s["verb"] for s in steps], ["巡查", "上报"])
        with self.assertRaises(ValueError):
            edict.compile("乱来 甲")

    def test_xunheng_low_water_alert(self):
        """巡衡：低水位告警外送，不自行熔断。"""
        alerts = []
        xh = Xunheng(alert_sink=alerts.append)
        xh.probe("节点", level=0.05)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["kind"], "LOW_WATER")

    def test_xingyuan_route_and_fallback(self):
        """行辕：首选故障沿备选链切换。"""
        router = Xingyuan()
        pool = [{"id": "甲", "tags": ["体检"], "quota": 5},
                {"id": "乙", "tags": ["体检"], "quota": 3}]
        r = router.route("体检", pool, transport=lambda nid, p: (_ for _ in ()).throw(RuntimeError) if nid == "甲" else None)
        self.assertEqual(r["target_node_id"], "乙")
        self.assertEqual(r["route_status"], "FALLBACK")

    def test_wailian_dead_link(self):
        """外联：探活异常链路进死链清单。"""
        def broken_fetch(url, timeout):
            raise RuntimeError("连接失败")

        wl = Wailian(links={"断链": ("http://example.invalid", "extra")}, fetch=broken_fetch)
        report = wl.probe_all(timeout=0.1)
        self.assertEqual(len(wl.dead_links(report)), 1)

    def test_yunzhuan_rollback(self):
        """云篆：回滚计划逆序生成。"""
        deploy = Deploy()
        plan = deploy.plan({"steps": [{"action": "发布", "target": "包", "rollback": "下线"},
                                      {"action": "验证", "target": "包"}]})
        rb = deploy.rollback(plan)
        self.assertEqual([s["action"] for s in rb], ["undo:验证", "下线"])

    def test_hengzheng_liveness(self):
        """恒正：有心跳判活，无心跳进失联清单。"""
        hb = Heartbeat()
        hb.beat("节点")
        self.assertTrue(hb.check("节点"))
        self.assertEqual(hb.stale_nodes(), [])

    def test_jiheng_snapshot(self):
        """衡恒：计数与仪表入快照。"""
        m = Metrics()
        m.incr("事件", 3)
        m.gauge("水位", 0.5)
        snap = m.snapshot()
        self.assertEqual(snap["counters"]["事件"], 3)
        self.assertEqual(snap["gauges"]["水位"], 0.5)

    def test_full_pipeline(self):
        """全链路：指令→水位→选路→部署→心跳→度量。"""
        m = Metrics()
        steps = Edict().compile("巡查 节点\n生长 谱系")
        m.incr("指令", len(steps))
        xh = Xunheng()
        xh.probe("节点", level=0.9)
        r = Xingyuan().route("体检", [{"id": "节点", "tags": ["体检"], "quota": 5}])
        m.incr("选路")
        hb = Heartbeat()
        hb.beat(r["target_node_id"])
        self.assertTrue(hb.check(r["target_node_id"]))
        self.assertEqual(m.snapshot()["counters"]["指令"], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
