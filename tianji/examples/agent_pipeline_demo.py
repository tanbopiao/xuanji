"""天玑仓串联示例：一条智能体工程流水线。

七步走：
1. 天转：任务指令编译为有序指令列表；
2. 巡衡：探各节点水位，记账察偏；
3. 行辕：按候选序选路（故障沿备选链切换）；
4. 外联：外域链路探活；
5. 云篆：部署清单编译并干跑；
6. 恒正：节点心跳与活性判定；
7. 衡恒：全程度量入仪表。

在总仓根目录运行：PYTHONPATH=. python3 tianji/examples/agent_pipeline_demo.py
"""

import sys

from operators.hengzheng.hengzheng import Heartbeat
from operators.jiheng.jiheng import Metrics
from operators.tianzhuan.tianzhuan import Edict
from operators.wailian.wailian import Wailian
from operators.xingyuan.xingyuan import Xingyuan
from operators.xunheng.xunheng import Xunheng
from operators.yunzhuan.yunzhuan import Deploy


def main():
    print("== 天玑 · 智能体工程流水线演示 ==\n")
    metrics = Metrics()

    # 1. 天转：指令编译
    edict = Edict()
    steps = edict.compile("巡查 节点甲\n采集 指标乙\n上报 台账丙")
    metrics.incr("指令编译")
    print(f"[天转] 编译 {len(steps)} 条指令：{' → '.join(s['verb'] + s['object'] for s in steps)}")

    # 2. 巡衡：水位探针
    xunheng = Xunheng()
    xunheng.probe("节点甲", level=0.85)
    xunheng.probe("节点乙", level=0.30)   # 低于低水位线，告警外送
    alerts = []
    xunheng2 = Xunheng(alert_sink=alerts.append)
    xunheng2.probe("节点丙", level=0.10)
    metrics.gauge("最低水位", min(r["level"] for r in xunheng.ledger()))
    print(f"[巡衡] 记账 {len(xunheng.ledger())} 笔；低水位告警演示：{len(alerts)} 条（节点丙 0.10）")

    # 3. 行辕：选路（干路由）
    router = Xingyuan()
    receipt = router.route("体检", model_pool=[{"id": "节点甲", "tags": ["体检"], "quota": 5},
                                               {"id": "节点乙", "tags": ["体检"], "quota": 3}])
    metrics.incr("选路")
    print(f"[行辕] 选中 {receipt['target_node_id']}（状态 {receipt['route_status']}）")

    # 4. 外联：链路探活（注入假探针，不真发请求）
    wailian = Wailian(links={"示例链路": ("http://example.invalid", "extra")},
                      fetch=lambda url, timeout: 200)
    report = wailian.probe_all(timeout=0.1)
    metrics.incr("链路探活")
    print(f"[外联] 探活 {report['green'] + report['yellow'] + report['red']} 条链路，"
          f"绿 {report['green']} 红 {report['red']}")

    # 5. 云篆：部署清单干跑
    deploy = Deploy()

    class FakeExecutor:
        calls = []

        def __call__(self, step):
            self.calls.append(step)

    records = deploy.dry_run({"steps": [{"action": "发布", "target": "算子包"},
                                        {"action": "验证", "target": "算子包"}]},
                             FakeExecutor())
    metrics.incr("部署干跑")
    print(f"[云篆] 干跑 {len(records)} 步：{' → '.join(r['action'] for r in records)}")

    # 6. 恒正：心跳活性
    hb = Heartbeat()
    hb.beat("节点甲", note="流水线演示")
    metrics.incr("心跳")
    print(f"[恒正] 节点甲活性：{hb.check('节点甲')}")

    # 7. 衡恒：全程度量
    snap = metrics.snapshot()
    print(f"[衡恒] 计数 {snap['counters']}，仪表 {snap['gauges']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
