#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""索引一致 —— 道统算子谱（yizhi）

道统出处：契约与索引同纹，悬挂即断。
工程映射：拓扑契约 ↔ 算子索引一致性只读校验：集合一致、无悬挂标签、
          权限枚举合法且与契约一致、路由覆盖率统计。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json
import sys

VALID_PERM = {"internal", "readonly"}


class IndexConsistency:
    """契约↔索引只读校验；不修改契约与索引。"""

    def __init__(self, valid_perm=None):
        self.valid_perm = set(valid_perm or VALID_PERM)

    def describe(self) -> dict:
        return {"name": "yizhi",
                "role": "拓扑契约与算子索引一致性校验",
                "stage": "m2",
                "checks": ["集合一致", "悬挂标签", "权限枚举", "路由覆盖率"]}

    def check(self, topo: dict, index: dict) -> dict:
        topo_ops = {}
        for layer in topo["layers"]:
            for o in layer["operators"]:
                topo_ops[o["op_id"]] = o
        idx_ops = {o["op_id"]: o for o in index["operators"]}

        issues = []
        only_topo = sorted(set(topo_ops) - set(idx_ops))
        only_idx = sorted(set(idx_ops) - set(topo_ops))
        if only_topo:
            issues.append("索引缺失算子: %s" % only_topo)
        if only_idx:
            issues.append("索引多余算子: %s" % only_idx)

        valid_ids = set(idx_ops)
        dangling = {tag: [x for x in ids if x not in valid_ids]
                    for tag, ids in index.get("by_tag", {}).items()}
        dangling = {k: v for k, v in dangling.items() if v}
        if dangling:
            issues.append("悬挂标签(回指无效): %s" % dangling)

        tag_cover = set()
        for o in index["operators"]:
            if not o["tags"]:
                issues.append("算子 %s 标签为空" % o["op_id"])
            tag_cover.update(o["tags"])
        missing = tag_cover - set(index.get("by_tag", {}))
        if missing:
            issues.append("算子标签未进 by_tag: %s" % sorted(missing))

        perm_issue = []
        for o in index["operators"]:
            for p in o["permissions"]:
                if p not in self.valid_perm:
                    perm_issue.append((o["op_id"], p))
            t = topo_ops.get(o["op_id"])
            if t and o["permissions"] != t["permissions"]:
                perm_issue.append((o["op_id"], "与契约不一致"))
        if perm_issue:
            issues.append("权限异常: %s" % perm_issue)

        n = len(index["operators"])
        coverage = {
            "operators": n,
            "layer_routed": sum(1 for o in index["operators"] if o.get("layer") is not None),
            "permission_routed": sum(1 for o in index["operators"] if o["permissions"]),
            "tag_routed": sum(1 for o in index["operators"] if o["tags"]),
            "tag_fields": len(index.get("by_tag", {})),
        }
        return {"verdict": "PASS" if not issues else "FAIL",
                "issues": issues, "coverage": coverage}


def main():
    ap = argparse.ArgumentParser(description="算子索引路由一致性校验")
    ap.add_argument("--topology", required=True)
    ap.add_argument("--index", required=True)
    args = ap.parse_args()

    topo = json.load(open(args.topology, encoding="utf-8"))
    idx = json.load(open(args.index, encoding="utf-8"))
    result = IndexConsistency().check(topo, idx)
    print("判定: %s" % result["verdict"])
    print("覆盖率: %s" % json.dumps(result["coverage"], ensure_ascii=False))
    for i in result["issues"]:
        print("  - " + i)
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
