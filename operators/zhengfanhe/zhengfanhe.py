#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""正反合三关 —— 道统算子谱（zhengfanhe）

道统出处：《正反合质量评审标准规范 v1.0》（tianquan/）第七节与《开源共建纪律标准规范》第 07 模块：发布前三关，关关留痕。
工程映射：对评审关检记录做机检——第一关行号逐条复核有记录、第二关删 AI 味有结论、第三关四问绑事实（证据/强度/过度推断/对方挑战点）逐项在案；三关全过才算过。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json

GATE3_QUESTIONS = ("evidence", "strength", "overreach", "challenge")


class ZhengfanheGate:
    """谱册自述壳：盘点轮经 describe() 识别本算子。"""

    def describe(self) -> dict:
        return {"name": "zhengfanhe",
                "role": "正反合三关机检（行号复核/删AI味/四问绑事实）",
                "stage": "m1"}


def validate(review: dict) -> dict:
    """机检发布前三关关检记录；返回逐条发现，三关全过才 ok。"""
    findings = []

    g1 = review.get("gate1_line_check") or {}
    if not g1.get("checked_count"):
        findings.append("第一关：未留行号逐条复核记录（核了什么/改了几处）")
    elif not g1.get("conclusion"):
        findings.append("第一关：复核结论缺失")

    if not review.get("gate2_ai_flavor_removed"):
        findings.append("第二关：未删 AI 味（挑最像 AI 写的一句删掉重写，直到挑不出）")

    g3 = review.get("gate3_four_questions") or {}
    missing = [q for q in GATE3_QUESTIONS if not g3.get(q)]
    if missing:
        findings.append("第三关：四问未绑事实，缺 " + ",".join(missing))

    return {"ok": not findings, "findings": findings}


def main():
    ap = argparse.ArgumentParser(description="正反合三关算子")
    ap.add_argument("record", nargs="?", help="关检记录 JSON 文件路径；缺省跑内置演示")
    args = ap.parse_args()
    if args.record:
        with open(args.record, encoding="utf-8") as f:
            review = json.load(f)
    else:
        review = {
            "gate1_line_check": {"checked_count": 12, "fixed": 2, "conclusion": "行号引文逐字复核通过"},
            "gate2_ai_flavor_removed": True,
            "gate3_four_questions": {
                "evidence": "实测复现", "strength": "逐行追踪",
                "overreach": "无", "challenge": "对方可能质疑样本量，已补对照",
            },
        }
    out = validate(review)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    raise SystemExit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
