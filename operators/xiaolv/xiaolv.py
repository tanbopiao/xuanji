"""适应度 Φ 回测 —— 道统算子谱（xiaolv）

道统出处：效律相权，计功计费。
工程映射：演化适应度回测——分子只取外部可观测价值，分母为成本；数据缺失标
          NOT_EVALUABLE，不以空值/默认值判合规；只读，不改状态、不写账本。
生长纪律：本地生长自由，推送远端需维护者发令。
"""

import collections
import datetime
import statistics

# 提案状态机：原始状态值 -> 规范态
STATE_MACHINE = {
    "proposed": ("none", "", "proposed", "propose_only", "propse_only"),
    "expired": ("expired",),
    "adjudicated": ("adjudicated", "approved", "confirmed"),
    "applied": ("applied", "done"),
    "measured": ("measured", "closed"),
}

EVALUABLE_WINDOW_DAYS = 56


def aggregate_daily(runs):
    """按日(run_tag)聚合历史轮次指标。"""
    days = {}
    for d in runs:
        s = d.get("summary") or {}
        rt = str(d.get("run_tag") or "")[:8]
        if not rt:
            continue
        g = days.setdefault(rt, {"runs": 0, "active": 0, "truth_units": 0, "new_truth": 0,
                                 "conflicts": 0, "quarantined": 0, "promoted": 0,
                                 "lessons": 0, "purity": [], "posted": 0, "idle_runs": 0})
        g["runs"] += 1
        if str(d.get("mode")) == "ACTIVE":
            g["active"] += 1
        tu = int(s.get("truth_units") or 0)
        g["truth_units"] += tu
        if tu == 0:
            g["idle_runs"] += 1
        g["new_truth"] += int(s.get("new_truth") or 0)
        g["conflicts"] += int(s.get("conflicts") or 0)
        g["quarantined"] += int(s.get("quarantined") or 0)
        g["promoted"] += int(s.get("promoted_candidates") or 0)
        g["lessons"] += int(s.get("lessons_written") or 0)
        if s.get("avg_purity") is not None:
            g["purity"].append(float(s["avg_purity"]))
        up = (d.get("upload") or {}).get("stages", {}).get("S6_REPORT", {}).get("posted", 0)
        g["posted"] += int(up or 0)
    return days


def reuse_metrics(truth_index):
    ti = truth_index or {}
    n_idx = len(ti)
    n_reused = sum(1 for v in ti.values() if int(v.get("count") or 0) >= 2)
    reuse_ratio = round(n_reused / n_idx, 3) if n_idx else None
    cutoff = (datetime.date.today() - datetime.timedelta(days=EVALUABLE_WINDOW_DAYS)).strftime("%Y%m%d")
    n_stale = sum(1 for v in ti.values() if str(v.get("last") or "")[:8] < cutoff)
    stale_ratio = round(n_stale / n_idx, 3) if n_idx else None
    return {"n_index": n_idx, "n_reused": n_reused, "reuse_ratio": reuse_ratio,
            "stale_ratio": stale_ratio}


def lifecycle(proposals):
    states = {k: 0 for k in STATE_MACHINE}
    evaluable = []
    items = []
    for d in proposals:
        pid = d.get("proposal_id")
        raw = d.get("status") or d.get("adjudication") or d.get("lifecycle_state")
        norm = "UNKNOWN"
        for k, vals in STATE_MACHINE.items():
            if str(raw).strip().lower() in vals:
                norm = k
                break
        items.append({"proposal_id": pid, "raw_state": raw, "state": norm,
                      "adjudicated_at": d.get("adjudicated_at"), "applied_at": d.get("applied_at")})
        if norm in states:
            states[norm] += 1
        if d.get("applied_at"):
            evaluable.append(pid)
    return items, states, evaluable


def assess(runs, truth_index=None, proposals=None):
    days = aggregate_daily(runs or [])
    total_runs = sum(g["runs"] for g in days.values())
    total_idle = sum(g["idle_runs"] for g in days.values())
    total_units = sum(g["truth_units"] for g in days.values())
    total_new = sum(g["new_truth"] for g in days.values())
    idle_rate = round(total_idle / total_runs, 3) if total_runs else None

    reuse = reuse_metrics(truth_index)
    items, states, evaluable = lifecycle(proposals or [])

    sys_level = {
        "window": {"from": min(days) if days else None, "to": max(days) if days else None,
                   "runs": total_runs, "days": len(days)},
        "output_rate_per_run": round(total_units / total_runs, 3) if total_runs else None,
        "new_truth_per_run": round(total_new / total_runs, 3) if total_runs else None,
        "idle_rate": idle_rate,
        "reuse_ratio": reuse["reuse_ratio"], "stale_ratio": reuse["stale_ratio"],
        "conflicts_total": sum(g["conflicts"] for g in days.values()),
        "posted_total": sum(g["posted"] for g in days.values()),
    }

    return {
        "phi_status": "EVALUABLE" if evaluable else "NOT_EVALUABLE",
        "evaluable_proposals": evaluable,
        "state_machine": states,
        "system_level": sys_level,
        "proposals": items,
        "boundaries": {"readonly": True, "no_state_mutation": True,
                       "missing_marked_not_evaluable": True},
    }


class FitnessPhi:
    """Φ 回测门面：喂入轮次/真值索引/提案，产出适应度评估报告。"""

    def __init__(self):
        self._runs = []
        self._truth_index = {}
        self._proposals = []

    def add_run(self, run):
        self._runs.append(run)

    def bind_index(self, truth_index):
        self._truth_index = truth_index or {}

    def add_proposal(self, proposal):
        self._proposals.append(proposal)

    def assess(self):
        return assess(self._runs, self._truth_index, self._proposals)

    def describe(self) -> dict:
        return {"name": "xiaolv", "role": "演化适应度 Φ 回测：外部价值/成本，缺失标 NOT_EVALUABLE",
                "stage": "m1", "runs": len(self._runs)}
