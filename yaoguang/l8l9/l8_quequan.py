"""L8 安全确权接口桩（op_020/021）—— 熔断阈值、权限域配置。

道统出处：确权（权柄归属与边界裁定）。
提炼纪律：真实熔断阈值与权限域配置属安全档案，一道不带出；
本模块只给接口约定与形状校验，真实实现候令后专项提炼。

fail-closed：任何拿不到真实裁决的调用一律拒绝，不给默认放行。
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Tuple

_STUB_MSG = (
    "L8 安全确权为接口桩：真实熔断阈值与权限域配置属体系内安全档案，"
    "按提炼纪律不随桩下发，候令后专项提炼。"
)


@dataclass(frozen=True)
class BreakerPolicy:
    """熔断阈值策略的协议形状（只描述结构，不含实值）。

    字段约定：
    - name:        策略名，非空字符串；
    - scope:       作用域标识（如算子名、通道名），非空字符串；
    - thresholds:  阈值名到阈值的映射——桩只校验键为非空字符串，
                   不校验数值口径（数值口径属安全档案）；
    - cooldown:    冷却期描述（协议层为不透明字符串，语义由实现方定义）。
    """

    name: str
    scope: str
    thresholds: Dict[str, Any] = field(default_factory=dict)
    cooldown: str = "UNSPECIFIED"


@dataclass(frozen=True)
class PermissionDomain:
    """权限域配置的协议形状（只描述结构，不含实值）。

    字段约定：
    - domain:        权限域名，非空字符串；
    - allowed:       允许动作元组（可为空 = 默认全拒）；
    - denied:        拒绝动作元组；
    - deny_first:    恒为 True——deny 优先于 allow，与玄坛口径一致，
                     不可关闭，故不进构造参数。
    """

    domain: str
    allowed: Tuple[str, ...] = ()
    denied: Tuple[str, ...] = ()

    @property
    def deny_first(self) -> bool:
        return True


def validate_breaker_policy(policy: BreakerPolicy) -> Tuple[bool, Tuple[str, ...]]:
    """校验熔断策略形状。返回 (是否合法, 问题列表)。

    只查协议形状：名称非空、阈值键非空字符串；不查数值口径。
    """
    problems = []
    if not isinstance(policy, BreakerPolicy):
        return False, ("非 BreakerPolicy 类型",)
    if not isinstance(policy.name, str) or not policy.name.strip():
        problems.append("name 须为非空字符串")
    if not isinstance(policy.scope, str) or not policy.scope.strip():
        problems.append("scope 须为非空字符串")
    if not isinstance(policy.thresholds, dict):
        problems.append("thresholds 须为映射")
    else:
        for key in policy.thresholds:
            if not isinstance(key, str) or not key.strip():
                problems.append("thresholds 键须为非空字符串")
                break
    if not isinstance(policy.cooldown, str) or not policy.cooldown:
        problems.append("cooldown 须为非空字符串")
    return (len(problems) == 0, tuple(problems))


def validate_permission_domain(domain: PermissionDomain) -> Tuple[bool, Tuple[str, ...]]:
    """校验权限域配置形状。返回 (是否合法, 问题列表)。

    只查协议形状：域名非空、动作表均为字符串元组；
    动作口径（哪些动作合法）属安全档案，不在桩内判定。
    """
    problems = []
    if not isinstance(domain, PermissionDomain):
        return False, ("非 PermissionDomain 类型",)
    if not isinstance(domain.domain, str) or not domain.domain.strip():
        problems.append("domain 须为非空字符串")
    for field_name in ("allowed", "denied"):
        value = getattr(domain, field_name)
        if not isinstance(value, tuple) or not all(isinstance(v, str) for v in value):
            problems.append(f"{field_name} 须为字符串元组")
    return (len(problems) == 0, tuple(problems))


class AuthorityStub:
    """安全确权桩：只定接口，真实裁决一律 NotImplementedError。

    用法约定：调用方先以 validate_* 校验配置形状，再以本桩占位对接；
    桩永不放行——拿不到真实裁决即视为拒绝（fail-closed）。
    """

    def get_breaker_policy(self, scope: str) -> BreakerPolicy:
        """取作用域的熔断阈值策略——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def check_permission(self, domain: str, action: str) -> bool:
        """判动作是否入域——桩上不可得，恒拒（fail-closed）。"""
        raise NotImplementedError(_STUB_MSG)

    def resolve(self, domain: str, action: str) -> Dict[str, Any]:
        """取裁决依据——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)
