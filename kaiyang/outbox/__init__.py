"""开阳通知暂存（outbox）接口桩（通知不丢的可靠投递协议）。

通知暂存机制属体系内活资产：同事务暂存、独立投递、退避与死信，
按提炼纪律只出接口桩与协议文档，不搬实现——候令后专项提炼。

本包只含三样东西：
- 接口约定（协议数据结构与函数签名）；
- 桩实现（真实投递一律 NotImplementedError，fail-closed）；
- 形状校验器（纯协议层校验，不含任何通道凭据与会话标识）。

协议文档见同目录 PROTOCOL.md。
"""

from kaiyang.outbox.outbox_stub import (
    BackoffPolicy,
    OutboxRecord,
    OutboxStatus,
    OutboxStub,
    validate_backoff,
    validate_record,
)

__all__ = [
    "BackoffPolicy",
    "OutboxRecord",
    "OutboxStatus",
    "OutboxStub",
    "validate_backoff",
    "validate_record",
]
