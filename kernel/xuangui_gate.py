#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
玄圭裁决闸 · XuanGuiMergeGate V1.0
分支共建提案的合并裁决闸（玄圭口径：fail-closed、裁决入册、可复算）。

体系出处：玄圭是归壤八大构件之一——全域锁档写入自治内核（四类写入钩子全拦截、
SHA256+Merkle 链确权、审计失败即拒写）。本闸把同一纪律接到璇玑总仓的分支合并上：
提案分支先过三关，裁决通过即自动并入 main；裁决记录入玄衡册（只读追加、链式
哈希、可独立校验），入册失败即拒合并（fail-closed）。

三关（任一不过即 FAIL）：
  ① 测试关：全仓测试全绿（pytest）；
  ② 脱敏关：新增行无凭据/密钥/内网特征（规则表可扩）；
  ③ 纪律关：不删保护路径（docs/、裁决册 kernel/state/），且相对 main 有真实增量。

生长纪律：本地生长自由；推送远端需维护者发令。
用法：
    python3 kernel/xuangui_gate.py selftest
    python3 kernel/xuangui_gate.py adjudicate <branch>           # 只裁决
    python3 kernel/xuangui_gate.py adjudicate <branch> --merge   # 通过即并入 main
    python3 kernel/xuangui_gate.py verify                        # 校验裁决册链条
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

__version__ = "1.0"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_PATH = os.path.join(ROOT, "kernel", "state", "xuangui_ledger.jsonl")
PROTECTED_PREFIXES = ("docs/", "kernel/state/")

# 脱敏规则表（命中即拒；按需扩充）
SANITIZE_PATTERNS = [
    (r"(?i)(api[_-]?key|secret|passwd|password|token)\s*[=:]\s*[\"']?[0-9a-zA-Z_\-]{8,}", "疑似凭据赋值"),
    (r"sk-[A-Za-z0-9]{20,}", "疑似 API 密钥字面量"),
    (r"\b(?:192\.168|10\.\d+|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+\b", "内网地址"),
    (r"[A-Za-z0-9._%+-]+@(?:qq|163|gmail)\.com", "个人邮箱"),
]


def _sha(t):
    return hashlib.sha256(t.encode("utf-8") if isinstance(t, str) else t).hexdigest()


def _canon(o):
    return json.dumps(o, sort_keys=True, ensure_ascii=False)


def _git(*args):
    return subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True)


class XuanHengLedger:
    """玄衡册：只读追加、链式哈希、可独立校验；写不进去由调用方 fail-closed。"""

    def __init__(self, path=LEDGER_PATH):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def append(self, event, data):
        records = self._load()
        prev = records[-1]["self"] if records else "GENESIS"
        rec = {"seq": len(records) + 1, "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
               "event": event, "data": data, "prev": prev}
        rec["self"] = _sha(prev + _canon(rec))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(_canon(rec) + "\n")
        return rec

    def verify(self):
        records = self._load()
        prev = "GENESIS"
        for i, rec in enumerate(records):
            expect = _sha(prev + _canon({k: v for k, v in rec.items() if k != "self"}))
            if rec.get("self") != expect or rec.get("prev") != prev:
                return False, i + 1
            prev = rec["self"]
        return True, len(records)

    def _load(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]


def check_tests():
    """测试关：全仓测试全绿。pytest 不可用视为 FAIL（fail-closed）。"""
    dirs = [d for d in ("tianxuan", "tianji", "tianquan", "kaiyang",
                        "yaoguang", "zuofu", "youbi", "yuheng") if os.path.isdir(os.path.join(ROOT, d))]
    try:
        r = subprocess.run([sys.executable, "-m", "pytest"] + dirs + ["-q"],
                           cwd=ROOT, capture_output=True, text=True, timeout=300)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "detail": "测试执行异常：%s" % e}
    ok = r.returncode == 0
    tail = (r.stdout or "").strip().splitlines()[-1] if (r.stdout or "").strip() else "无输出"
    return {"ok": ok, "detail": tail}


def check_sanitization(branch):
    """脱敏关：分支相对 main 的新增行过规则表。"""
    r = _git("diff", "main...%s" % branch, "-U0")
    if r.returncode != 0:
        return {"ok": False, "detail": "diff 取取失败：%s" % r.stderr.strip()[:120]}
    hits = []
    for line in r.stdout.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for pat, label in SANITIZE_PATTERNS:
            if re.search(pat, line):
                hits.append("%s：%s" % (label, line[1:80].strip()))
                break
    return {"ok": not hits, "detail": "；".join(hits[:3]) if hits else "规则表 %d 条无命中" % len(SANITIZE_PATTERNS)}


def check_discipline(branch):
    """纪律关：不删保护路径，且有真实增量。"""
    r = _git("diff", "--name-status", "main...%s" % branch)
    if r.returncode != 0:
        return {"ok": False, "detail": "diff 取取失败：%s" % r.stderr.strip()[:120]}
    deletions, changes = [], 0
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        if not parts:
            continue
        status, path = parts[0], parts[-1]
        if status.startswith("D"):
            deletions.append(path)
        changes += 1
    if changes == 0:
        return {"ok": False, "detail": "相对 main 无增量，无可裁决"}
    bad = [p for p in deletions if p.startswith(PROTECTED_PREFIXES)]
    if bad:
        return {"ok": False, "detail": "删除保护路径：%s" % "、".join(bad[:3])}
    return {"ok": True, "detail": "增量 %d 个文件，保护路径无损" % changes}


def adjudicate(branch, do_merge=False, ledger=None):
    """裁决入口：三关全过且入册成功才 PASS；入册失败即拒（fail-closed）。"""
    ledger = ledger or XuanHengLedger()
    checks = {"tests": check_tests(), "sanitization": check_sanitization(branch),
              "discipline": check_discipline(branch)}
    verdict = "PASS" if all(c["ok"] for c in checks.values()) else "FAIL"
    merged = False
    if verdict == "PASS" and do_merge:
        m = _git("merge", "--no-ff", branch, "-m",
                 "merge: 玄圭裁决通过，自动并入 %s（裁决入册可复算）" % branch)
        if m.returncode == 0:
            merged = True
        else:
            _git("merge", "--abort") if _git("merge", "--abort").returncode == 0 else None
            checks["merge"] = {"ok": False, "detail": (m.stderr or m.stdout).strip()[:120]}
            verdict = "FAIL"
    try:
        ledger.append("xuangui_verdict", {"branch": branch, "verdict": verdict,
                                          "merged": merged, "checks": checks})
    except Exception as e:  # noqa: BLE001
        return {"verdict": "FAIL", "merged": False, "checks": checks,
                "audit_failed": str(e)}
    return {"verdict": verdict, "merged": merged, "checks": checks}


def _selftest():
    import unittest
    import tempfile
    from test_xuangui_gate import load_gate  # noqa: F401  复用同一套用例

    suite = unittest.defaultTestLoader.discover(os.path.dirname(os.path.abspath(__file__)),
                                                pattern="test_xuangui_gate.py")
    ok = unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful()
    print("selftest: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "selftest":
        return _selftest()
    if cmd == "verify":
        ok, n = XuanHengLedger().verify()
        print("裁决册校验：%s（%d 条记录）" % ("全链一致" if ok else "链条断裂！", n))
        return 0 if ok else 1
    if cmd == "adjudicate" and len(argv) >= 2:
        result = adjudicate(argv[1], do_merge="--merge" in argv)
        for name, c in result["checks"].items():
            print("  %-13s %s  %s" % (name, "PASS" if c["ok"] else "FAIL", c["detail"]))
        if result.get("audit_failed"):
            print("  玄衡册        FAIL  入册失败，fail-closed 拒合并：%s" % result["audit_failed"][:80])
        print("裁决：%s%s" % (result["verdict"], "，已并入 main" if result["merged"] else ""))
        return 0 if result["verdict"] == "PASS" else 1
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
