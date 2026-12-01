"""开阳体检班机制接口桩——每日体检班调度编排、自诊断自修复闭环编排。

道统出处：体检班（每日按册巡检，异常成件，轻症自治、重症上报）。
提炼纪律：排班实值、内部阈值与处置口径属体系内档案，一道不带出；
本模块只给接口约定与形状校验，真实实现候令后专项提炼。

fail-closed：桩上一切真实编排调用一律 NotImplementedError；
升级纪律为轻症自治、重症逾阈上报——桩上不判定轻重，一律上报口径留待实现。
"""

import enum
from dataclasses import dataclass, field
from typing import Any, Dict, Tuple

_STUB_MSG = (
    "开阳体检班机制为接口桩：真实体检/诊断/派单编排属体系内活资产，"
    "排班实值与内部阈值已脱敏，候令后专项提炼。"
)


class Severity(enum.IntEnum):
    """异常轻重的协议刻度（只定刻度名与序，不定判定阈值）。

    序值只用于比较轻重；轻重判定阈值属体系内档案，不在桩内。
    """

    INFO = 10
    MINOR = 20
    MAJOR = 30
    CRITICAL = 40


@dataclass(frozen=True)
class CheckupItem:
    """体检项的协议形状（只描述结构，不含排班实值）。

    字段约定：
    - name:    体检项名，非空字符串；
    - scope:   体检对象标识（如算子名、仓所引用名），非空字符串；
    - probe:   探针引用名（非探针实值，真实探针属体系内档案）；
    - cadence: 节律描述（协议层为不透明字符串，语义由实现方定义）。
    """

    name: str
    scope: str
    probe: str = "UNSPECIFIED"
    cadence: str = "UNSPECIFIED"


@dataclass(frozen=True)
class CheckupReport:
    """体检报告的协议形状（只描述结构，不含判读口径）。

    字段约定：
    - day:       体检日标识，非空字符串（绝对日期口径由实现方定义）；
    - items:     已过体检项名元组；
    - findings:  发现元组，每项为 (体检项名, 严重度, 说明引用名)；
    - verdict:   结论字段，桩上恒为 "STUB"（未判读）。
    """

    day: str
    items: Tuple[str, ...] = ()
    findings: Tuple[Tuple[str, Severity, str], ...] = ()
    verdict: str = "STUB"


@dataclass(frozen=True)
class HealOrder:
    """修复派单的协议形状（只描述结构，不含处置口径）。

    字段约定：
    - target:    修复对象标识，非空字符串；
    - severity:  异常轻重（Severity）；
    - strategy:  处置策略引用名（非策略实值）；
    - escalate:  是否升级人工——桩上恒为 True（fail-closed：
                 未取得真实判读前一律按上报口径）。
    """

    target: str
    severity: Severity = Severity.INFO
    strategy: str = "UNSPECIFIED"
    escalate: bool = True


def validate_checkup_item(item: CheckupItem) -> Tuple[bool, Tuple[str, ...]]:
    """校验体检项形状。返回 (是否合法, 问题列表)。"""
    problems = []
    if not isinstance(item, CheckupItem):
        return False, ("非 CheckupItem 类型",)
    if not isinstance(item.name, str) or not item.name.strip():
        problems.append("name 须为非空字符串")
    if not isinstance(item.scope, str) or not item.scope.strip():
        problems.append("scope 须为非空字符串")
    if not isinstance(item.probe, str) or not item.probe:
        problems.append("probe 须为非空字符串")
    if not isinstance(item.cadence, str) or not item.cadence:
        problems.append("cadence 须为非空字符串")
    return (len(problems) == 0, tuple(problems))


def validate_report(report: CheckupReport) -> Tuple[bool, Tuple[str, ...]]:
    """校验体检报告形状。返回 (是否合法, 问题列表)。

    只查协议形状：日期标识非空、发现元组结构合法、结论字段合法；
    判读口径不在桩内判定。
    """
    problems = []
    if not isinstance(report, CheckupReport):
        return False, ("非 CheckupReport 类型",)
    if not isinstance(report.day, str) or not report.day.strip():
        problems.append("day 须为非空字符串")
    if not isinstance(report.items, tuple):
        problems.append("items 须为元组")
    if not isinstance(report.findings, tuple):
        problems.append("findings 须为元组")
    else:
        for finding in report.findings:
            if not (
                isinstance(finding, tuple)
                and len(finding) == 3
                and isinstance(finding[0], str)
                and isinstance(finding[1], Severity)
                and isinstance(finding[2], str)
            ):
                problems.append("findings 每项须为 (项名, 严重度, 说明引用名)")
                break
    if report.verdict not in ("STUB", "PASS", "FAIL"):
        problems.append("verdict 只能为 STUB/PASS/FAIL")
    return (len(problems) == 0, tuple(problems))


def validate_heal_order(order: HealOrder) -> Tuple[bool, Tuple[str, ...]]:
    """校验修复派单形状。返回 (是否合法, 问题列表)。"""
    problems = []
    if not isinstance(order, HealOrder):
        return False, ("非 HealOrder 类型",)
    if not isinstance(order.target, str) or not order.target.strip():
        problems.append("target 须为非空字符串")
    if not isinstance(order.severity, Severity):
        problems.append("severity 须为 Severity 刻度")
    if not isinstance(order.strategy, str) or not order.strategy:
        problems.append("strategy 须为非空引用名")
    if order.escalate is not True:
        problems.append("桩上 escalate 恒为 True（未取得真实判读前一律上报口径）")
    return (len(problems) == 0, tuple(problems))


class CheckupStub:
    """体检班桩：只定接口，真实体检/诊断/派单一律 NotImplementedError。"""

    def run_checkup(self, items: Tuple[CheckupItem, ...]) -> CheckupReport:
        """跑一轮体检——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def diagnose(self, report: CheckupReport) -> Tuple[HealOrder, ...]:
        """对报告做自诊断并出派单——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def schedule(self, items: Tuple[CheckupItem, ...]) -> Dict[str, Any]:
        """编排体检班节律——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)
