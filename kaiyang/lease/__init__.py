"""开阳领导租约（lease）接口桩（多实例防双跑的互斥协议）。

领导租约机制属体系内活资产：数据库时钟抢约、epoch 换手、心跳续租、
fail-closed 判定，按提炼纪律只出接口桩与协议文档，不搬实现——候令后专项提炼。

本包只含三样东西：
- 接口约定（协议数据结构与函数签名）；
- 桩实现（真实抢约一律 NotImplementedError，fail-closed）；
- 形状校验器（纯协议层校验，不含任何实例标识实值与部署拓扑）。

协议文档见同目录 PROTOCOL.md。
"""

from kaiyang.lease.lease_stub import (
    LeaseRecord,
    LeaseStub,
    LeaseView,
    validate_lease,
    validate_view,
)

__all__ = [
    "LeaseRecord",
    "LeaseStub",
    "LeaseView",
    "validate_lease",
    "validate_view",
]
