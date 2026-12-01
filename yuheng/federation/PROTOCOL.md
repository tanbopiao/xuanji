# L5 联邦记忆同步接口桩协议 V0

> 玉衡分仓 · 治理闭环线。本协议只定接口约定，不含任何内网端口、
> 节点拓扑实值或同步数据——按提炼纪律，真实实现候令后专项提炼。

## 一、范围与纪律

- **对象**：蓝图所载 L5 联邦同步（op_012 联邦拉取 / op_013 联邦合并 /
  op_014 联邦推送）——多节点协同的拉基线、合并、回推三段。
- **纪律**：只出接口桩与协议文档，不搬实现；记忆网关内网端口与节点拓扑
  属体系内档案，一道不带出（脱敏边界见总仓蓝图）。
- **fail-closed**：桩上一切真实同步调用一律 `NotImplementedError`；
  节点端点只允许登记引用名，出现实值地址特征即被校验器拒收。
- **只增不覆盖**：合并纪律为两方条目互不覆盖；协议版本只追加修订，
  不篡改已发布条目。

## 二、数据形状

| 结构 | 字段 | 约定 |
| --- | --- | --- |
| `FederatedNode` | `node_id` | 非空字符串 |
| | `endpoint_ref` | 端点引用名（配置键/环境变量名）；不得含协议头、端口冒号、路径等实值地址特征 |
| | `role` | 非空字符串，如 provider / subscriber / peer |
| `SyncManifest` | `node` | 目标节点（FederatedNode） |
| | `baseline_seq` | 非负整数；真实基线口径属体系内档案，桩不校验 |
| | `items` | 待同步条目引用名元组，非数据实值 |
| | `mode` | 只能为 `pull` / `merge` / `push` |

## 三、校验器

- `validate_node_ref(node) -> (bool, problems)`：只查登记形状，
  端点引用名出现实值地址特征即拒；
- `validate_manifest(manifest) -> (bool, problems)`：只查清单形状，
  节点登记须先过 `validate_node_ref`。

## 四、桩接口（`FederationStub`）

| 方法 | 对应算子 | 语义 | 桩行为 |
| --- | --- | --- | --- |
| `pull(manifest)` | op_012 | 从节点拉基线 | `NotImplementedError` |
| `merge(local, remote)` | op_013 | 两方条目合并，互不覆盖 | `NotImplementedError` |
| `push(manifest)` | op_014 | 回推本方增量 | `NotImplementedError` |

## 五、对接约定

1. 调用方先以 `validate_*` 校验登记与清单形状，再以桩占位对接；
2. 桩抛 `NotImplementedError` 属预期行为，不是故障；上层应显式捕获并按
   「同步不可得」处理，不得降级为本地直写；
3. 真实实现落地后，本协议只追加「实现登记」小节，不改既有条目；
4. 合并实现须遵循只增不覆盖：既有条目不得被远端改写，冲突处置口径
   属体系内档案，届时逐项候令；
5. 本协议与总仓蓝图 V1（2026-12-01）对齐：L5 留内部——涉内网端口与
   节点拓扑，故以接口桩形态先行。

## 六、修订记录

- V0（2026-12-01）：首版接口桩与协议文档，随 `prop/zongyuan-yuheng-kaiyang-stubs` 提案入册。
