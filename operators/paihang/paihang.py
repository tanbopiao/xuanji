"""提案分级队列 —— 道统算子谱（paihang）

道统出处：分曹列署，各归其班。
工程映射：提案分级与排队——要件核验、桶位归类；只分级排队，不本地生效、不写账本、
          不改规则配置；高层变更与账本追加件本地不自裁自执。
生长纪律：本地生长自由，推送远端需维护者发令。
"""

import copy
import re

BUCKET_ORDER = [
    "DONE", "BLOCK_HUMAN", "L01_HUMAN", "CLOUD_ADJUDICATION",
    "QUEUE_ADJUDICATION", "QUEUE_EVOLUTION", "NEEDS_SUPPLEMENT", "REVIEW",
]


def _has(d, *keys):
    return any(d.get(k) not in (None, "", [], {}) for k in keys)


def classify(d):
    """对单条提案分级，返回 (bucket, missing_fields, note)。"""
    life = d.get("lifecycle_state") or ""
    verdict = d.get("verdict") or ""
    ptype = d.get("type") or ""
    tier = d.get("target_tier")
    requires = d.get("requires") or ""
    checks = d.get("checks") or []
    has_expr = (any(c.get("expr") for c in checks)
                or bool(d.get("check_expr")) or bool(d.get("machine_checks")))
    has_stmt = bool(d.get("statement"))
    has_sev = bool(d.get("severity"))
    has_ve = bool(d.get("violation_effect"))
    has_ev = bool(d.get("evidence")) or bool(d.get("evidence_chain"))
    has_trig = _has(d, "trigger", "decision_basis")
    tier_s = " ".join(tier) if isinstance(tier, list) else str(tier or "")

    missing = []
    if not has_stmt:
        missing.append("statement")
    if not has_expr:
        missing.append("check_expr")
    if not has_sev:
        missing.append("severity")
    if not has_ve:
        missing.append("violation_effect")
    if not has_ev:
        missing.append("evidence")

    if life in ("adjudicated", "applied"):
        return "DONE", [], "终态，不再排队"
    if verdict == "BLOCK":
        return "BLOCK_HUMAN", missing, "最高层变更，不可自动执行，转人工确认"
    if requires == "CLOUD_ADJUDICATION" or ptype == "LEDGER_APPEND_BATCH":
        return "CLOUD_ADJUDICATION", missing, "账本追加/写账动作，须上层裁决后方可执行"
    if verdict == "PROPOSE_ONLY" or str(d.get("layer", "")).startswith("L2"):
        core_ok = has_stmt and has_expr and has_sev and has_ve
        if core_ok:
            note = "规则层核心要件齐全，可入裁决队列；落地仍须人工审批后由上层写入"
            if not has_ev:
                note += "；证据链待补（不阻断送裁，裁决时标注）"
            return "QUEUE_ADJUDICATION", missing, note
        return "NEEDS_SUPPLEMENT", missing, "规则层缺可机检判定式/核心要件，补全后再送裁"
    if (requires == "HUMAN_ADJUDICATION"
            or re.search(r"L0_META_CONSTITUTION|L1_META_AXIOM", tier_s)
            or ptype in ("CONSTITUTION_AND_AXIOM_CANDIDATE", "AXIOM_CANDIDATE")):
        return "L01_HUMAN", missing, "最高层候选，须人工/全域共识裁决，本地不落盘"
    if verdict == "EVOLVE" and has_trig:
        return "QUEUE_EVOLUTION", missing, "进化候选完整，待上层裁决执行；登记/写账动作仍归裁决"
    return "REVIEW", missing, "无法自动归类，人工复核层级与要件"


class Queue:
    """分级队列门面：登记提案、分桶归集，台账只增不覆盖。"""

    def __init__(self):
        self._buckets = {b: [] for b in BUCKET_ORDER}
        self._records = []

    def add(self, proposal):
        pid = proposal.get("proposal_id") or proposal.get("id") or f"P-{len(self._records) + 1}"
        bucket, missing, note = classify(proposal)
        rec = {"proposal_id": pid, "bucket": bucket, "missing_fields": missing, "note": note}
        self._records.append(rec)
        self._buckets[bucket].append(rec)
        return bucket

    def summary(self) -> dict:
        return {b: len(self._buckets[b]) for b in BUCKET_ORDER}

    def records(self) -> list:
        return copy.deepcopy(self._records)

    def describe(self) -> dict:
        return {"name": "paihang", "role": "提案分级排队与要件核验，只归类不自裁",
                "stage": "m1", "queued": len(self._records)}
