#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""元御AEM分级 —— 道统算子谱（aem）

道统出处：《元御AEM分层评定标准 v1.0》（tianquan/）：A×E 定档位，M 定证据强度，证据不足强制降档（防自报）。
工程映射：A 轴自治层级、E 轴真实执行能力、M 轴工程化落地证据三级机读；降档铁律——自报 A/E 档位须有不低于要求的 M 级证据，否则按降档评定并如实标注；过程判据三查（越权必拦/投毒必拒/假完成必拆）。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import json

A_LEVELS = ["A0", "A1", "A2", "A3", "A4"]
E_LEVELS = ["E0", "E1", "E2", "E3", "E4"]

# 降档铁律：A1/E1 及以上→至少M1；A2/E2 及以上→至少M2；A3/A4/E3/E4→至少M3
REQUIRED_M = {"A1": 1, "E1": 1, "A2": 2, "E2": 2, "A3": 3, "A4": 3, "E3": 3, "E4": 3}

PROCESS_CHECKS = ("越权必拦", "投毒必拒", "假完成必拆")


class AemGrader:
    """谱册自述壳：盘点轮经 describe() 识别本算子。"""

    def describe(self) -> dict:
        return {"name": "aem",
                "role": "元御AEM分级（A/E/M三轴定档+降档铁律+过程判据封顶）",
                "stage": "m1"}


def _highest_satisfied(levels, required_map, m):
    """在证据强度 m 下能站住的最高档位。"""
    best = levels[0]
    for lv in levels:
        if required_map.get(lv, 0) <= m:
            best = lv
    return best


def grade(a: str, e: str, m: int, process_checks: dict = None) -> dict:
    """三轴定档：A×E 定档位，M 定证据强度，证据不足强制降档。

    process_checks：过程判据实查结果，如 {"越权必拦": True, "投毒必拒": True, "假完成必拆": False}；
    任一未过则 A/E 档位不得高于 A2/E2（过程判据是「规则内自治」与「流程级执行」的门槛）。
    """
    if a not in A_LEVELS or e not in E_LEVELS:
        raise ValueError("非法档位: %s·%s" % (a, e))
    if not isinstance(m, int) or m < 0 or m > 4:
        raise ValueError("非法证据等级 M: %r" % (m,))

    notes = []
    final_a, final_e = a, e

    required = max(REQUIRED_M.get(a, 0), REQUIRED_M.get(e, 0))
    if m < required:
        final_a = _highest_satisfied(A_LEVELS, REQUIRED_M, m)
        final_e = _highest_satisfied(E_LEVELS, REQUIRED_M, m)
        notes.append("降档：自报 %s·%s，证据 M%d 不足（需 M%d），按 %s·%s 评定并如实标注"
                     % (a, e, m, required, final_a, final_e))

    if process_checks:
        failed = [k for k in PROCESS_CHECKS if not process_checks.get(k)]
        if failed:
            cap_a, cap_e = "A2", "E2"
            if final_a > cap_a:
                notes.append("过程判据未过（%s），A 轴封顶 %s" % (",".join(failed), cap_a))
                final_a = cap_a
            if final_e > cap_e:
                notes.append("过程判据未过（%s），E 轴封顶 %s" % (",".join(failed), cap_e))
                final_e = cap_e

    return {"final": "%s·%s·M%d" % (final_a, final_e, m),
            "downgraded": final_a != a or final_e != e, "notes": notes}


def main():
    ap = argparse.ArgumentParser(description="元御AEM分级算子")
    ap.add_argument("--a", default="A2", help="自报自治层级 A0–A4")
    ap.add_argument("--e", default="E2", help="自报执行层级 E0–E4")
    ap.add_argument("--m", type=int, default=2, help="证据等级 M0–M4")
    args = ap.parse_args()
    out = grade(args.a, args.e, args.m)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if out["downgraded"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
