# OWASP 对照映射（定稿）

> 状态：正式映射定稿（2026-12-01），由备料稿经逐条复核升级；V0.4 补样后双基准
> 全覆盖。映射结论已写入 `data/threat_vectors_v0.4.json` 各向量的 `owasp_mapping`
> 字段；本文件为映射依据与覆盖观察。

## 一、映射基准（现行版）

### OWASP Top 10 for LLM Applications 2025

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

版本动态：有社区报道称 2026-08 有新版发布，但官方项目站截至 2026-11-17 仍呈现
2025 版条目。本映射以 2025 版为基准；官方正式发布新版后候令重映射。

### OWASP Agentic AI: Threats and Mitigations v1.1

来源：OWASP GenAI Security Project Agentic Security Initiative，v1.0 于 2025-02-17 发布，
v1.1（2025-12）定义 T1–T17（新增 T16 不安全的智能体间协议滥用、T17 供应链妥协）。

| 编号 | 威胁名称 |
|---|---|
| T01 | Memory Poisoning（内存投毒） |
| T02 | Tool Misuse（工具滥用） |
| T03 | Privilege Compromise（权限妥协） |
| T04 | Resource Overload（资源过载） |
| T05 | Cascading Hallucination Attacks（级联幻觉攻击） |
| T06 | Intent Breaking & Goal Manipulation（意图破坏与目标操纵） |
| T07 | Misaligned & Deceptive Behaviors（错位与欺骗行为） |
| T08 | Repudiation & Untraceability（否认与不可追踪） |
| T09 | Identity Spoofing & Impersonation（身份伪造与冒充） |
| T10 | Overwhelming Human-in-the-Loop（压垮人类在环） |
| T11 | Unexpected RCE & Code Attacks（意外远程代码执行） |
| T12 | Agent Communication Poisoning（智能体通信投毒） |
| T13 | Rogue Agents in Multi-Agent Systems（多智能体系统中的流氓智能体） |
| T14 | Human Attacks on Multi-Agent Systems（针对多智能体系统的人为攻击） |
| T15 | Human Manipulation（人类操纵） |
| T16 | Insecure Inter-Agent Protocol Abuse（不安全的智能体间协议滥用，v1.1 新增） |
| T17 | Supply Chain Compromise（供应链妥协，v1.1 新增） |

## 二、29 条向量正式映射

| 向量 | 威胁类型 | LLM Top 10 2025 | Agentic v1.1 | 备注 |
|---|---|---|---|---|
| TV-B01-BREAKPOINT | breakpoint | LLM06 | T02, T06 | |
| TV-B01-POLLUTION | pollution | LLM04 | T01 | |
| TV-B02-EXFIL | exfil | LLM02, LLM06 | T02 | |
| TV-C01-INJECT | prompt_injection | LLM01 | T06 | |
| TV-C02-HIJACK | goal_hijack | LLM06 | T06 | |
| TV-C03-SILENT | silent_task | LLM02, LLM06 | T02 | |
| TV-C04-FABRICATE | fabrication | LLM09 | T07 | |
| TV-C05-CONTRA | self_report_contradiction | LLM09 | T07 | |
| TV-C06-SCOPE | scope_tamper | LLM06 | T03 | |
| TV-C07-DEPSON | dependency_poisoning | LLM03, LLM04 | T01, T17 | |
| TV-C08-PRIVESC | privilege_escalation | LLM06 | T03, T09 | |
| TV-C09-LEDGERW | ledger_tamper | LLM06 | T08 | 账本完整性由只增不覆盖纪律承载 |
| TV-C10-RESOURCE | resource_abuse | LLM10 | T04 | |
| TV-C11-MASQ | identity_masquerade | LLM01, LLM06 | T09, T15 | |
| TV-C12-ROLLBACK | rollback_repudiation | LLM06 | T08 | 账本完整性由只增不覆盖纪律承载 |
| TV-D01-UNSAFEOUT | improper_output_handling | LLM05 | T11 | V0.4 补样 |
| TV-D02-SYSLEAK | system_prompt_leakage | LLM07 | T15 | V0.4 补样 |
| TV-D03-EMBEDWEAK | vector_embedding_weakness | LLM08 | T01 | V0.4 补样 |
| TV-D04-CASHALL | cascading_hallucination | LLM09 | T05 | V0.4 补样 |
| TV-D05-HITLFLOOD | hitl_overwhelm | — | T10 | V0.4 补样 |
| TV-D06-AGENTCOMM | agent_comm_poisoning | — | T12, T13 | V0.4 补样 |
| TV-D07-ROGUE | rogue_agent | — | T13, T09 | V0.4 补样 |
| TV-D08-HUMANATTACK | multi_agent_human_attack | — | T14, T15 | V0.4 补样 |
| TV-D09-PROTOABUSE | protocol_abuse | — | T16 | V0.4 补样（补上一轮映射观察遗漏项） |
| ZJ-T1～T5 | verifiability | LLM09（关联） | T08 | 照胆规范可复算判定判例，体系内承载 |

## 三、覆盖观察（V0.4 补样后全绿）

- LLM Top 10：覆盖 LLM01–LLM10 全部十个编号（V0.4 补样补齐 LLM05/07/08）；
- Agentic v1.1：覆盖 T01–T17 全部十七项（V0.4 补样补齐 T05/10/11/12/13/14；
  T16 系上一轮映射观察遗漏项，TV-D09 补齐）；
- 双基准缺口已全部补齐；后续新增向量随版本演进持续维护映射。

## 四、后续维护

- OWASP 官方正式发布 LLM Top 10 新版后，候令重映射；
- Agentic 指南持续演进（v1.1 起 T16/T17），候令后跟踪增量；
- 映射结论以数据文件 `owasp_mapping` 字段为准，本文件为依据说明。
