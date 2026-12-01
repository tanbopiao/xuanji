#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""置信分流 —— 道统算子谱（fenliu）

道统出处：量情分路，高危不省。
工程映射：高危任务类型强制全量推演；其余按置信度分流到
          cache / hotpath / full 三通路；纯本地无状态判定。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json
from typing import Any, Dict, List


class ConfidenceRouter:
    """按任务类型与置信度选择处理通路；只读判定。"""

    DEFAULT_DANGER = ("lock", "unlock", "delete", "migrate", "schema_change", "privilege_escalation")

    def __init__(self, danger_types: List[str] = None,
                 high_threshold: float = 0.85, medium_threshold: float = 0.5):
        self.danger = set(danger_types or self.DEFAULT_DANGER)
        self.high = high_threshold
        self.medium = medium_threshold

    def describe(self) -> dict:
        return {
            "name": "fenliu",
            "role": "高危任务强制全量；按置信度分流 cache/hotpath/full",
            "stage": "m2",
            "routes": ["cache", "hotpath", "full", "danger_force_full"],
        }

    def route(self, request: Dict[str, Any]) -> str:
        task_type = request.get("task_type", "")
        confidence = float(request.get("confidence", 0) or 0)
        if task_type in self.danger:
            return "danger_force_full"
        if confidence >= self.high:
            return "cache"
        if confidence >= self.medium:
            return "hotpath"
        return "full"


def main():
    ap = argparse.ArgumentParser(description="置信分流")
    ap.add_argument("--request", required=True, help="请求 JSON 文件")
    args = ap.parse_args()
    request = json.loads(open(args.request, encoding="utf-8").read())
    print(json.dumps({"route": ConfidenceRouter().route(request)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
