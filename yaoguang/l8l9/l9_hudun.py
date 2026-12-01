"""L9 决策护盾接口桩（op_022/023）—— 方案评估打分、风险分级。

道统出处：护盾（决策前的最后一道审视）。
提炼纪律：内部阈值与配额口径脱敏，本模块只给接口约定与形状校验，
真实打分与分级逻辑候令后专项提炼。

fail-closed：桩不给分数、不给等级结论，调用方不得把「桩」当「判」。
"""

import enum
from dataclasses import dataclass, field
from typing import Any, Dict, Tuple

_STUB_MSG = (
    "L9 决策护盾为接口桩：真实打分与风险分级逻辑属体系内安全资产，"
    "内部阈值与配额口径已脱敏，候令后专项提炼。"
)


class RiskLevel(enum.IntEnum):
    """风险等级的协议刻度（只定刻度名与序，不定阈值）。

    序值只用于比较高低，等级判定阈值属安全档案，不在桩内。
    """

    INFO = 10
    LOW = 20
    MEDIUM = 30
    HIGH = 40
    CRITICAL = 50


@dataclass(frozen=True)
class ScoreReport:
    """方案评估报告的协议形状（只描述结构，不含打分口径）。

    字段约定：
    - proposal_id: 方案标识，非空字符串；
    - dimensions:  维度名到得分的映射——桩只校验键为非空字符串，
                   维度集合与分值口径属安全档案；
    - verdict:     结论字段，桩上恒为 "STUB"（未裁决）；
    - notes:       备注元组，只增不覆盖。
    """

    proposal_id: str
    dimensions: Dict[str, Any] = field(default_factory=dict)
    verdict: str = "STUB"
    notes: Tuple[str, ...] = ()


def validate_score_report(report: ScoreReport) -> Tuple[bool, Tuple[str, ...]]:
    """校验评估报告形状。返回 (是否合法, 问题列表)。

    只查协议形状：方案标识非空、维度键非空字符串、结论字段合法；
    分值口径不在桩内判定。
    """
    problems = []
    if not isinstance(report, ScoreReport):
        return False, ("非 ScoreReport 类型",)
    if not isinstance(report.proposal_id, str) or not report.proposal_id.strip():
        problems.append("proposal_id 须为非空字符串")
    if not isinstance(report.dimensions, dict):
        problems.append("dimensions 须为映射")
    else:
        for key in report.dimensions:
            if not isinstance(key, str) or not key.strip():
                problems.append("dimensions 键须为非空字符串")
                break
    if report.verdict not in ("STUB", "PASS", "FAIL"):
        problems.append("verdict 只能为 STUB/PASS/FAIL")
    if not isinstance(report.notes, tuple):
        problems.append("notes 须为元组")
    return (len(problems) == 0, tuple(problems))


class ShieldStub:
    """决策护盾桩：只定接口，真实打分与分级一律 NotImplementedError。"""

    def evaluate(self, proposal: Dict[str, Any]) -> ScoreReport:
        """对方案做评估打分——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def grade(self, risk_factors: Tuple[str, ...]) -> RiskLevel:
        """对风险因素做分级——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def stamp(self, report: ScoreReport, verdict: str) -> ScoreReport:
        """在已有报告上落结论——桩上不可得，恒拒。

        真实实现应遵循只增不覆盖：返回带新结论的报告副本，不改原报告。
        """
        raise NotImplementedError(_STUB_MSG)
