"""开阳领导租约（lease）接口桩——多实例防双跑的互斥协议。

道统出处：领导租约（多实例抢同一份差事，抢到才跑，持有心跳续租，
死亡自然过期，换手代数递增）。
提炼纪律：实例标识实值（主机名、进程号、节点拓扑）属体系内档案，
一道不带出；本模块只给接口约定与形状校验，真实实现候令后专项提炼。

fail-closed：桩上一切真实抢约调用一律 NotImplementedError；
桩不判持有——查不到、过期、持有者不是自己，一律视为没持有。

四条铁律（协议层，实现方必须遵守）：
1. 数据库时钟唯一权威：抢约、续租、判过期全在单条事务内对数据库时钟
   比较，主机时钟不参与；
2. epoch 单调递增：换手 +1，旧持有者复活后写不进去；
3. fail-closed：续租失败或过期一律视为没持有——双跑比不跑更贵；
4. 心跳续租：持有期间周期续租；进程死亡后租约自然过期，
   其他实例按条件接管。
"""

from dataclasses import dataclass
from typing import Any, Optional, Tuple

_STUB_MSG = (
    "开阳领导租约为接口桩：真实抢约依赖实例标识与部署拓扑，"
    "属体系内档案，按提炼纪律不随桩下发，候令后专项提炼。"
)


@dataclass(frozen=True)
class LeaseRecord:
    """租约行的协议形状（只描述结构，不含实例实值）。

    字段约定：
    - scope:       竞争对象引用名（任务名/通道名的登记名），非空字符串；
    - holder_ref:  持有者引用名（实例登记名），非空字符串，
                   不得含主机名、进程号、地址等实值特征——校验器按此把关；
    - epoch:       换手代数，正整数，每次换手 +1（协议铁律二）；
    - ttl_seconds: 租期时长（秒），正整数；截止时刻由数据库时钟
                   推算，桩不携带时刻实值。
    """

    scope: str
    holder_ref: str
    epoch: int = 1
    ttl_seconds: int = 30


@dataclass(frozen=True)
class LeaseView:
    """租约观测视图的协议形状（只描述结构，不含实例实值）。

    字段约定：
    - scope:      竞争对象引用名；
    - holder_ref: 当前持有者引用名；
    - epoch:      当前代数；
    - held:       观测方是否持有（fail-closed 判定结果）。
    """

    scope: str
    holder_ref: str = "UNSPECIFIED"
    epoch: int = 0
    held: bool = False


def _has_real_instance_feature(text: str) -> bool:
    """实值特征粗查：地址特征、路径分隔、空白、@。"""
    return any(m in text for m in ("://", ":", "/", " ", "@"))


def validate_lease(record: LeaseRecord) -> Tuple[bool, Tuple[str, ...]]:
    """校验租约行形状。返回 (是否合法, 问题列表)。

    只查协议形状：竞争对象与持有者引用名非空且无实值特征；
    代数为正整数；租期为正整数。
    """
    problems = []
    if not record.scope.strip():
        problems.append("scope 为空")
    elif _has_real_instance_feature(record.scope):
        problems.append("scope 含实值特征，须为引用名")
    if not record.holder_ref.strip():
        problems.append("holder_ref 为空")
    elif _has_real_instance_feature(record.holder_ref):
        problems.append("holder_ref 含实值特征，须为引用名")
    if not isinstance(record.epoch, int) or record.epoch <= 0:
        problems.append("epoch 须为正整数")
    if not isinstance(record.ttl_seconds, int) or record.ttl_seconds <= 0:
        problems.append("ttl_seconds 须为正整数")
    return (len(problems) == 0, tuple(problems))


def validate_view(view: LeaseView) -> Tuple[bool, Tuple[str, ...]]:
    """校验观测视图形状：竞争对象非空，代数非负。"""
    problems = []
    if not view.scope.strip():
        problems.append("scope 为空")
    if not isinstance(view.epoch, int) or view.epoch < 0:
        problems.append("epoch 须为非负整数")
    return (len(problems) == 0, tuple(problems))


class LeaseStub:
    """领导租约桩：只定接口，真实抢约一律 NotImplementedError。

    - acquire(lease)：抢租约（可抢条件：无租约、已过期、自己已持有），
      换手时代数 +1（协议铁律一、二）；
    - renew(scope, holder_ref, ttl_seconds)：心跳续租，仅当前有效
      持有者能续（铁律四）；
    - held(scope, holder_ref)：fail-closed 判定——查不到、过期、
      持有者不是自己，一律视为没持有（铁律三）；
    - current(scope)：观测视图；
    - release(scope, holder_ref)：主动让位，仅当前持有者能释放。
    """

    def acquire(self, lease: LeaseRecord) -> bool:
        raise NotImplementedError(_STUB_MSG)

    def renew(self, scope: str, holder_ref: str, ttl_seconds: int = 30) -> bool:
        raise NotImplementedError(_STUB_MSG)

    def held(self, scope: str, holder_ref: str) -> bool:
        raise NotImplementedError(_STUB_MSG)

    def current(self, scope: str) -> Optional[LeaseView]:
        raise NotImplementedError(_STUB_MSG)

    def release(self, scope: str, holder_ref: str) -> bool:
        raise NotImplementedError(_STUB_MSG)
