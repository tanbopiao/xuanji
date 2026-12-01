#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""稳态评分 —— 道统算子谱（pingfen）

道统出处：四维称衡，分数立见。
工程映射：对提炼出的真值草稿按自洽/溯源/可复用/冲突洁净四维加权百分制评分；
          纯本地启发式，不访问远端。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json
import re
from typing import Any, Dict, List

DEFAULT_WEIGHTS = {"自洽": 0.35, "溯源": 0.25, "可复用": 0.25, "冲突洁净": 0.15}
_ACTION_VERB = re.compile(r"(应该|必须|要|建议|排查|使用|不要|禁止|校验|同步)")


class SteadyScorer:
    """四维加权百分制评分；只读，不修改草稿。"""

    def __init__(self, weights: Dict[str, float] = None):
        self.weights = dict(weights or DEFAULT_WEIGHTS)

    def describe(self) -> dict:
        return {
            "name": "pingfen",
            "role": "自洽/溯源/可复用/冲突洁净四维加权百分制评分",
            "stage": "m1",
            "dimensions": list(self.weights.keys()),
        }

    def score(self, draft: Dict[str, Any], existing_titles: List[str] = None) -> Dict[str, Any]:
        existing = existing_titles or []
        conclusion = draft.get("conclusion", "") or ""
        evidence = draft.get("evidence", "") or ""
        boundary = draft.get("boundary", "") or ""
        title = draft.get("title", "") or ""

        self_consistent = 80 if conclusion and evidence else 50
        trace = 90 if evidence else 40
        reusable = 85 if boundary and _ACTION_VERB.search(conclusion) else 45
        conflict = 90 if not any(title[:10] in t or t[:10] in title for t in existing) else 30

        breakdown = {"自洽": self_consistent, "溯源": trace, "可复用": reusable, "冲突洁净": conflict}
        total = round(sum(breakdown[k] * self.weights[k] for k in self.weights), 1)
        return {"score_total": total, "score_breakdown": breakdown}


def main():
    ap = argparse.ArgumentParser(description="稳态评分")
    ap.add_argument("--draft", required=True, help="草稿 JSON 文件")
    ap.add_argument("--existing", default=None, help="既有标题 JSON 文件（可选）")
    args = ap.parse_args()

    draft = json.loads(open(args.draft, encoding="utf-8").read())
    existing = json.loads(open(args.existing, encoding="utf-8").read()) if args.existing else []
    print(json.dumps(SteadyScorer().score(draft, existing), ensure_ascii=False))


if __name__ == "__main__":
    main()
