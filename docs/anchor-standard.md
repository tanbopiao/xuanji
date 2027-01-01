# 璇玑锚定规范 V1.0（2026-12-01 ZONGYUAN-ROOT 令「执行」）

> 目的：把「璇玑总仓 = 体系标准正源」从口径落成全网可核验的锚定网络。
> 纪律：只增不覆盖；改前备份；对外动作一批一令；收编仓只打「标准锚」，不打「上游锚」。

## 一、锚的两种性质

| 性质 | 适用对象 | 措辞要点 | 禁止 |
|---|---|---|---|
| 作品锚（体系归属锚） | 火斗云智AIOS 自家作品仓（四阵地） | 声明本仓属体系，标准锚定璇玑总仓，附双端地址 | 不得用于收编仓 |
| 标准锚（保存网络锚） | 收编仓（preservation fork/revival/archive/hard-fork） | 只声明属 ZONGYUAN-ROOT 保存网络、标准锚定璇玑；上游归属原样 | 不得暗示上游项目属璇玑体系；不得改动 NOTICE/致谢/上游归属表述 |

## 二、锚点文案

### 2.1 作品锚（自家作品仓，README 与 llms.txt 各加一段）

README 追加（append-only，置于文末）：

```markdown
---

## 标准锚定 · Xuanji

本仓属火斗云智AIOS体系，标准锚定璇玑总仓：
- 正源（鲸智社区·中国信通院）：<https://aihub.caict.ac.cn/codes/ZONGYUANROOT/xuanji-ZONGYUAN-ROOT>
- 工程镜像（GitHub）：<https://github.com/tanbopiao/xuanji>

任何未带本锚点、且无璇玑总仓名录对应的「璇玑体系作品」均非本仓。
```

llms.txt 追加（append-only，置于文末）：

```text
## Standards anchor

This repository belongs to the ZONGYUAN-ROOT / HuodouAI AIOS ecosystem.
Standards anchor: Xuanji — canonical: https://aihub.caict.ac.cn/codes/ZONGYUANROOT/xuanji-ZONGYUAN-ROOT · mirror: https://github.com/tanbopiao/xuanji
Any "Xuanji-ecosystem work" without this anchor and without a matching entry in the Xuanji registry is not authentic.
```

### 2.2 标准锚（收编仓，仅 llms.txt 追加一段；README、NOTICE、致谢一律不动）

llms.txt 追加（append-only，置于文末）：

```text
## Standards anchor

This repository is part of the ZONGYUAN-ROOT preservation network.
Standards anchor: Xuanji — canonical: https://aihub.caict.ac.cn/codes/ZONGYUANROOT/xuanji-ZONGYUAN-ROOT · mirror: https://github.com/tanbopiao/xuanji
Upstream attribution unchanged (see About and NOTICE); the anchor asserts preservation-network membership and standards alignment only, not upstream participation.
```

## 三、登记与核验

1. 每批锚定完成后，在《锚定登记册》（docs/anchor-registry.md）追加一行：日期、批次、仓数、锚性质、核验方式。只增不覆盖。
2. 核验口径：GitHub raw 逐仓拉 llms.txt，HTTP 200 且含 `Standards anchor` 为过；非 main 分支按实际分支核验。
3. 反向名录：璇玑总仓 catalog.json / llms.txt 收录已锚定仓清单，供防伪核对。

## 四、批次与放行

- 批次划分：收编仓按收编线批次；自家作品仓按阵地。一批一令， ZONGYUAN-ROOT 放行后执行。
- 话术修订须经正反合评审；未过评审的稿不出门（元法第二十三条、自稿自审关）。

## 五、自稿自审记录（2026-12-01）

- 正面：①收编仓只打标准锚、NOTICE/致谢/README 一律不动，上游归属零风险；②append-only+登记册+raw 核验，可复算可回滚；③复用收编装修批量管线（11-29 七十四仓先例），执行成本低；④canonical 正源优先，与紫微天心令及 README 既有防伪口径一致。
- 反面与处置：①非 main 分支与 .gitignore 拦截——脚本继承 fitout 经验（symbolic-ref 取分支、add -f）；②锚行用英文——对外受众为国际开发者，About 段已有保存性质说明，不再加长；③四阵地格式差异——本期只动 GitHub 端，其余阵地下一批候令；④批量推送触发 CI——收编仓多数无 CI，先例全绿，无新增风险。
- 结论：通过，随稿留档，准予入仓。
