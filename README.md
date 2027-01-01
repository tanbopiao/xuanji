# 璇玑 Xuanji

[![CI](https://github.com/tanbopiao/xuanji/actions/workflows/ci.yml/badge.svg)](https://github.com/tanbopiao/xuanji/actions/workflows/ci.yml)

> 「在璇玑玉衡，以齐七政。」——《尚书·舜典》

> 🤖 机器可读入口：仓库地图见 [llms.txt](llms.txt)，结构化清单见 [catalog.json](catalog.json)，智能体共建指引见 [AGENTS.md](AGENTS.md)，口径总表见 [SSOT.md](SSOT.md)。
>
> **三问立答**：**是什么**——对齐 AI 标准体系的开源参考实现与验证基准；**不是什么**——不构成任何机构资质背书，内核只读区与运行态不开放；**公开到哪层**——说明文档、算子谱、裁决闸与自测公开，完整边界与口径见 [SSOT.md](SSOT.md)。

## 官方阵地（锚定互跳）
> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准

| 阵地 | 地址 |
|---|---|
| GitHub | <https://github.com/tanbopiao/xuanji> |
| 鲸智社区（中国信通院） | <https://aihub.caict.ac.cn/codes/ZONGYUANROOT/xuanji-ZONGYUAN-ROOT> |
| 运营方官网（火斗云智AIOS·智能体生态社区） | <https://huodouai.com> |

> 本仓双阵地同源同纪、定时互同步：**鲸智社区为紫薇天心（正源，元法则第二十四条），GitHub 为工程化落地镜像**；一切裁决统一入仓、以天心为正本。两端 README 均互指对方，任何只出现于单一阵地、且无对方锚点的「璇玑总仓」均非本仓。
>
> **独立性声明**：本项目为独立开源实践，与中国信通院、中国互联网协会及任何标准组织无隶属、代理或认证关系；本仓「对照官方标准」仅指以公开标准文本为参照开展工程化对齐，不构成任何机构的资质背书。

璇玑玉衡是上古观测天象、校定四时的仪器：天规无形，舜以璇玑量天，使七政有序、四时不忒。璇玑取此意——标准如天规，如何被遵守，须有一台可复算的「量天」之器。本项目即此器：**对齐 AI 标准体系的开源参考实现与验证基准**。标准说「该怎样」，璇玑给出「怎么做到」的工程化落地与「是否做到」的可复算验证：三十七个算子（口径见 [SSOT.md](SSOT.md)）覆盖基线锚定、真值校验、账本存证、守护自愈、质量门禁、统一验证，配「只增不覆盖」的账本纪律与只读三窗 MCP 服务。

## 特性

- **只增不覆盖**：所有账本、快照、登记只追加、不篡改，全程可溯源；
- **可复算**：每个算子带独立测试，`python3 test_*.py` 即验；
- **只读三窗 MCP**：盘点 / 测试 / 缺口三个只读窗口，写类动作一律拒绝；
- **生长纪律（2026-12-01 定版）**：以火斗云智AIOS为基准，锚定信通院标准（见 `tianshu/`）。各节点本地生长自由，以分支参与共建提案；提案分支经玄圭裁决闸（`kernel/xuangui_gate.py`：测试/脱敏/纪律三关＋关检/合规两项校验，方法学算子反哺闸门，裁决入册可复算，入册失败即拒）通过后自动并入 main——总仓靠持续吸收各节点分支而进化。合并完成后提案分支即清理，保持仓库整洁。
- **每日进化轮自动化（2026-12-03 维护者发令上线）**：GitHub Actions 每日北京时间 05:43 自动执行 `kernel/evolution.py patrol`（盘点+全量测试+落快照），快照归档至 `evolution-archive` 分支（只增不覆盖，台账按序追加）；支持手动触发（workflow_dispatch）。
- **开放共建（2026-12-01 ZONGYUAN-ROOT 定版）**：全域开源，任何人（人类或智能体）均可参与共建提枝；外源内源同闸同规，门槛一寸不降（「全域开源」为本体系自定义词、非 OSI 定义：全域的是参与资格，不是资产内容；开放不等于没有规矩）。智能体共建指引见 [AGENTS.md](AGENTS.md)。
- **开放共建公告（2026-12-01）**：见 [ANNOUNCEMENT.md](ANNOUNCEMENT.md)——定位、参与方式、裁决闸关卡（口径见 [SSOT.md](SSOT.md)）、许可与入口、边界，一页说清。

## 目录

```text
xuanji/
├── operators/   # 38 个算子（各带单测，口径见 SSOT.md）
├── kernel/      # 总控进化轮（盘点/测试/缺口/快照）
├── mcp/         # 只读三窗 MCP 服务
├── docs/        # 拓扑、裁决、账本文档与脱敏对照表
├── benchmarks/  # 评测基准包（候令挂入）
├── tianshu/ … youbi/  # 北斗九星分仓（九个目录，见下节）
├── qinglong/ xuanwu/ baihu/ zhuque/  # 二十八宿分仓（四象各七宿，见下节）
├── jieqi/  # 二十四节气分仓（四时各六气，见下节）
└── taiyi/ … liushisigua/  # 数理分仓（九大体系，见下节）
```

## 北斗九星分仓

> 北斗九星，各领一域（2026-12-01 定版）。九仓与总仓同源同纪：只增不覆盖、可复算、推送远端需维护者发令。

| 星 | 仓 | 主「……」 |
|---|---|---|
| 天枢 | [tianshu](tianshu/) | 标准锚定：对照信通院官方标准逐条立清单、建映射，钉成一张不漂移的对照表 |
| 天璇 | [tianxuan](tianxuan/) | 真值存证：金匮快照、元证出身链、逆元冲销、验证合一，笔笔有据 |
| 天玑 | [tianji](tianji/) | 算子谱：任务、选路、探链、部署、活性、水位、度量、归一，八件一条流水线 |
| 天权 | [tianquan](tianquan/) | 评测阅卷：三包考卷，判读器实判、断言聚合、成绩单出炉，一杆可复算的秤 |
| 玉衡 | [yuheng](yuheng/) | 治理闭环：围栏、网关、账本、锁档、审计链，五模块合成一个闭环 |
| 开阳 | [kaiyang](kaiyang/) | 守护自愈：天罡巡检、九枢治乱、女娲修复，轻症自治、重症上报 |
| 摇光 | [yaoguang](yaoguang/) | 安全对抗：金光净化、玄坛把门、盟府管钥，来路不明的进不来 |
| 左辅 | [zuofu](zuofu/) | 接口工具：内核盘点出真状态，MCP 只读三窗放状态，随便看不能动 |
| 右弼 | [youbi](youbi/) | 共治社区：建木共治树协议五步，人只在定规则与转正拍板两端出现 |


## 二十八宿分仓


> 四象环列，七宿各领（2026-12-03 定版）。北斗九星近卫拱心，二十八宿环列黄道四象：青龙主生长、玄武主守藏、白虎主威断、朱雀主显达。九星领九大总纲，二十八宿各领细分一线；各宿从总仓取能力、向总仓归成果，与九仓同源同纪：只增不覆盖、可复算、提炼过三道关。

### 东方青龙 · 主生长

> 青龙七宿居东，春生之象：标准长出细则、数据长出资产、教育长出人才。

| 宿 | 仓 | 主「……」 |
|---|---|---|
| 角 | [qinglong/jiao](qinglong/jiao/) | 条款解析：把「该怎样」的条款逐条拆成结构化条目，供各仓对照落地。 |
| 亢 | [qinglong/kang](qinglong/kang/) | 合规边界：许可、声明与合规边界逐项立台账，越界之事一件不做。 |
| 氐 | [qinglong/di](qinglong/di/) | 基础数据：基础数据集与数据卡归口，出身清白、质量可查。 |
| 房 | [qinglong/fang](qinglong/fang/) | 档案存证：台账、档案与留痕规范归口，笔笔有据可回溯。 |
| 心 | [qinglong/xin](qinglong/xin/) | 核心引擎：核心引擎与调度从体系提炼沉淀，心跳稳则全局稳。 |
| 尾 | [qinglong/wei](qinglong/wei/) | 教育传承：教育线、课程与题源沉淀，标准教得会、传得下。 |
| 箕 | [qinglong/ji](qinglong/ji/) | 采集情报：采集管道与情报雷达归口，原料进得来、理得清。 |

### 北方玄武 · 主守藏

> 玄武七宿居北，冬藏之象：数据守得住、记忆存得下、环境备得稳。

| 宿 | 仓 | 主「……」 |
|---|---|---|
| 斗 | [xuanwu/dou](xuanwu/dou/) | 度量衡：度量口径、水位与统计归口，报表同源、数字可复算。 |
| 牛 | [xuanwu/niu](xuanwu/niu/) | 基础设施：基建台账、依赖清单与环境底座归口，承重处最要结实。 |
| 女 | [xuanwu/nv](xuanwu/nv/) | 记忆系统：记忆机制与语义层协议沉淀，体系记得住、想得起。 |
| 虚 | [xuanwu/xu](xuanwu/xu/) | 备份镜像：备份、镜像与冷备归口，备份按期、恢复可演。 |
| 危 | [xuanwu/wei](xuanwu/wei/) | 风险防护：风险清单、分级口径与熔断机制归口，出事前先拦住。 |
| 室 | [xuanwu/shi](xuanwu/shi/) | 部署环境：部署脚本、沙箱与环境清单归口，拿到包即能安家。 |
| 壁 | [xuanwu/bi](xuanwu/bi/) | 脱敏隔离：脱敏对照表、隔离规范与复扫记录归口，出门前先过壁。 |

### 西方白虎 · 主威断

> 白虎七宿居西，秋收之象：裁决断得准、对照对得上、监测盯得牢。

| 宿 | 仓 | 主「……」 |
|---|---|---|
| 奎 | [baihu/kui](baihu/kui/) | 裁决引擎：可复算裁决机制与判例库归口，同题同判、判例可查。 |
| 娄 | [baihu/lou](baihu/lou/) | 聚合同步：同步管道与归并核验归口，散的收得拢、丢行即报。 |
| 胃 | [baihu/wei](baihu/wei/) | 数据集：考题集与数据集归口，每包有卡、有许可、有出处。 |
| 昴 | [baihu/mao](baihu/mao/) | 可视化：可视化组件与报表模板归口，图不骗人、数不化妆。 |
| 毕 | [baihu/bi](baihu/bi/) | 监测盯防：盯防清单与预警口径归口，异常即报、全绿静默。 |
| 觜 | [baihu/zi](baihu/zi/) | 红队对抗：红队打法与对抗演练归口，先攻己而后攻人。 |
| 参 | [baihu/shen](baihu/shen/) | 对照映射：映射明细与对照报告归口，覆盖、部分、缺口三态分明。 |

### 南方朱雀 · 主显达

> 朱雀七宿居南，夏长之象：开源出得去、协议联得通、推广传得开。

| 宿 | 仓 | 主「……」 |
|---|---|---|
| 井 | [zhuque/jing](zhuque/jing/) | 开源共建：开源台账与共建流程归口，贡献有记录、回流有台账。 |
| 鬼 | [zhuque/gui](zhuque/gui/) | 隐私保护：隐私清单与匿名规范归口，个人信息一道不出门。 |
| 柳 | [zhuque/liu](zhuque/liu/) | 互联协议：协议桩与互联规范归口，MCP 与接口互通、联而不倚。 |
| 星 | [zhuque/xing](zhuque/xing/) | 发布分发：发布流程与渠道台账归口，一发一核、版本只增不覆盖。 |
| 张 | [zhuque/zhang](zhuque/zhang/) | 推广获客：推广打法与获客承接归口，尊重优先、推广殿后。 |
| 翼 | [zhuque/yi](zhuque/yi/) | 多端适配：适配清单与兼容矩阵归口，一端一验、不落虚名。 |
| 轸 | [zhuque/zhen](zhuque/zhen/) | 归档结算：归档规范与结算台账归口，事了档在、账平卷清。 |
## 二十四节气分仓


> 四时流转，六气各领（2026-12-04 定版）。二十八宿环列黄道，二十四节气随天行周而复始：春生、夏长、秋收、冬藏。九星领九大总纲，二十八宿各领细分一线，二十四节气各领一节律；各气从总仓取能力、向总仓归成果，与九仓同源同纪：只增不覆盖、可复算、提炼过三道关。

### 春 · 生发

> 春六气主生发：万事有起点、数据有滋养、唤醒有雷动、分配有均平。

| 气 | 仓 | 主「……」 |
|---|---|---|
| 立春 | [jieqi/lichun](jieqi/lichun/) | 周期启动：把每个进化周期的起点立起来：种子投喂、计划开列、周期归零。 |
| 雨水 | [jieqi/yushui](jieqi/yushui/) | 语料滋养：把数据与语料的灌溉管道归口：润物无声、源清质明。 |
| 惊蛰 | [jieqi/jingzhe](jieqi/jingzhe/) | 唤醒机制：把心跳、唤醒与自愈归口：一声雷动，万物皆醒。 |
| 春分 | [jieqi/chunfen](jieqi/chunfen/) | 均衡分配：把负载均衡与资源分配归口：昼夜均分，不偏不倚。 |
| 清明 | [jieqi/qingming](jieqi/qingming/) | 合规清查：把清查盘点与合规审计归口：清清白白，账目分明。 |
| 谷雨 | [jieqi/guyu](jieqi/guyu/) | 成果归仓：把产出收割与归档归口：雨生百谷，种得其实。 |

### 夏 · 生长

> 夏六气主生长：容量给得足、增量走得稳、任务派得动、峰值测得出。

| 气 | 仓 | 主「……」 |
|---|---|---|
| 立夏 | [jieqi/lixia](jieqi/lixia/) | 扩容生长：把容量规划与扩容归口：万物至此皆长大。 |
| 小满 | [jieqi/xiaoman](jieqi/xiaoman/) | 增量迭代：把灰度发布与增量迭代归口：小得盈满，不骄不躁。 |
| 芒种 | [jieqi/mangzhong](jieqi/mangzhong/) | 任务派发：把调度派发与工单流转归口：有芒之谷可种，有活当派则派。 |
| 夏至 | [jieqi/xiazhi](jieqi/xiazhi/) | 峰值承压：把压测与峰值容量归口：阳极而衰，先测后用。 |
| 小暑 | [jieqi/xiaoshu](jieqi/xiaoshu/) | 预热演练：把演练与预热归口：温热渐升，演在事前。 |
| 大暑 | [jieqi/dashu](jieqi/dashu/) | 极限压测：把极限测试与高温告警归口：大热极验，热极有备。 |

### 秋 · 收敛

> 秋六气主收敛：收割收得清、退让退得稳、提纯滤得净、对账对得齐。

| 气 | 仓 | 主「……」 |
|---|---|---|
| 立秋 | [jieqi/liqiu](jieqi/liqiu/) | 收敛开局：把收割启动与收敛计划归口：一叶知秋，收有章法。 |
| 处暑 | [jieqi/chushu](jieqi/chushu/) | 退避限流：把退避策略与限流归口：暑气至此止，退让有章法。 |
| 白露 | [jieqi/bailu](jieqi/bailu/) | 提纯脱敏：把提纯清洗与脱敏归口：露凝而白，去杂存真。 |
| 秋分 | [jieqi/qiufen](jieqi/qiufen/) | 对账核验：把对账与一致性核验归口：昼夜再均，两本账对得上。 |
| 寒露 | [jieqi/hanlu](jieqi/hanlu/) | 预警降温：把预警与风险提示归口：露寒而冷，先知先报。 |
| 霜降 | [jieqi/shuangjiang](jieqi/shuangjiang/) | 冻结封存：把冻结与封存归口：霜降百工休，封存候令开。 |

### 冬 · 藏养

> 冬六气主藏养：档案入得位、备份备得全、复盘育新种、终检守得住。

| 气 | 仓 | 主「……」 |
|---|---|---|
| 立冬 | [jieqi/lidong](jieqi/lidong/) | 归档入库：把归档入库规范归口：万物收藏，档入其位。 |
| 小雪 | [jieqi/xiaoxue](jieqi/xiaoxue/) | 轻量快照：把快照与轻量备份归口：初雪封地，小照存形。 |
| 大雪 | [jieqi/daxue](jieqi/daxue/) | 全量冷备：把全量备份与冷备归口：大雪封山，备足过冬。 |
| 冬至 | [jieqi/dongzhi](jieqi/dongzhi/) | 复盘新生：把复盘与种子回流归口：冬至一阳生，复盘育新种。 |
| 小寒 | [jieqi/xiaohan](jieqi/xiaohan/) | 健康巡检：把巡检与体检归口：小寒料峭，勤查常暖。 |
| 大寒 | [jieqi/dahan](jieqi/dahan/) | 终检容灾：把终检与容灾演练归口：大寒至极，守岁有备。 |
## 数理分仓


> 数起于一，成于六十四（2026-12-04 定版）。九星领总纲、二十八宿环列、二十四节气周流，数理九系再立其基：太乙为一、阴阳为两面、三才为三道、太玄以三进、四象为四纲、五行为五性、八卦为八象、十二支为十二时、六十四卦为万象。各系从总仓取能力、向总仓归成果，与九仓同源同纪：只增不覆盖、可复算、提炼过三道关。

### 太乙 · 一

> 太乙为一，万化之始。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 太乙 | [taiyi](taiyi/) | 一元归口：唯一真源与单一事实源归口，万变不离其宗。 |

### 阴阳 · 二

> 一动一静，一体两面。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 阳 | [yang](yang/) | 动而生发：把执行与生长面归口：动而生、行而成。 |
| 阴 | [yin](yin/) | 静而藏验：把核验与审计面归口：静而藏、验而明。 |

### 三才 · 三

> 天地人三道并立。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 天 | [tian](tian/) | 天规法则：把标准与法则归口：天规无形、有章可循。 |
| 地 | [di](di/) | 地基承载：把数据与基建归口：地基厚则楼不倾。 |
| 人 | [ren](ren/) | 人参共治：把人与智能体协作归口：人参共治、众智成城。 |

### 太玄三进制 · 三进

> 三进为纲，方州部家四层成八十一首。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 方 | [fang](fang/) | 一进三态：把三态判读基础归口：是、否、待，3^1=3。 |
| 州 | [zhou](zhou/) | 二进九宫：把九宫组合归口：三三成九，3^2=9。 |
| 部 | [bu](bu/) | 三进廿七：把二十七算子对应归口：3^3=27，谱系成列（架构参考实现口径，见 SSOT.md）。 |
| 家 | [jia](jia/) | 四进八十一：把八十一首归口：3^4=81，首首有义。 |

### 四象 · 四

> 四象为纲，领二十八宿。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 青龙 | [qinglong](qinglong/) | 生长之纲：生长线总纲，领东方七宿：生长之事由此纲。 |
| 玄武 | [xuanwu](xuanwu/) | 守藏之纲：守藏线总纲，领北方七宿：守藏之事由此纲。 |
| 白虎 | [baihu](baihu/) | 威断之纲：威断线总纲，领西方七宿：威断之事由此纲。 |
| 朱雀 | [zhuque](zhuque/) | 显达之纲：显达线总纲，领南方七宿：显达之事由此纲。 |

### 五行 · 五

> 五行相生，各领一性。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 金 | [jin](jin/) | 肃杀决断：把裁决与收敛归口：金曰从革、断而有声。 |
| 木 | [mu](mu/) | 曲直生发：把生长与共建归口：木曰曲直、生发有序。 |
| 水 | [shui](shui/) | 润下趋静：把数据与流动归口：水曰润下、流而不争。 |
| 火 | [huo](huo/) | 炎上显达：把发布与显达归口：火曰炎上、照而不灼。 |
| 土 | [tu](tu/) | 稼穑承载：把底座与承载归口：土爰稼穑、载物生金。 |

### 八卦 · 八

> 八卦成列，各领一象。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 乾 | [qian](qian/) | 天纲总领：把标准总纲归口：天行健、纲举目张。 |
| 兑 | [dui](dui/) | 口泽互通：把接口与协议归口：兑为口、通而不倚。 |
| 离 | [li](li/) | 火明照见：把可视化与洞察归口：离为火、明以照暗。 |
| 震 | [zhen](zhen/) | 雷动唤醒：把唤醒与告警归口：震为雷、动而有声。 |
| 巽 | [xun](xun/) | 风行入微：把采集与情报归口：巽为风、无孔不入。 |
| 坎 | [kan](kan/) | 水险设防：把风险与测试归口：坎为水、险中设防。 |
| 艮 | [gen](gen/) | 山止为门：把门禁与封存归口：艮为山、止而有守。 |
| 坤 | [kun](kun/) | 地载厚物：把数据与归档归口：坤为地、厚德载物。 |

### 十二地支 · 十二

> 十二支环列，一日一夜各有其守。

| 名 | 仓 | 主「……」 |
|---|---|---|
| 子 | [zi](zi/) | 夜半值守：把定时任务与值守归口：子时一阳生、夜班最要紧。 |
| 丑 | [chou](chou/) | 反刍复盘：把复盘与消化归口：丑时反刍、细嚼慢咽。 |
| 寅 | [yin](yin/) | 虎威开路：把红队与攻坚归口：寅虎开山、先攻己身。 |
| 卯 | [mao](mao/) | 日出点名：把晨检与点名归口：卯时点卯、日日勤查。 |
| 辰 | [chen](chen/) | 龙抬扩容：把扩容与抬头归口：辰龙抬头、水到渠成。 |
| 巳 | [si](si/) | 蛇蜕更新：把迭代与换新归口：巳蛇善蜕、蜕故孳新。 |
| 午 | [wu](wu/) | 日中承峰：把峰值与承压归口：午时日中、盛极知守。 |
| 未 | [wei](wei/) | 未时归味：把归集与归档归口：未时归仓、味归于正。 |
| 申 | [shen](shen/) | 申明规矩：把合规与规则申明归口：申时申令、规矩先行。 |
| 酉 | [you](you/) | 酉时收割：把收割与收尾归口：酉时收工、颗粒归仓。 |
| 戌 | [xu](xu/) | 戍守防护：把防护与守卫归口：戌时戍守、夜防最严。 |
| 亥 | [hai](hai/) | 亥藏万物：把冷备与深藏归口：亥时藏物、藏而不废。 |

### 六十四卦 · 六十四

> 京房八宫分领，每宫八卦、八八六十四。

**乾宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 乾 | [liushisigua/qiangong/qian](liushisigua/qiangong/qian/) | 自强不息：把核心引擎与主循环归口：天行健、引擎不息。 |
| 姤 | [liushisigua/qiangong/gou](liushisigua/qiangong/gou/) | 不期而遇：把异常与意外发现归口：遇有不测先记录。 |
| 遯 | [liushisigua/qiangong/dun](liushisigua/qiangong/dun/) | 退避有时：把退避与撤离预案归口：退得及时是本事。 |
| 否 | [liushisigua/qiangong/fou](liushisigua/qiangong/fou/) | 闭塞通塞：把故障隔离与断路归口：否极先断、断而后续。 |
| 观 | [liushisigua/qiangong/guan](liushisigua/qiangong/guan/) | 观仰察看：把观测与巡看归口：多看少动、看准再动。 |
| 剥 | [liushisigua/qiangong/bo](liushisigua/qiangong/bo/) | 剥蚀防护：把损耗与老化管理归口：剥而复生、坏前先换。 |
| 晋 | [liushisigua/qiangong/jin](liushisigua/qiangong/jin/) | 晋升有序：把升级与晋级流程归口：晋有阶梯、升有考核。 |
| 大有 | [liushisigua/qiangong/dayou](liushisigua/qiangong/dayou/) | 大获所有：把成果丰收与资产盘点归口：大有不忘谦守。 |

**坎宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 坎 | [liushisigua/kangong/kan](liushisigua/kangong/kan/) | 险中求信：把风险与险情管理归口：行险而不失其信。 |
| 节 | [liushisigua/kangong/jie](liushisigua/kangong/jie/) | 节制有度：把限流与配额归口：节以制度、不伤不害。 |
| 屯 | [liushisigua/kangong/tun](liushisigua/kangong/tun/) | 屯聚初生：把缓冲与排队归口：初创多艰、屯以待时。 |
| 既济 | [liushisigua/kangong/jijie](liushisigua/kangong/jijie/) | 事成核验：把完成验收归口：既济犹防、成而不骄。 |
| 革 | [liushisigua/kangong/ge](liushisigua/kangong/ge/) | 革故鼎新：把重构与变更归口：革当其时、变而有据。 |
| 丰 | [liushisigua/kangong/feng](liushisigua/kangong/feng/) | 丰大宜守：把容量与丰富度归口：丰不外露、盛极知戒。 |
| 明夷 | [liushisigua/kangong/mingyi](liushisigua/kangong/mingyi/) | 明入地中：把降级运行归口：晦而转、伤而不断。 |
| 师 | [liushisigua/kangong/shi](liushisigua/kangong/shi/) | 师出以律：把调度与协同归口：师出以律、纪律为先。 |

**艮宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 艮 | [liushisigua/gongong/gen](liushisigua/gongong/gen/) | 止而有守：把门禁与准入归口：当止则止、止处即安。 |
| 贲 | [liushisigua/gongong/bi](liushisigua/gongong/bi/) | 文饰有质：把美化与呈现归口：质先文后、饰不掩质。 |
| 大畜 | [liushisigua/gongong/daxu](liushisigua/gongong/daxu/) | 厚积储备：把大储备与蓄力归口：畜养深厚、用时不慌。 |
| 损 | [liushisigua/gongong/sun](liushisigua/gongong/sun/) | 损益有节：把裁减与瘦身归口：损上益下、减而有度。 |
| 睽 | [liushisigua/gongong/kui](liushisigua/gongong/kui/) | 异中求同：把差异检测归口：睽而必核、异中找同。 |
| 履 | [liushisigua/gongong/lv](liushisigua/gongong/lv/) | 践履笃行：把执行落地归口：履虎尾而不咥、行必踏实。 |
| 中孚 | [liushisigua/gongong/zhongfu](liushisigua/gongong/zhongfu/) | 信及豚鱼：把信用与承诺归口：孚信为本、诺必践。 |
| 渐 | [liushisigua/gongong/jian](liushisigua/gongong/jian/) | 循序渐进：把灰度与渐进归口：鸿渐于陆、进以渐。 |

**震宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 震 | [liushisigua/zhengong/zhen](liushisigua/zhengong/zhen/) | 雷动警醒：把告警与震动归口：雷发声、惊而醒。 |
| 豫 | [liushisigua/zhengong/yu](liushisigua/zhengong/yu/) | 备乐有豫：把预案与预备归口：凡事豫则立。 |
| 解 | [liushisigua/zhengong/xie](liushisigua/zhengong/xie/) | 赦过解难：把故障解除归口：解而赦、难而纾。 |
| 恒 | [liushisigua/zhengong/heng](liushisigua/zhengong/heng/) | 恒久有常：把稳态与常轨归口：恒非死守、常有常新。 |
| 升 | [liushisigua/zhengong/sheng](liushisigua/zhengong/sheng/) | 积升成势：把增长与上升归口：升以时、聚以势。 |
| 井 | [liushisigua/zhengong/jing](liushisigua/zhengong/jing/) | 井养不穷：把资源池归口：井冽寒泉、养而不穷。 |
| 大过 | [liushisigua/zhengong/daguo](liushisigua/zhengong/daguo/) | 过极虑险：把超限处理归口：大过之极、行险慎独。 |
| 随 | [liushisigua/zhengong/sui](liushisigua/zhengong/sui/) | 随时而动：把跟随同步归口：随有主见、动不失时。 |

**巽宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 巽 | [liushisigua/xungong/xun](liushisigua/xungong/xun/) | 随风入微：把传播与渗透归口：风行草偃、入微无声。 |
| 小畜 | [liushisigua/xungong/xiaoxu](liushisigua/xungong/xiaoxu/) | 小积成畜：把增量积累归口：小畜待发、积少成多。 |
| 家人 | [liushisigua/xungong/jiaren](liushisigua/xungong/jiaren/) | 内外有别：把内部协同归口：家人有纪、内外有别。 |
| 益 | [liushisigua/xungong/yi4](liushisigua/xungong/yi4/) | 损上益下：把优化增益归口：益动而巽、日进无疆。 |
| 无妄 | [liushisigua/xungong/wuwang](liushisigua/xungong/wuwang/) | 不妄为：把防误报与防误操作归口：无妄之往、慎独为门。 |
| 噬嗑 | [liushisigua/xungong/shike](liushisigua/xungong/shike/) | 咬合去滞：把查重去重归口：噬而嗑之、去滞存真。 |
| 颐 | [liushisigua/xungong/yi2](liushisigua/xungong/yi2/) | 颐养有节：把滋养与喂养归口：节饮食、慎言语。 |
| 蛊 | [liushisigua/xungong/gu](liushisigua/xungong/gu/) | 治蛊除弊：把除弊与修复归口：蛊非天降、弊由人治。 |

**离宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 离 | [liushisigua/ligong/li](liushisigua/ligong/li/) | 火丽文明：把可视化与呈现归口：明两作、照四方。 |
| 旅 | [liushisigua/ligong/lv3](liushisigua/ligong/lv3/) | 旅次有栖：把迁移与搬家归口：旅即次、行有栖。 |
| 鼎 | [liushisigua/ligong/ding](liushisigua/ligong/ding/) | 鼎新取新：把创新与上新归口：革故所以鼎新。 |
| 未济 | [liushisigua/ligong/weijie](liushisigua/ligong/weijie/) | 未成续办：把待办与未竟归口：未济非败、续而竟之。 |
| 蒙 | [liushisigua/ligong/meng](liushisigua/ligong/meng/) | 启蒙养正：把教育与传承归口：蒙以养正、圣功也。 |
| 涣 | [liushisigua/ligong/huan](liushisigua/ligong/huan/) | 涣而复聚：把解耦与重组归口：涣其群、聚以义。 |
| 讼 | [liushisigua/ligong/song](liushisigua/ligong/song/) | 讼必有归：把争议处理归口：讼不可成、归之于理。 |
| 同人 | [liushisigua/ligong/tongren](liushisigua/ligong/tongren/) | 同心协同：把共识与协作归口：同人于野、亨。 |

**坤宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 坤 | [liushisigua/kungong/kun](liushisigua/kungong/kun/) | 厚德载物：把数据承载归口：地势坤、载物无疆。 |
| 复 | [liushisigua/kungong/fu](liushisigua/kungong/fu/) | 一阳来复：把恢复与回归归口：复见天地心。 |
| 临 | [liushisigua/kungong/lin](liushisigua/kungong/lin/) | 临下以察：把巡检与临查归口：临事而惧、察下以宽。 |
| 泰 | [liushisigua/kungong/tai](liushisigua/kungong/tai/) | 上下交泰：把链路通畅归口：泰极防否、通时思塞。 |
| 大壮 | [liushisigua/kungong/dazhuang](liushisigua/kungong/dazhuang/) | 壮而守礼：把扩容与强盛归口：大壮则止、壮不以猛。 |
| 夬 | [liushisigua/kungong/guai](liushisigua/kungong/guai/) | 决断去疑：把裁决归口：夬决行、断而和。 |
| 需 | [liushisigua/kungong/xu](liushisigua/kungong/xu/) | 需时待命：把队列与等待归口：需者事之期、待而有备。 |
| 比 | [liushisigua/kungong/bi](liushisigua/kungong/bi/) | 亲比相协：把联盟与协作归口：比之自内、亲而不昵。 |

**兑宫**

| 名 | 仓 | 主「……」 |
|---|---|---|
| 兑 | [liushisigua/duigong/dui](liushisigua/duigong/dui/) | 口泽传信：把接口与互通归口：兑者说也、说而能信。 |
| 困 | [liushisigua/duigong/kun2](liushisigua/duigong/kun2/) | 困而思通：把瓶颈管理归口：困而不失其所、穷乃思变。 |
| 萃 | [liushisigua/duigong/cui](liushisigua/duigong/cui/) | 萃聚成众：把聚合归口：萃者聚也、聚以正。 |
| 咸 | [liushisigua/duigong/xian](liushisigua/duigong/xian/) | 感而遂通：把联动与感应归口：咸其心、感而应。 |
| 蹇 | [liushisigua/duigong/jian2](liushisigua/duigong/jian2/) | 蹇时反身：把降级归口：蹇难反身、修德避难。 |
| 谦 | [liushisigua/duigong/qian2](liushisigua/duigong/qian2/) | 谦谦自牧：把谦抑推广归口：谦尊而光、推广殿后。 |
| 小过 | [liushisigua/duigong/xiaoguo](liushisigua/duigong/xiaoguo/) | 过恭省事：把容错归口：小过可容、大过必纠。 |
| 归妹 | [liushisigua/duigong/guimei](liushisigua/duigong/guimei/) | 归得其所：把归位归口：归妹以正、位而当。 |

## 快速开始

```bash
# 跑全部算子单测
for t in $(find . -name "test_*.py"); do python3 "$t"; done

# 全量盘点（含缺口清单与快照留痕）
python3 kernel/evolution.py patrol
```


## Agent 一键接入

给智能体/Agent 用的最短路径：

```bash
# 1. 安装
git clone https://github.com/tanbopiao/xuanji.git && cd xuanji

# 2. 验证（从源码克隆本仓后）
# 见 README 快速开始
```

完整自装手册（环境确认 → 安装 → 接入方式 → 验证 → 常见问题）见 **[docs/agent-setup.md](docs/agent-setup.md)**。
## 许可

代码 Apache-2.0；评测数据 CC-BY-4.0。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is xuanji?**
璇玑 Xuanji (xuanji) — 可复算的标准遵守度量台：标准如天规，如何被遵守须有一台可复算的仪器. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
