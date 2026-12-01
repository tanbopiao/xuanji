# 裁决册（玄衡册）

本目录存放玄圭裁决闸的裁决册 `xuangui_ledger.jsonl`，随仓发布、只增不覆盖。

- 每次分支提案裁决（通过或拒绝）都追加一条记录，含哈希链可独立校验；
- 校验命令：`python3 kernel/xuangui_gate.py verify`；
- 本目录为保护路径：任何提案不得删除或改写既有记录（fail-closed）。
