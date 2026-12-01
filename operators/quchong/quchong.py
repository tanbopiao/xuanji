#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""去重分桶 —— 道统算子谱（quchong）

道统出处：拣重存新，不使两笔同痕。
工程映射：种子真值流水线前置去重——按 SHA256 指纹把候选记录分入
          reject / av_local_only / dup_existing / fresh_image 四桶。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

DEFAULT_REJECT = r"test-closure|tts-test|legacy-root|/probe/|/_attic/|debug|/tmp-tool-results|/_shots/|site-backup"
DEFAULT_AV = {"mp4", "mp3", "wav", "mov", "avi", "m4a", "flac"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class DedupBucketer:
    """哈希指纹去重分桶：只读比对，不复制、不移动任何文件。"""

    def __init__(self, reject_regex: str = DEFAULT_REJECT, av_ext=None):
        self.reject = re.compile(reject_regex, re.I)
        self.av = {x.strip().lower() for x in (av_ext or DEFAULT_AV) if x.strip()}

    def describe(self) -> dict:
        return {"name": "quchong",
                "role": "哈希指纹去重分桶（流水线前置去重）",
                "stage": "m1",
                "buckets": ["reject", "av_local_only", "dup_existing", "fresh_image"]}

    def bucket(self, candidates: list, existing: list = None) -> dict:
        existing_set = set()
        for r in existing or []:
            if r.get("sha256"):
                existing_set.add(r["sha256"])

        buckets = {k: [] for k in ("reject", "av_local_only", "dup_existing", "fresh_image")}
        for r in candidates:
            path = r.get("path", "")
            ext = (r.get("ext") or Path(path).suffix.lstrip(".")).lower()
            if self.reject.search(path):
                buckets["reject"].append(r)
            elif ext in self.av:
                buckets["av_local_only"].append(r)
            elif r.get("sha256") and r["sha256"] in existing_set:
                buckets["dup_existing"].append(r)
            else:
                buckets["fresh_image"].append(r)

        summary = {k: {"count": len(v),
                       "bytes": sum(x.get("bytes", 0) for x in v)}
                   for k, v in buckets.items()}
        return {"summary": summary,
                "buckets": {k: [{"path": x.get("path"), "bytes": x.get("bytes", 0),
                                 "ext": x.get("ext"), "sha256": x.get("sha256")}
                                 for x in v] for k, v in buckets.items()}}


def _load_records(path: str):
    p = Path(path)
    if p.suffix.lower() == ".jsonl":
        return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description="哈希去重与分桶")
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--existing")
    ap.add_argument("--reject-regex", default=DEFAULT_REJECT)
    ap.add_argument("--av-ext", default=",".join(sorted(DEFAULT_AV)))
    ap.add_argument("--out")
    args = ap.parse_args()

    bucketer = DedupBucketer(args.reject_regex, args.av_ext.split(","))
    existing = _load_records(args.existing) if args.existing else None
    result = bucketer.bucket(_load_records(args.candidates), existing)

    if args.out:
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
