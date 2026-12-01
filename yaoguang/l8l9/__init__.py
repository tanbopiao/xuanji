"""摇光 L8/L9 安全算子接口桩。

蓝图所载 L8 安全确权（op_020/021）与 L9 决策护盾（op_022/023）属体系内
安全资产，按提炼纪律只出接口桩与协议文档，不搬实现——候令后专项提炼。

本包只含三样东西：
- 接口约定（协议数据结构与函数签名）；
- 桩实现（真实决策一律 NotImplementedError，fail-closed）；
- 形状校验器（纯协议层校验，不含任何内部阈值与配置实值）。

协议文档见同目录 PROTOCOL.md。
"""

from yaoguang.l8l9.l8_quequan import (
    BreakerPolicy,
    PermissionDomain,
    AuthorityStub,
    validate_breaker_policy,
    validate_permission_domain,
)
from yaoguang.l8l9.l9_hudun import (
    RiskLevel,
    ScoreReport,
    ShieldStub,
    validate_score_report,
)

__all__ = [
    "BreakerPolicy",
    "PermissionDomain",
    "AuthorityStub",
    "validate_breaker_policy",
    "validate_permission_domain",
    "RiskLevel",
    "ScoreReport",
    "ShieldStub",
    "validate_score_report",
]
