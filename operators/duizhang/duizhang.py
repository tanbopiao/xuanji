#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清单对账 —— 道统算子谱（duizhang）

道统出处：账实相核，漂移立见。
工程映射：基线清单 ↔ 现扫文件对账，识别 新增/删除/变更；纯本地只读，不上报远端。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import hashlib
import json
import os
import time

DEFAULT_SKIP = {".git", "__pycache__"}


def sha256_file(p: str):
    h = hashlib.sha256()
    try:
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


class ManifestReconciler:
    """基线清单与当前目录扫描结果对账；只读，不修改任何文件。"""

    def __init__(self, root: str = ".", skip_dirs=None):
        self.root = root
        self.skip_dirs = set(skip_dirs or DEFAULT_SKIP)

    def describe(self) -> dict:
        return {"name": "duizhang",
                "role": "基线清单与现扫文件对账（新增/删除/变更）",
                "stage": "m2",
                "statuses": ["CONVERGED", "DRIFT"]}

    def scan(self, dirs=None) -> dict:
        assets = {}
        for d in dirs or ["."]:
            base = os.path.join(self.root, d)
            if not os.path.isdir(base):
                continue
            for dp, dn, fn in os.walk(base):
                dn[:] = [x for x in dn if x not in self.skip_dirs]
                for f in fn:
                    if f.endswith(".pyc"):
                        continue
                    p = os.path.join(dp, f)
                    rel = os.path.relpath(p, self.root)
                    h = sha256_file(p)
                    if h:
                        assets[rel] = h
        return assets

    def reconcile(self, baseline: dict, dirs=None) -> dict:
        current = self.scan(dirs)
        added = sorted(r for r in current if r not in baseline)
        removed = sorted(r for r in baseline if r not in current)
        changed = sorted(r for r in baseline
                         if r in current and baseline[r].get("sha") != current[r])
        drift = len(added) + len(removed) + len(changed)
        return {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "baseline_total": len(baseline),
            "current_total": len(current),
            "drift": drift,
            "added": added, "removed": removed, "changed": changed,
            "status": "CONVERGED" if drift == 0 else "DRIFT",
        }


def main():
    ap = argparse.ArgumentParser(description="清单对账")
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--dirs", nargs="*")
    ap.add_argument("--skip-dirs", nargs="*", default=list(DEFAULT_SKIP))
    ap.add_argument("--out")
    args = ap.parse_args()

    if not os.path.exists(args.baseline):
        print("基线清单缺失")
        return 2

    baseline_doc = json.load(open(args.baseline, encoding="utf-8"))
    report = ManifestReconciler(args.root, set(args.skip_dirs)).reconcile(
        baseline_doc.get("assets", {}), args.dirs)

    print("复核[%s] baseline=%d cur=%d drift=%d status=%s" % (
        report["ts"], report["baseline_total"], report["current_total"],
        report["drift"], report["status"]))
    for key in ("added", "removed", "changed"):
        if report[key]:
            print("  %s: %s" % (key, report[key]))
    if args.out:
        json.dump(report, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return 0 if report["status"] == "CONVERGED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
