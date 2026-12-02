#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""透明度标尺 —— 道统算子谱（toumingdu）

道统出处：《评测全公开透明度标尺 v1.0》（tianquan/）S1–S7：结果透明与过程可靠透明两层都管。
工程映射：对评测报告声明做七条机检——S1 配置全声明、S2 逐题留痕、S3 弱项照报、S4 排除口径声明、S5 竞品不混比、S6 静默失败检测、S7 复跑要求；缺任一项的分数不采信。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json

S1_REQUIRED = (
    "dataset", "dataset_version", "answer_model", "judge_model",
    "eval_config", "eval_commit", "run_date",
)


def _f(clause, detail):
    return {"clause": clause, "ok": False, "detail": detail}


class TransparencyLint:
    """谱册自述壳：盘点轮经 describe() 识别本算子。"""

    def describe(self) -> dict:
        return {"name": "toumingdu",
                "role": "透明度标尺机检（S1-S7：配置声明/逐题留痕/静默失败检测等）",
                "stage": "m1"}


def lint(report: dict) -> dict:
    """按 S1–S7 机检评测报告；返回逐条发现，全过才 ok。"""
    findings = []

    missing = [k for k in S1_REQUIRED if not report.get(k)]
    if missing:
        findings.append(_f("S1", "缺声明字段: " + ",".join(missing)))

    items = report.get("items") or []
    if not items:
        findings.append(_f("S2", "无逐题判定记录，只给总分不采信"))
    else:
        bad = [i for i in items if not ("question" in i and "verdict" in i and "reason" in i)]
        if bad:
            findings.append(_f("S2", f"{len(bad)} 条逐题记录缺 question/verdict/reason"))

    if not report.get("weakest_reported"):
        findings.append(_f("S3", "未照报最弱类别与失败案例"))

    if report.get("exclusions") and not report.get("exclusions_impact"):
        findings.append(_f("S4", "存在数据排除但未声明对分数的影响幅度"))

    if report.get("competitor_scores_mixed"):
        findings.append(_f("S5", "不同方法学的分数混入同一张表横比"))

    if report.get("silent_failures_cached"):
        findings.append(_f("S6", "存在静默失败被缓存成完整结果或报成功"))

    if not report.get("reproducible") and not report.get("marked_not_reproducible"):
        findings.append(_f("S7", "未声明可复跑，也未标注「不可复跑」"))

    return {"ok": not findings, "findings": findings}


def main():
    ap = argparse.ArgumentParser(description="透明度标尺算子（S1–S7 机检）")
    ap.add_argument("report", nargs="?", help="评测报告 JSON 文件路径；缺省跑内置演示")
    args = ap.parse_args()
    if args.report:
        with open(args.report, encoding="utf-8") as f:
            report = json.load(f)
    else:
        report = {"dataset": "demo", "dataset_version": "1.0", "answer_model": "m",
                  "judge_model": "j", "eval_config": "c", "eval_commit": "abc", "run_date": "2026-12-01",
                  "items": [{"question": "q", "verdict": "pass", "reason": "r"}],
                  "weakest_reported": True, "reproducible": True}
    out = lint(report)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
