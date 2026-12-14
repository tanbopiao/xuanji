# xuangui（玄圭）· 谱外验签回执三件套

玄圭裁决内核的谱册原型示范，落位于总仓 `xuangui/` 独立目录（谱外，不占三十七算子谱位）。

## 组成

- `trustgate_core.py`：回执验签三件套（HMAC + 外部锚点 + 红队探针），规范化先行、拒绝即证据、只增不覆盖。
- `verdict.py`：信任裁决三值判定（ALLOW / DENY / ESCALATE）+ 残影剥离 + 不变量提纯，提纯度为渐近观测量。
- `server.py`：零依赖 MCP stdio 服务器（JSON-RPC 2.0），6 tools，密钥走环境变量 `AXIOM_KEY`，缺省内置演示密钥并明确标注。
- `tests/`：全量用例（核心层 + 协议层 + 红队探针），36 例，零第三方依赖。

## 运行

```bash
# 单独跑本目录用例
python3 -m pytest xuangui/ -q

# 盘点（谱内 37 算子 + 谱外玄圭）
python3 kernel/evolution.py patrol
```

## 出处与许可

- 上游：`tanbopiao/xuangui` v0.2.0（MIT），本目录为其在总仓的落位副本，随总仓生长纪律维护。
- 许可：MIT（见仓库根 LICENSE）。
- 落位记录：2026-12-07 璇玑每周生长班，提案分支 `growth/xuangui-20261207` 经玄圭裁决闸并入 main。
