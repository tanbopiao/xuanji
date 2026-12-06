"""漂移监测算子：偏量分级 + 偏离时长升级 + 回归动作派发。

时间维度沿用体系既定节律：偏离 1 个周期观察、2 个周期预警、
3 个周期按级位动作执行（三为节律默认值）。
"""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

from luoshu_thresholds import ANCHOR, GRADES, MetricSpec, action_for, grade_value

# 时长升级：连续偏离周期数 -> 动作覆盖
DURATION_ESCALATION = {1: "observe", 2: "warn"}


@dataclass
class DriftReport:
    metric: str
    value: float
    grade: int
    grade_name: str
    action: str
    consecutive: int
    note: str = ""

    def as_line(self) -> str:
        return (f"[{self.metric}] 观测 {self.value} -> 级位 {self.grade}（{self.grade_name}），"
                f"连续偏离 {self.consecutive} 轮，动作 {self.action}{self.note}")


class DriftMonitor:
    """注册指标、喂观测值、产出分级报告与回归动作。"""

    def __init__(self) -> None:
        self._specs: Dict[str, MetricSpec] = {}
        self._streak: Dict[str, int] = {}
        self._hooks: Dict[str, Callable[[DriftReport], None]] = {}

    def register(self, spec: MetricSpec,
                 on_action: Optional[Callable[[DriftReport], None]] = None) -> None:
        self._specs[spec.name] = spec
        self._streak.setdefault(spec.name, 0)
        if on_action is not None:
            self._hooks[spec.name] = on_action

    def feed(self, metric: str, value: float) -> DriftReport:
        if metric not in self._specs:
            raise KeyError(f"未注册指标：{metric}")
        spec = self._specs[metric]
        grade = grade_value(spec, value)

        if grade == ANCHOR:
            self._streak[metric] = 0
            return DriftReport(metric, value, ANCHOR, GRADES[ANCHOR][0], "none", 0)

        self._streak[metric] += 1
        n = self._streak[metric]
        base_action = action_for(grade)
        # 时长升级：前两个周期只观察/预警，第三周期起执行级位动作
        action = DURATION_ESCALATION.get(n, base_action)
        note = "（第3轮起按级位执行）" if n >= 3 else ""
        report = DriftReport(metric, value, grade, GRADES[grade][0], action, n, note)
        hook = self._hooks.get(metric)
        if hook is not None and action not in ("observe", "warn"):
            hook(report)
        return report

    def streak(self, metric: str) -> int:
        return self._streak.get(metric, 0)


@dataclass
class MetricPair:
    """对宫互补：两个指标之和应恒等于定值（默认 10，对宫和十）。"""
    name: str
    left: str
    right: str
    total: float = 10
    tolerance: float = 0.0


@dataclass
class PairReport:
    pair: str
    left_value: float
    right_value: float
    total: float
    balanced: bool
    note: str = ""


class SymmetryCheck:
    """成对指标互补校验：单点各自正常、关系失衡即结构漂移，直接最高级回归。"""

    def __init__(self, monitor: DriftMonitor) -> None:
        self._monitor = monitor
        self._pairs: List[MetricPair] = []
        self._latest: Dict[str, float] = {}

    def register(self, pair: MetricPair) -> None:
        self._pairs.append(pair)

    def check(self) -> List[PairReport]:
        reports: List[PairReport] = []
        for p in self._pairs:
            specs = self._monitor._specs
            if p.left not in specs or p.right not in specs:
                reports.append(PairReport(p.name, float("nan"), float("nan"),
                                          p.total, False, "指标未注册"))
                continue
            lv = self._latest.get(p.left)
            rv = self._latest.get(p.right)
            if lv is None or rv is None:
                reports.append(PairReport(p.name, float("nan"), float("nan"),
                                          p.total, False, "尚无观测值"))
                continue
            balanced = abs((lv + rv) - p.total) <= p.tolerance
            note = "" if balanced else "对称性断裂：成对指标失衡，触发最高级回归"
            reports.append(PairReport(p.name, lv, rv, p.total, balanced, note))
        return reports

    def observe(self, metric: str, value: float) -> None:
        """记录最新观测值，供成对校验使用。"""
        self._latest[metric] = value
