"""洛书九级阈值：偏量分级与动作映射。

九宫数字即阈值刻度：
- 1-4 生数段：未发之变，只记账观察，交由系统自愈；
- 5 中五：基准锚点，一切度量的中心，不参与偏离；
- 6-9 成数段：已成之实，逐级加码直至回滚归中。
"""

import math
from dataclasses import dataclass

# 级位 -> (名称, 基础动作)
GRADES = {
    1: ("微偏", "observe"),
    2: ("小偏", "observe"),
    3: ("节律越限", "warn"),
    4: ("生数上限", "warn"),
    5: ("中五基准", "anchor"),
    6: ("成数入偏", "review"),
    7: ("成数加深", "throttle"),
    8: ("深度偏离", "throttle_hard"),
    9: ("极偏", "rollback"),
}

ANCHOR = 5


@dataclass
class MetricSpec:
    """单个指标的标定：基准值与每级步长。"""
    name: str
    baseline: float
    step: float
    unit: str = ""
    higher_is_deviation: bool = True  # False 表示低于基准才算偏离（如水位、余额）


def _steps(d: float, step: float) -> int:
    """偏离量折算级数，至少 1 级；步长非法时按最高级处理。"""
    if step <= 0:
        return 4
    return max(1, math.ceil(d / step))


def grade_value(spec: MetricSpec, value: float) -> int:
    """把观测值映射到 1-9 级；5 表示正处基准。"""
    d = (value - spec.baseline) * (1 if spec.higher_is_deviation else -1)
    if d <= 0:
        return ANCHOR
    return min(9, ANCHOR + _steps(d, spec.step))


def action_for(grade: int) -> str:
    return GRADES[grade][1]
