"""开阳体检班机制接口桩（每日体检班、自诊断自修复调度编排）。

体检班机制属体系内活资产：每日体检班的调度编排、自诊断自修复的
闭环编排，按提炼纪律只出接口桩与协议文档，不搬实现——候令后专项提炼。

本包只含三样东西：
- 接口约定（协议数据结构与函数签名）；
- 桩实现（真实体检/诊断/派单一律 NotImplementedError，fail-closed）；
- 形状校验器（纯协议层校验，不含任何内部阈值与排班实值）。

协议文档见同目录 PROTOCOL.md。
"""

from kaiyang.checkup.checkup_stub import (
    Severity,
    CheckupItem,
    CheckupReport,
    HealOrder,
    CheckupStub,
    validate_checkup_item,
    validate_report,
    validate_heal_order,
)

__all__ = [
    "Severity",
    "CheckupItem",
    "CheckupReport",
    "HealOrder",
    "CheckupStub",
    "validate_checkup_item",
    "validate_report",
    "validate_heal_order",
]
