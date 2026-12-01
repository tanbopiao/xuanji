# 开阳通知暂存（outbox）接口桩协议 V0

> 开阳分仓 · 守护自愈线。本协议只定接口约定，不含任何通道凭据、
> 会话标识或内网端点——按提炼纪律，真实实现候令后专项提炼。

## 一、范围与纪律

- **对象**：通知暂存机制——业务落库与通知入队同生共死、独立投递
  worker 认领发送、失败退避重排、超限转死信候人工处置的可靠投递协议。
- **纪律**：只出接口桩与协议文档，不搬实现；投递通道凭据、会话标识
  与内网端点属体系内档案，一道不带出（脱敏边界见总仓蓝图）。
- **fail-closed**：桩上一切真实投递调用一律 `NotImplementedError`；
  通道与目标只允许登记引用名，出现实值特征即被校验器拒收。
- **只增不覆盖**：暂存行一经写入只按状态机流转，不篡改历史行；
  协议版本只追加修订。

## 二、协议铁律（实现方必须遵守）

1. **同事务暂存**：业务落库与暂存行写入须同一事务——调用方
   提交/回滚决定生死，业务失败则通知一并消失，不产生幽灵通知；
2. **独立投递**：投递由独立 worker 认领执行，投递失败不改业务结果；
3. **复合唯一防重放**：`(event, provider, target, biz_id)` 唯一，
   同一事件对同一目标至多一行；
4. **退避与死信**：投递失败按档位退避重排，档位用尽转死信；
   死信每日汇总上报候人工处置——不静默丢。

## 三、数据形状

| 结构 | 字段 | 约定 |
| --- | --- | --- |
| `OutboxStatus` | PENDING/SENDING/SENT/DEAD | 状态刻度（Enum），流转阈值属实现方 |
| `OutboxRecord` | `event` / `provider` / `target` / `biz_id` | 防重放四元组，非空字符串 |
| | `provider` / `target` | 须为引用名，出现协议头、端口冒号、路径、@ 等实值特征即拒 |
| | `payload_ref` | 通知内容引用名，非内容实值 |
| | `status` | OutboxStatus 刻度 |
| | `attempt_count` | 非负整数 |
| `BackoffPolicy` | `steps` | 退避档位元组，严格递增正整数；档位实值属实现方配置 |
| | `dead_after` | 协议层恒为真——死信出口不可关闭 |

## 四、校验器

- `validate_record(record) -> (bool, problems)`：只查暂存行形状，
  四元组非空、引用名无实值特征、刻度合法、次数非负；
- `validate_backoff(policy) -> (bool, problems)`：只查退避策略形状，
  档位严格递增正整数、死信出口不可关闭。

## 五、桩接口（`OutboxStub`）

| 方法 | 语义 | 桩行为 |
| --- | --- | --- |
| `enqueue(record)` | 同事务暂存一行 | `NotImplementedError` |
| `claim_batch(limit)` | worker 认领一批到期行 | `NotImplementedError` |
| `mark_sent(record_id)` | 回写投递成功 | `NotImplementedError` |
| `mark_failed(record_id, err_ref)` | 失败退避或转死信 | `NotImplementedError` |
| `dead_summary()` | 死信汇总（不静默丢） | `NotImplementedError` |
| `run_worker(deliver)` | 投递循环编排 | `NotImplementedError` |

## 六、对接约定

1. 调用方先以 `validate_record` 校验形状，再以桩占位对接；
2. 桩抛 `NotImplementedError` 属预期行为，不是故障；上层应显式捕获并按
   「投递不可得」处理，不得降级为绕过暂存直发；
3. 真实实现落地后，本协议只追加「实现登记」小节，不改既有条目；
4. 实现方须保证协议铁律四条全部成立，缺一即视为未实现本协议；
5. 本协议与总仓蓝图 V1（2026-12-01）对齐：通知不丢属守护自愈线的
   出口保障，故以接口桩形态先行。

## 七、修订记录

- V0（2026-12-01）：首版接口桩与协议文档，随
  `prop/zongyuan-outbox-lease-stubs` 提案入册。
