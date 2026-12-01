#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""红线熔断 —— 道统算子谱（rongduan）

道统出处：红线在前，越界即止。
工程映射：对一次请求执行权限、配额、资产保护、单源真值四类硬校验，
          任一命中即判 reject，不进入后续通路；纯本地只读校验。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json
from typing import Any, Dict, List


class RedlineGuard:
    """四类红线硬校验；只读，不修改请求或状态。"""

    DEFAULT_CHECKS = ("permission", "quota", "asset_protect", "single_source")

    def __init__(self, checks=None, quota_margin: float = 0.3):
        self.checks = tuple(checks or self.DEFAULT_CHECKS)
        self.quota_margin = quota_margin

    def describe(self) -> dict:
        return {
            "name": "rongduan",
            "role": "权限/配额/资产保护/单源真值四类红线硬校验，命中即拒",
            "stage": "m2",
            "checks": list(self.checks),
        }

    def check(self, request: Dict[str, Any], state: Dict[str, Any]) -> Dict[str, Any]:
        violations: List[Dict[str, str]] = []

        if "permission" in self.checks and not request.get("principal"):
            violations.append({"check": "permission", "reason": "请求缺少 principal 字段"})

        if "quota" in self.checks:
            quota = state.get("quota", {}) or {}
            used, limit = quota.get("api_calls", 0), quota.get("limit", 0)
            if limit and used / limit > (1 - self.quota_margin):
                violations.append({"check": "quota", "reason": "配额用量超出安全余量"})

        if "asset_protect" in self.checks:
            locked = set(state.get("locked_files", []) or [])
            target = (request.get("params") or {}).get("target", "")
            if any(target == l or target.startswith(l + "/") for l in locked):
                violations.append({"check": "asset_protect", "reason": "目标处于只读锁档"})

        if "single_source" in self.checks and not state.get("ledger_hash"):
            violations.append({"check": "single_source", "reason": "缺少 ledger_hash，无法校验单源真值"})

        return {
            "verdict": "reject" if violations else "pass",
            "violations": violations,
        }


def main():
    ap = argparse.ArgumentParser(description="红线熔断校验")
    ap.add_argument("--request", required=True, help="请求 JSON 文件")
    ap.add_argument("--state", required=True, help="状态 JSON 文件")
    args = ap.parse_args()

    request = json.loads(open(args.request, encoding="utf-8").read())
    state = json.loads(open(args.state, encoding="utf-8").read())
    result = RedlineGuard().check(request, state)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
