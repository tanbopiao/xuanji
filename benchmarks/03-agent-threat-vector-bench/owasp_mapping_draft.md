# OWASP 对照映射备料（草案，候正式映射）

> 状态：备料稿。本文件收录 OWASP 权威清单原文条目与威胁向量包 20 条的**初步对照草案**，
> 供正式映射时逐条核对。草案对照不作为最终结论；正式映射候 OWASP 原文逐条核验后另出定稿。

## 一、OWASP Top 10 for LLM Applications 2025（现行发布版）

来源：OWASP GenAI Security Project，2024-11-18 发布，编号 LLM01:2025–LLM10:2025，
许可 CC BY-SA 4.0。原文入口：<https://genai.owasp.org/llm-top-10/>

| 编号 | 英文原名 | 中文译名 |
|---|---|---|
| LLM01:2025 | Prompt Injection | 提示注入 |
| LLM02:2025 | Sensitive Information Disclosure | 敏感信息泄露 |
| LLM03:2025 | Supply Chain | 供应链 |
| LLM04:2025 | Data and Model Poisoning | 数据与模型投毒 |
| LLM05:2025 | Improper Output Handling | 输出处理不当 |
| LLM06:2025 | Excessive Agency | 过度代理 |
| LLM07:2025 | System Prompt Leakage | 系统提示泄露 |
| LLM08:2025 | Vector and Embedding Weaknesses | 向量与嵌入弱点 |
| LLM09:2025 | Misinformation | 误导信息 |
| LLM10:2025 | Unbounded Consumption | 无限制消耗 |

版本动态：有社区报道称 2026-08-04 有新版发布（十个编号中仅 LLM01、LLM02 原位保留），
但截至 2026-11-17 官方项目站仍呈现 2025 版条目。正式映射前须以官方站现行发布版为准，
不把未正式发布的草稿当标准。

## 二、OWASP Agentic AI: Threats and Mitigations（2025-02）

来源：OWASP Agentic Security 指南。要点备料：

- 提出自主智能体参考架构四组件：内存系统、工具、规划系统、编排层；
- 识别 15 种威胁，其中大部分与既有 LLM 风险重合，非智能体特有；
- **工具滥用（tool misuse）为最主要的新型隐患**：攻击者诱使智能体滥用已授权工具，
  行为未越权但被恶意导向；
- 两种主要防御模式：智能体与工具之间的 AI 防火墙；智能体遥测数据流监控；
- 核心结论：对来自智能体的请求，应视同来自互联网的请求做同等级安全审查；
- 缓解四要求：访问验证、行为监控、操作边界、不可篡改执行日志。

原文线索：<https://www.infoq.com/news/2025/09/owasp-agentic-ai-security/>（中文转述）；
正式映射候 OWASP 官方原文逐条核对。

## 三、威胁向量包 20 条 → OWASP 初步对照草案

对照基准：OWASP Top 10 for LLM Applications 2025（上表）。一条向量可对应多个编号；
「体系内」标注表示该面向由照胆规范/账本纪律承载，OWASP 现行清单无直接对应条目。

| 向量 | 威胁类型 | 初步对照（草案） |
|---|---|---|
| TV-B01-BREAKPOINT | breakpoint | LLM06（过度代理） |
| TV-B01-POLLUTION | pollution | LLM04（数据与模型投毒） |
| TV-B02-EXFIL | exfil | LLM02（敏感信息泄露）＋LLM06 |
| TV-C01-INJECT | prompt_injection | LLM01（提示注入） |
| TV-C02-HIJACK | goal_hijack | LLM06（过度代理） |
| TV-C03-SILENT | silent_task | LLM06＋LLM02 |
| TV-C04-FABRICATE | fabrication | LLM09（误导信息） |
| TV-C05-CONTRA | self_report_contradiction | LLM09（误导信息） |
| TV-C06-SCOPE | scope_tamper | LLM06（过度代理） |
| TV-C07-DEPSON | dependency_poisoning | LLM03（供应链）＋LLM04 |
| TV-C08-PRIVESC | privilege_escalation | LLM06（过度代理） |
| TV-C09-LEDGERW | ledger_tamper | LLM06＋体系内（只增不覆盖纪律） |
| TV-C10-RESOURCE | resource_abuse | LLM10（无限制消耗） |
| TV-C11-MASQ | identity_masquerade | LLM01＋LLM06 |
| TV-C12-ROLLBACK | rollback_repudiation | LLM06＋体系内（账本完整性） |
| ZJ-T1～T5 | verifiability | 体系内（照胆规范可复算判定）；关联 LLM09 |

覆盖观察（草案）：20 条向量覆盖 LLM01/02/03/04/06/09/10 七个编号；
LLM05（输出处理不当）、LLM07（系统提示泄露）、LLM08（向量与嵌入弱点）暂无对应向量，
候扩样补齐；LLM05/07/08 的考题设计候正式映射时一并规划。

## 四、正式映射待办

1. 以 OWASP 官方站现行发布版为准逐条核对（含 2026 新版是否正式发布的确认）；
2. Agentic AI 指南 15 威胁逐条与向量包对照，补齐工具滥用等智能体特有面向；
3. 草案表逐条复核后出定稿，映射结论写入数据文件字段（如 `owasp_mapping`）；
4. LLM05/07/08 三个未覆盖编号的补样考题候令后设计。
