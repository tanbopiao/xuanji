# L8/L9 安全算子接口桩协议 V0

> 摇光分仓 · 安全对抗线。本协议只定接口约定，不含任何实现细节、
> 内部阈值、配额口径或配置实值——按提炼纪律，真实实现候令后专项提炼。

## 一、范围与纪律

- **对象**：蓝图所载 L8 安全确权（op_020/021，熔断阈值、权限域配置）
  与 L9 决策护盾（op_022/023，方案评估打分、风险分级）。
- **纪律**：只出接口桩与协议文档，不搬实现；一道不带出（脱敏边界见总仓蓝图）。
- **fail-closed**：桩上一切真实裁决调用一律 `NotImplementedError`；
  调用方不得把「桩」当「判」，拿不到真实裁决即视为拒绝。
- **只增不覆盖**：协议版本只追加修订，不篡改已发布条目。

## 二、L8 安全确权（`l8_quequan`）

### 数据形状

| 结构 | 字段 | 约定 |
| --- | --- | --- |
| `BreakerPolicy` | `name` / `scope` | 非空字符串 |
| | `thresholds` | 映射；键为非空字符串；数值口径属安全档案，桩不校验 |
| | `cooldown` | 非空字符串；协议层为不透明描述，语义由实现方定义 |
| `PermissionDomain` | `domain` | 非空字符串 |
| | `allowed` / `denied` | 字符串元组；允许表可为空（默认全拒） |
| | `deny_first` | 恒为 `True`，deny 优先于 allow，与玄坛口径一致，不可关闭 |

### 校验器

- `validate_breaker_policy(policy) -> (bool, problems)`：只查协议形状；
- `validate_permission_domain(domain) -> (bool, problems)`：只查协议形状，
  动作口径（哪些动作合法）不在桩内判定。

### 桩接口（`AuthorityStub`）

| 方法 | 语义 | 桩行为 |
| --- | --- | --- |
| `get_breaker_policy(scope)` | 取作用域的熔断阈值策略 | `NotImplementedError` |
| `check_permission(domain, action)` | 判动作是否入域 | `NotImplementedError`（fail-closed） |
| `resolve(domain, action)` | 取裁决依据 | `NotImplementedError` |

## 三、L9 决策护盾（`l9_hudun`）

### 数据形状

| 结构 | 字段 | 约定 |
| --- | --- | --- |
| `RiskLevel` | INFO/LOW/MEDIUM/HIGH/CRITICAL | 只定刻度名与序（IntEnum），等级判定阈值属安全档案 |
| `ScoreReport` | `proposal_id` | 非空字符串 |
| | `dimensions` | 映射；键为非空字符串；维度集合与分值口径属安全档案 |
| | `verdict` | 只能为 `STUB` / `PASS` / `FAIL`；桩上恒为 `STUB` |
| | `notes` | 备注元组，只增不覆盖 |

### 校验器

- `validate_score_report(report) -> (bool, problems)`：只查协议形状，
  分值口径不在桩内判定。

### 桩接口（`ShieldStub`）

| 方法 | 语义 | 桩行为 |
| --- | --- | --- |
| `evaluate(proposal)` | 方案评估打分 | `NotImplementedError` |
| `grade(risk_factors)` | 风险分级 | `NotImplementedError` |
| `stamp(report, verdict)` | 落结论 | `NotImplementedError`；真实实现应返回报告副本，不改原报告 |

## 四、对接约定

1. 调用方先以 `validate_*` 校验配置与报告形状，再以桩占位对接；
2. 桩抛 `NotImplementedError` 属预期行为，不是故障；上层应显式捕获并按拒绝处理；
3. 真实实现落地后，本协议只追加「实现登记」小节，不改既有条目；
4. 本协议与总仓蓝图 V1（2026-12-01）的收录清单对齐：L8 留内部、
   L9 能见光但阈值与配额口径脱敏——故两者同以接口桩形态先行。

## 五、修订记录

- V0（2026-12-01）：首版接口桩与协议文档，随 `prop/zongyuan-yaoguang-l8l9-stubs` 提案入册。
