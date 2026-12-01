#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""漂移度量 —— 道统算子谱（piaoyi）

道统出处：察变于微，度量须合公理。
工程映射：概念漂移度量与度量公理校验——余弦不相似度（旧口径）对照欧氏弦距
          （新口径），逐条验证非负性、对称性、三角不等式。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import itertools
import json
import math
import sys


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cos(a, b):
    na = math.sqrt(dot(a, a))
    nb = math.sqrt(dot(b, b))
    if na == 0 or nb == 0:
        return 0.0
    return dot(a, b) / (na * nb)


def d_old(a, b):
    return 100.0 * (1.0 - cos(a, b))


def d_new(a, b):
    sq = dot(a, a) + dot(b, b) - 2.0 * dot(a, b)
    return 100.0 * math.sqrt(max(0.0, sq))


class DriftMetric:
    """两种距离口径对照 + 度量公理抽样校验；不绑定任何本地嵌入模型。"""

    def __init__(self, triples: int = 4000):
        self.triples = triples

    def describe(self) -> dict:
        return {"name": "piaoyi",
                "role": "概念漂移度量与度量公理校验（余弦不相似度 vs 欧氏弦距）",
                "stage": "m2",
                "axioms": ["非负性", "对称性", "三角不等式"]}

    def measure(self, vecs: dict) -> dict:
        keys = sorted(vecs)
        if len(keys) < 3:
            return {"ok": False, "error": "样本不足（至少 3 个向量）"}

        neg_old = neg_new = asym_old = asym_new = 0
        for a, b in itertools.combinations(keys, 2):
            if d_old(vecs[a], vecs[b]) < 0:
                neg_old += 1
            if d_new(vecs[a], vecs[b]) < 0:
                neg_new += 1
            if abs(d_old(vecs[a], vecs[b]) - d_old(vecs[b], vecs[a])) > 1e-9:
                asym_old += 1
            if abs(d_new(vecs[a], vecs[b]) - d_new(vecs[b], vecs[a])) > 1e-9:
                asym_new += 1

        triples = list(itertools.combinations(keys, 3))[: self.triples]
        tri_old_bad = tri_new_bad = 0
        worst = None
        for a, b, c in triples:
            ac_o, ab_o, bc_o = d_old(vecs[a], vecs[c]), d_old(vecs[a], vecs[b]), d_old(vecs[b], vecs[c])
            ac_n, ab_n, bc_n = d_new(vecs[a], vecs[c]), d_new(vecs[a], vecs[b]), d_new(vecs[b], vecs[c])
            if ac_o > ab_o + bc_o + 1e-9:
                tri_old_bad += 1
                gap = ac_o - (ab_o + bc_o)
                if worst is None or gap > worst[0]:
                    worst = (gap, a, b, c)
            if ac_n > ab_n + bc_n + 1e-9:
                tri_new_bad += 1

        verdict = ("旧口径不满足三角不等式，不可用于链式巡检；新口径通过公理校验"
                   if tri_new_bad == 0 and tri_old_bad > 0 else "对照结论见数值")
        return {
            "ok": True,
            "sample_vectors": len(keys),
            "metrics": {"old": "100*(1-cos) 余弦不相似度",
                        "new": "100*sqrt(<x,x>+<y,y>-2<x,y>) 欧氏弦距"},
            "properties": {
                "non_negative": {"old_violations": neg_old, "new_violations": neg_new},
                "symmetry": {"old_violations": asym_old, "new_violations": asym_new},
                "triangle_inequality": {"tested_triples": len(triples),
                                        "old_violations": tri_old_bad,
                                        "new_violations": tri_new_bad},
                "worst_old_case": ({"gap": round(worst[0], 2), "a": worst[1],
                                    "b": worst[2], "c": worst[3]} if worst else None),
            },
            "verdict": verdict,
        }


def main():
    ap = argparse.ArgumentParser(description="漂移度量对照与公理校验")
    ap.add_argument("--vectors", required=True)
    ap.add_argument("--triples", type=int, default=4000)
    ap.add_argument("--out")
    args = ap.parse_args()

    vecs = json.load(open(args.vectors, encoding="utf-8"))["items"]
    report = DriftMetric(args.triples).measure(vecs)
    if args.out:
        json.dump(report, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("ok") else 2


if __name__ == "__main__":
    sys.exit(main())
