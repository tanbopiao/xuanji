"""天罡守护算子 —— 巡检·发现·处置·上报
道统出处：火斗讳·天罡，雨头火斗，斩邪破煞；工程映射：体系守护循环。
联动：发现异常 → 生成事件 → 交九枢状态机七步治乱 → 越阈上报维护者。
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "jiushu"))
from jiushu import JiushuMachine, Incident, ESCALATION_THRESHOLD  # noqa: E402

class TiangangGuard:
    """守护循环：探针巡检 → 异常成件 → 交枢处置 → 上报留痕。"""

    def __init__(self, probes=None):
        self.probes = dict(probes or {})     # {探针名: callable -> (ok, 严重度, 说明)}
        self.machine = JiushuMachine()
        self.reports = []                    # 需维护者复核的上报台账

    def patrol(self):
        findings = []
        for name, probe in self.probes.items():
            ok, severity, note = probe()
            if not ok:
                findings.append((name, severity, note))
        return findings

    def sweep(self):
        """一巡：探针全绿返回空台账；有异常逐件交九枢处置。"""
        results = []
        for name, severity, note in self.patrol():
            inc = Incident(kind=f"{name}:{note}", severity=severity)
            self.machine.handle(inc)
            if inc.escalated:
                self.reports.append({"probe": name, "severity": severity,
                                     "note": note, "action": "上报维护者人工复核"})
            results.append({"probe": name, "severity": severity,
                            "resolved": inc.resolved, "escalated": inc.escalated})
        return results
