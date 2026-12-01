"""开阳通知暂存（outbox）接口桩——通知不丢的可靠投递协议。

道统出处：通知暂存（业务落库与通知入队同生共死，独立投递，失败退避，
超限转死信，不静默丢）。
提炼纪律：投递通道实值（通道凭据、会话标识、内网端点）属体系内档案，
一道不带出；本模块只给接口约定与形状校验，真实实现候令后专项提炼。

fail-closed：桩上一切真实投递调用一律 NotImplementedError；
桩不投递、不重试、不判死——只定协议形状与校验器。

三条铁律（协议层，实现方必须遵守）：
1. 同事务暂存：业务落库与暂存行写入须同一事务，调用方提交/回滚决定生死；
2. 独立投递：投递由独立 worker 认领执行，投递失败不改业务结果；
3. 复合唯一防重放：(event, provider, target, biz_id) 唯一，
   同一事件对同一目标至多一行。
"""

import enum
from dataclasses import dataclass
from typing import Any, Dict, Tuple

_STUB_MSG = (
    "开阳通知暂存为接口桩：真实投递依赖通道凭据与会话标识，"
    "属体系内档案，按提炼纪律不随桩下发，候令后专项提炼。"
)


class OutboxStatus(enum.Enum):
    """暂存行的协议状态刻度（只定刻度名，不定流转阈值）。

    pending  待投递；sending  已认领投递中；
    sent     已投递；dead     死信（超限退出，候人工处置）。
    """

    PENDING = "pending"
    SENDING = "sending"
    SENT = "sent"
    DEAD = "dead"


@dataclass(frozen=True)
class OutboxRecord:
    """暂存行的协议形状（只描述结构，不含通道实值）。

    字段约定：
    - event:    事件类型名，非空字符串；
    - provider: 投递通道引用名（如通道配置键），非空字符串，
                不得含凭据、地址等实值特征——校验器按此把关；
    - target:   接收目标引用名（会话/群/人的登记名），非空字符串；
    - biz_id:   业务记录标识（防重放四元组之一），非空字符串；
    - payload_ref: 通知内容引用名（非内容实值，真实内容属体系内档案）；
    - status:   状态刻度（OutboxStatus）；
    - attempt_count: 已尝试次数，非负整数。
    """

    event: str
    provider: str
    target: str
    biz_id: str
    payload_ref: str = "UNSPECIFIED"
    status: OutboxStatus = OutboxStatus.PENDING
    attempt_count: int = 0


@dataclass(frozen=True)
class BackoffPolicy:
    """退避策略的协议形状（只定档位结构，不定档位实值）。

    字段约定：
    - steps: 退避档位元组（分钟数），须为严格递增的正整数；
      具体档位实值属实现方配置，桩不校验数值大小；
    - dead_after: 档位用尽后转死信（协议层恒真，不可关闭——不静默丢）。
    """

    steps: Tuple[int, ...] = ()
    dead_after: bool = True


def _has_real_channel_feature(text: str) -> bool:
    """实值特征粗查：协议头、端口冒号、路径分隔、空白。"""
    return any(m in text for m in ("://", ":", "/", " ", "@"))


def validate_record(record: OutboxRecord) -> Tuple[bool, Tuple[str, ...]]:
    """校验暂存行形状。返回 (是否合法, 问题列表)。

    只查协议形状：四元组非空；通道与目标必须是引用名，
    出现实值特征（协议头、端口冒号、路径、@）即拒；
    状态须为合法刻度；尝试次数非负。
    """
    problems = []
    if not record.event.strip():
        problems.append("event 为空")
    if not record.provider.strip():
        problems.append("provider 为空")
    elif _has_real_channel_feature(record.provider):
        problems.append("provider 含实值特征，须为引用名")
    if not record.target.strip():
        problems.append("target 为空")
    elif _has_real_channel_feature(record.target):
        problems.append("target 含实值特征，须为引用名")
    if not record.biz_id.strip():
        problems.append("biz_id 为空")
    if not isinstance(record.status, OutboxStatus):
        problems.append("status 非法刻度")
    if not isinstance(record.attempt_count, int) or record.attempt_count < 0:
        problems.append("attempt_count 须为非负整数")
    return (len(problems) == 0, tuple(problems))


def validate_backoff(policy: BackoffPolicy) -> Tuple[bool, Tuple[str, ...]]:
    """校验退避策略形状：档位须为严格递增的正整数，死信出口不可关闭。"""
    problems = []
    if not policy.dead_after:
        problems.append("死信出口不可关闭（不静默丢）")
    steps = policy.steps
    if any((not isinstance(s, int)) or s <= 0 for s in steps):
        problems.append("档位须为正整数")
    elif list(steps) != sorted(set(steps)):
        problems.append("档位须严格递增")
    return (len(problems) == 0, tuple(problems))


class OutboxStub:
    """通知暂存桩：只定接口，真实投递一律 NotImplementedError。

    - enqueue(record)：同事务暂存一行（协议铁律一）；
    - claim_batch(limit)：独立 worker 认领一批到期行（铁律二）；
    - mark_sent(record_id) / mark_failed(record_id, err_ref)：
      回写投递结果，失败按退避档位重排或转死信；
    - dead_summary()：死信出口汇总（不静默丢）；
    - run_worker(deliver)：投递循环编排。
    """

    def enqueue(self, record: OutboxRecord) -> bool:
        raise NotImplementedError(_STUB_MSG)

    def claim_batch(self, limit: int = 10) -> Tuple[Dict[str, Any], ...]:
        raise NotImplementedError(_STUB_MSG)

    def mark_sent(self, record_id: int) -> None:
        raise NotImplementedError(_STUB_MSG)

    def mark_failed(self, record_id: int, err_ref: str) -> None:
        raise NotImplementedError(_STUB_MSG)

    def dead_summary(self) -> Tuple[Dict[str, Any], ...]:
        raise NotImplementedError(_STUB_MSG)

    def run_worker(self, deliver, poll_seconds: float = 5.0,
                   batch_size: int = 10, once: bool = False) -> None:
        raise NotImplementedError(_STUB_MSG)
