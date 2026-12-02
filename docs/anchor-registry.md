# 璇玑锚定登记册（append-only，只增不覆盖）

> 口径见 docs/anchor-standard.md。每批锚定完成后追加一行，不改历史行。

| 日期 | 批次 | 仓数 | 锚性质 | 执行依据 | 核验 |
|---|---|---|---|---|---|
| 2026-12-01 | 批0·规范立册 | 0 | — | ZONGYUAN-ROOT 令「执行」（2026-12-01）：全域公开仓+收编仓锚定璇玑总仓规划落地 | 本册与 anchor-standard.md 入仓即首条登记 |
| 2026-12-01 | 批1·收编仓标准锚 | 74 | 标准锚（preservation network） | ZONGYUAN-ROOT 令「执行」（2026-12-01），anchor-standard.md V1.0 话术 | 批量推送 74/74（本轮推 61、先期已推 13），错误 0；raw 抽验 banmo/zhifei/chongming 均 HTTP 200 且锚点命中；反向名录 docs/anchor-network.json 同步入仓 |
| 2026-12-01 | 批2·自家作品仓作品锚 | 26 | 作品锚（ecosystem original works） | ZONGYUAN-ROOT 令「继续」（2026-12-01），anchor-standard.md V1.0 话术 2.1 | GitHub 端 26/26 推送零错误；README 追加锚段+新建/追加 llms.txt；raw 抽验 taimiao/xinghuanshi/yaochi 全过；名录补 works_repos 26 条 |
| 2026-12-01 | 批3·作品仓三阵地作品锚 | 26仓×3阵地 | 作品锚（ecosystem original works） | ZONGYUAN-ROOT 令「开」（2026-12-01），anchor-standard.md V1.0 话术 2.1 | AtomGit(zongyuangen)/Gitee(huodou-cloud-intelligence-aios)/魔搭(zongyuanroot) 三阵地 78/78：推送 75+幂等跳过 3（太庙试跑已推），错误 0；Gitee 用备份令牌（主令牌失效候轮换）；浅拉取抽验 xinghuanshi 三阵地 README+llms.txt 锚点全命中 |
