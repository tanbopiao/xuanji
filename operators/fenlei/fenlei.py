#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分类分级 —— 道统算子谱（fenlei）

道统出处：辨类定级，使真值各归其位。
工程映射：真值记录四类打标（rule/experience/fact/noise）+ L1–L4 价值分级。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import collections
import json
import re

DEFAULT_RULES = {
    "rule": r"METALAW|METARULE|META-LAW|META-RULE|AXIOM|CONSTITUTION|PROTOCOL|LAW|RULE|SOP|判据|公理|元法则|元规则|元公理|元宪法|契约|红线",
    "experience": r"DEPLOY|REFRESH|INJECTION|EXPERIENCE|SYNC|VERIFY|REGISTER|EXEC|DONE|SELF_REFLECTION|EVOLUTION|CONFLICT|巡检|部署|注入|蒸馏|同步|验证|执行|回执",
    "fact": r"ASSET|MEDIA|ARCHIVE|KERNEL|SEED|TRUTH|index|config|ledger|真值|资产|归档|快照",
    "noise": r"HEARTBEAT|PING|KEEPALIVE|EMPTY|PLACEHOLDER|TEST|lorem|test123|占位|心跳",
}
BASE_SCORE = {"rule": 88, "experience": 85, "fact": 65, "noise": 12, "poison": 0}


class TruthClassifier:
    """语义+来源判据打标分级；只看语义与来源特征，不按文本长度判价值。"""

    def __init__(self, rules: dict = None):
        self.rules = dict(DEFAULT_RULES)
        if rules:
            self.rules.update(rules)

    def describe(self) -> dict:
        return {"name": "fenlei",
                "role": "真值记录四类打标与 L1–L4 价值分级",
                "stage": "m1",
                "types": ["rule", "experience", "fact", "noise"],
                "grades": ["L1", "L2", "L3", "L4"]}

    def classify(self, blob: str):
        rules = self.rules
        if re.search(rules["noise"], blob, re.I) and not re.search(rules["experience"], blob, re.I):
            return "noise", "命中噪声特征"
        if re.search(rules["rule"], blob, re.I):
            return "rule", "命中规范/公理/协议特征"
        if re.search(rules["experience"], blob, re.I):
            return "experience", "命中动作-结果轨迹特征"
        if re.search(rules["fact"], blob, re.I):
            return "fact", "命中实体/资产/真值特征"
        return "fact", "默认归事实（待复核）"

    @staticmethod
    def grade(score: int) -> str:
        if score >= 80:
            return "L1"
        if score >= 60:
            return "L2"
        if score >= 30:
            return "L3"
        return "L4"

    def score_record(self, e: dict) -> dict:
        tags = " ".join(e.get("tags", []))
        blob = f"{e.get('text', '')} {e.get('path', '')} {tags}"
        t, why = self.classify(blob)
        ok = bad = 0
        if e.get("sha256"):
            ok += 3
        if (e.get("bytes") or 0) > 0:
            ok += 3
        else:
            bad += 5
        if t == "experience":
            ok += 3
        score = max(0, min(100, BASE_SCORE[t] + ok - bad))
        return {"path": e.get("path"), "sha256": e.get("sha256"),
                "type": t, "type_basis": why, "value_score": score,
                "grade": self.grade(score), "bytes": e.get("bytes", 0),
                "tags": e.get("tags", [])}

    def run(self, records: list) -> dict:
        out, type_cnt, grade_cnt = [], collections.Counter(), collections.Counter()
        for e in records:
            rec = self.score_record(e)
            type_cnt[rec["type"]] += 1
            grade_cnt[rec["grade"]] += 1
            out.append(rec)
        summary = {"records": len(out), "by_type": dict(type_cnt),
                   "by_grade": dict(grade_cnt),
                   "method": "语义+来源判据，不按长度判价值"}
        return {"summary": summary, "records": out}


def _load(path: str):
    text = open(path, encoding="utf-8").read()
    if path.endswith(".jsonl"):
        return [json.loads(x) for x in text.splitlines() if x.strip()]
    return json.loads(text)


def main():
    ap = argparse.ArgumentParser(description="真值记录分类与分级")
    ap.add_argument("--input", required=True)
    ap.add_argument("--rules")
    ap.add_argument("--out")
    args = ap.parse_args()

    rules = json.loads(open(args.rules, encoding="utf-8").read()) if args.rules else None
    result = TruthClassifier(rules).run(_load(args.input))
    if args.out:
        json.dump(result, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
