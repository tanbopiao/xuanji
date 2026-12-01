# 开阳体检班机制接口桩协议 V0

> 开阳分仓 · 守护自愈线。本协议只定接口约定，不含任何排班实值、
> 内部阈值或处置口径——按提炼纪律，真实实现候令后专项提炼。

## 一、范围与纪律

- **对象**：每日体检班的调度编排、自诊断自修复的闭环编排
  （体检项巡检 → 异常发现 → 自诊断派单 → 轻症自治 / 重症上报）。
- **纪律**：只出接口桩与协议文档，不搬实现；排班实值、内部阈值与
  处置口径属体系内档案，一道不带出（脱敏边界见总仓蓝图）。
- **fail-closed**：桩上一切真实编排调用一律 `NotImplementedError`；
  桩不判轻重，派单的升级标记恒为「上报人工」——未取得真实判读前
  不得按自治口径放行。
- **只增不覆盖**：体检报告与发现只追加，不篡改；协议版本只追加修订。

## 二、数据形状

| 结构 | 字段 | 约定 |
| --- | --- | --- |
| `Severity` | INFO/MINOR/MAJOR/CRITICAL | 只定刻度名与序（IntEnum），轻重判定阈值属体系内档案 |
| `CheckupItem` | `name` / `scope` | 非空字符串 |
| | `probe` | 探针引用名，非探针实值 |
| | `cadence` | 节律描述，协议层为不透明字符串 |
| `CheckupReport` | `day` | 体检日标识，非空字符串 |
| | `items` | 已过体检项名元组 |
| | `findings` | 每项为 (项名, 严重度, 说明引用名) |
| | `verdict` | 只能为 `STUB` / `PASS` / `FAIL`；桩上恒为 `STUB` |
| `HealOrder` | `target` / `strategy` | 非空引用名 |
| | `severity` | Severity 刻度 |
| | `escalate` | 桩上恒为 `True`（fail-closed） |

## 三、校验器

- `validate_checkup_item(item) -> (bool, problems)`：只查体检项形状；
- `validate_report(report) -> (bool, problems)`：只查报告形状，
  判读口径不在桩内判定；
- `validate_heal_order(order) -> (bool, problems)`：只查派单形状，
  升级标记非「上报」即拒。

## 四、桩接口（`CheckupStub`）

| 方法 | 语义 | 桩行为 |
| --- | --- | --- |
| `run_checkup(items)` | 跑一轮体检 | `NotImplementedError` |
| `diagnose(report)` | 自诊断并出派单 | `NotImplementedError` |
| `schedule(items)` | 编排体检班节律 | `NotImplementedError` |

## 五、对接约定

1. 调用方先以 `validate_*` 校验形状，再以桩占位对接；
2. 桩抛 `NotImplementedError` 属预期行为，不是故障；上层应显式捕获并按
   「体检不可得」处理，不得视为体检通过；
3. 真实实现落地后，本协议只追加「实现登记」小节，不改既有条目；
4. 升级纪律：轻症自治、重症逾阈上报——轻重判定阈值属体系内档案，
   实现落地时逐项候令；
5. 本协议与总仓蓝图 V1（2026-12-01）对齐：体检班机制属体系内活资产，
   故以接口桩形态先行。

## 六、修订记录

- V0（2026-12-01）：首版接口桩与协议文档，随 `prop/zongyuan-yuheng-kaiyang-stubs` 提案入册。
