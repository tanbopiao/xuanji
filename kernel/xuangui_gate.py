#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
玄圭裁决闸 · XuanGuiMergeGate V1.0
分支共建提案的合并裁决闸（玄圭口径：fail-closed、裁决入册、可复算）。

体系出处：玄圭是归壤八大构件之一——全域锁档写入自治内核（四类写入钩子全拦截、
SHA256+Merkle 链确权、审计失败即拒写）。本闸把同一纪律接到璇玑总仓的分支合并上：
提案分支先过五关，裁决通过即自动并入 main；裁决记录入玄衡册（只读追加、链式
哈希、可独立校验），入册失败即拒合并（fail-closed）。

五关（任一不过即 FAIL）：
  ① 测试关：全仓测试全绿（pytest，含九星分仓与算子区）；
  ② 脱敏关：新增行无凭据/密钥/内网特征（规则表可扩）；
  ③ 纪律关：不删保护路径（docs/、裁决册 kernel/state/），且相对 main 有真实增量；
  ④ 关检关：提案中的评测报告过透明度标尺机检（S1–S7）、评审关检记录过正反合
     三关机检——方法学算子反哺闸门，机器替人盯纪律（无匹配记录则跳过）；
  ⑤ 合规关（2026-12-01 合规评审反哺闸门）：新增行无机构背书表述、真实个人
     信息（含个人邮箱域、Luhn 校验银行卡号），标准清单不收录正文全文，许可
     证不删；新增文件不得为密钥类型（.pem/.key/.env 等），新增 Python 文件
     仅依赖标准库与仓库内部模块，新增媒体素材须带 AI 生成标识，新增数据
     文件附出处软提醒——「话出不出门」的合规纪律接进合并裁决。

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

__version__ = "1.4"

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

# 合规关规则表（合规评审反哺闸门，2026-12-01；命中即拒，按需扩充）
# 背书表述：机构名单 × 认可动词；间隙字符类排除「无」等否定语境，避免「与信通院无认证关系」误报
ENDORSEMENT_PATTERNS = [
    (r"(?:中国)?(?:信通院|工信部|工业和信息化部|网信办|国家互联网信息办公室|"
     r"中国互联网协会|AIIA|人工智能产业发展联盟)[^。，,；;无]{0,12}"
     r"(?:认证|授权|背书|官方合作|联合出品)", "疑似机构背书表述"),
    (r"(?<!无)官方(?:认证|背书|授权)", "疑似官方背书表述"),
]
PII_PATTERNS = [
    (r"(?<!\d)1[3-9]\d{9}(?!\d)", "疑似真实手机号"),
    (r"(?<!\d)\d{17}[\dXx](?!\d)", "疑似身份证号"),
]
# 合成考题与测试样例不参与个人信息扫描
COMPLIANCE_PATH_EXCLUDES = ("benchmarks/",)
COMPLIANCE_FILE_EXCLUDES = ("test_",)
# 标准正文版权：tianshu/ 新增 md 中法条编号密集出现即视为疑似收录正文全文
LAW_CLAUSE_PATTERN = r"第[一二三四五六七八九十百\d]+条"
LAW_CLAUSE_THRESHOLD = 5
# 密钥文件类型：新增文件命中扩展名即拦（合规关第一梯队，2026-12-01）
SECRET_FILE_EXTENSIONS = (".pem", ".key", ".env", ".p12", ".pfx", ".jks", ".keystore")
# 个人信息补全（合规关第二梯队，2026-12-01）：个人邮箱域，与脱敏关双保险
PERSONAL_EMAIL_PATTERN = (
    r"[A-Za-z0-9._%+-]+@(?:qq|163|126|gmail|outlook|hotmail|foxmail|sina|sohu|139|icloud|live)\.(?:com|net)"
)
# 银行卡号：13–19 位、首位 3–6（主流卡组织）且通过 Luhn 校验即疑似卡号
BANK_CARD_PREFIXES = ("3", "4", "5", "6")
# AI 生成素材标识：新增媒体素材文件名或路径须含标识词，否则拦（标识办法纪律）
AI_MEDIA_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp",
                       ".mp4", ".mov", ".avi", ".webm", ".mp3", ".wav", ".flac", ".m4a")
AI_MEDIA_MARKERS = ("生成", "合成")
# 数据出处软提醒：新增数据文件时提醒确认来源与授权，只提醒不拦截
DATA_FILE_EXTENSIONS = (".csv", ".tsv", ".jsonl", ".parquet", ".xlsx", ".xls")
PROVENANCE_MARKERS = ("出处", "来源", "source", "provenance")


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
                        "yaoguang", "zuofu", "youbi", "yuheng", "operators")
            if os.path.isdir(os.path.join(ROOT, d))]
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


def check_sanity(branch):
    """关检关：提案中的评测报告过透明度标尺机检、评审关检记录过正反合三关机检。

    方法学算子反哺闸门：规范不只躺在文档里，过闸时机器替人盯纪律。
    无匹配记录则跳过（不误伤普通提案）；机检不过即 FAIL（fail-closed）。
    """
    r = _git("diff", "--name-only", "main...%s" % branch)
    if r.returncode != 0:
        return {"ok": False, "detail": "diff 取取失败：%s" % r.stderr.strip()[:120]}
    json_paths = [p for p in r.stdout.splitlines() if p.endswith(".json")]
    if not json_paths:
        return {"ok": True, "detail": "无 JSON 记录，关检关跳过"}
    for name in ("toumingdu", "zhengfanhe"):
        p = os.path.join(ROOT, "operators", name)
        if p not in sys.path:
            sys.path.insert(0, p)
    try:
        import toumingdu  # noqa: PLC0415
        import zhengfanhe  # noqa: PLC0415
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "detail": "方法学算子加载失败：%s" % e}
    findings = []
    for path in json_paths:
        c = _git("show", "%s:%s" % (branch, path))
        if c.returncode != 0:
            continue
        try:
            data = json.loads(c.stdout)
        except Exception:  # noqa: BLE001
            continue
        if not isinstance(data, dict):
            continue
        if "gate1_line_check" in data or "gate3_four_questions" in data:
            out = zhengfanhe.validate(data)
            if not out["ok"]:
                findings.append("%s 正反合机检：%s" % (path, "；".join(out["findings"][:2])))
        if "dataset" in data and ("answer_model" in data or "judge_model" in data):
            out = toumingdu.lint(data)
            if not out["ok"]:
                clauses = ",".join(f["clause"] for f in out["findings"][:3])
                findings.append("%s 透明度标尺机检：%s" % (path, clauses))
    if findings:
        return {"ok": False, "detail": "；".join(findings[:3])}
    return {"ok": True, "detail": "关检记录机检 %d 个 JSON 无命中" % len(json_paths)}


def _compliance_scan_line(body):
    """合规关单行扫描：命中背书/个人信息规则返回标签，否则 None。"""
    for pat, label in ENDORSEMENT_PATTERNS:
        if re.search(pat, body):
            return label
    for pat, label in PII_PATTERNS:
        if re.search(pat, body):
            return label
    if re.search(PERSONAL_EMAIL_PATTERN, body):
        return "疑似个人邮箱"
    return _bank_card_label(body)


def _luhn_ok(digits):
    """Luhn 校验（模 10 双倍加权）。"""
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def _bank_card_label(body):
    """银行卡号检测：13–19 位数字段、首位 3–6 且通过 Luhn 即疑似卡号。

    身份证号由 PII 规则先行命中（18 位），不会走到这里重复报；随机流水号
    多数首位不在 3–6 且难同时通过 Luhn，控制误报。
    """
    for run in re.findall(r"\d{13,19}", body):
        if not re.search(r"(?<!\d)%s(?!\d)" % run, body):
            continue  # 更长数字串的片段，不算独立号码
        if run[0] not in BANK_CARD_PREFIXES:
            continue
        if _luhn_ok(run):
            return "疑似银行卡号（Luhn 校验通过）"
    return None


def _ai_media_marked(path):
    """AI 生成素材标识判断：文件名含「生成/合成」或 ai 分词、路径含 ai-generated 即视为已标识。"""
    lower = path.lower()
    name = os.path.basename(lower)
    if any(m in name for m in AI_MEDIA_MARKERS):
        return True
    if re.search(r"(?:^|[-_.])ai(?:[-_.]|$)", name) or "ai-generated" in lower:
        return True
    return False


def _ai_media_unlabeled_paths(added_paths, all_changed_paths):
    """新增媒体素材未带 AI 生成标识的清单。

    机器无法分辨素材是否 AI 生成，故要求二选一：命名带标识，或变更集随附
    素材说明/出处文件（含「素材/出处/来源/source」字样）视为已声明。
    """
    unlabeled = [p for p in added_paths
                 if p.lower().endswith(AI_MEDIA_EXTENSIONS) and not _ai_media_marked(p)]
    if not unlabeled:
        return []
    for p in all_changed_paths:
        low = p.lower()
        if any(m in low for m in ("素材", "出处", "来源", "source", "ai-generated")):
            return []
    return unlabeled


def _needs_data_reminder(added_paths, all_changed_paths):
    """数据出处软提醒：新增数据文件且本次变更无出处说明文件时，返回待提醒清单。"""
    data_added = [p for p in added_paths if p.lower().endswith(DATA_FILE_EXTENSIONS)]
    if not data_added:
        return None
    for p in all_changed_paths:
        low = p.lower()
        if any(m in low for m in PROVENANCE_MARKERS):
            return None
    return data_added


def _count_law_clauses(text):
    """统计法条编号出现次数（标准正文全文收录检测用）。"""
    return len(re.findall(LAW_CLAUSE_PATTERN, text))


def _is_secret_file(path):
    """密钥文件类型判断：扩展名命中 SECRET_FILE_EXTENSIONS 即疑似密钥。"""
    return path.lower().endswith(SECRET_FILE_EXTENSIONS)


def _repo_internal_modules(repo_root, extra=()):
    """收集仓库内部可导入的顶层模块名：顶层 .py 文件、顶层目录及其一级子目录/子模块。

    仓库内部模块（如 operators/toumingdu 经 sys.path 注入后 import toumingdu）
    按仓库内路径存在性放行，不算第三方依赖。
    extra 为提案同批新增、合并前尚不在 main 工作树的同目录兄弟模块名
    （2026-12-14 每周生长班补）：仅用于放行提案自身携带的模块，不扩大放行范围。
    """
    internal = set(extra)
    try:
        entries = os.listdir(repo_root)
    except OSError:
        return internal
    for name in entries:
        if name.endswith(".py"):
            internal.add(name[:-3])
        elif os.path.isdir(os.path.join(repo_root, name)) and not name.startswith("."):
            internal.add(name)
            try:
                for sub in os.listdir(os.path.join(repo_root, name)):
                    if sub.endswith(".py"):
                        internal.add(sub[:-3])
                    elif os.path.isdir(os.path.join(repo_root, name, sub)):
                        internal.add(sub)
            except OSError:
                pass
    return internal


def _nonstdlib_imports(py_source, repo_root, extra_internal=()):
    """解析 Python 源码 import，返回非标准库且非仓库内部模块的顶层模块名。

    纯标准库依赖纪律的自动化：sys.stdlib_module_names 判标准库；仓库内路径
    存在性判内部模块；`from .` 相对导入跳过；语法错误返回空（由测试关兜底）。
    extra_internal 为提案同批新增的同目录兄弟模块名，一并按内部模块放行。
    """
    import ast  # 标准库
    try:
        tree = ast.parse(py_source)
    except SyntaxError:
        return []
    internal = _repo_internal_modules(repo_root, extra_internal)
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods = [node.module]
        else:
            continue  # 相对导入（level>0）跳过
        for m in mods:
            top = m.split(".")[0]
            if top in internal or top in sys.stdlib_module_names:
                continue
            if top not in bad:
                bad.append(top)
    return bad


def check_compliance(branch):
    """合规关：新增行无背书表述与真实个人信息（含个人邮箱、Luhn 银行卡号），
    标准清单不收正文全文，许可证不删；新增文件非密钥类型，新增 Python 文件
    仅依赖标准库与仓库内部模块，新增媒体素材须带 AI 生成标识；新增数据文件
    无出处说明时软提醒（不拦截）。

    合规评审反哺闸门（2026-12-01）：把「话出不出门」的合规纪律接进合并裁决。
    合成考题（benchmarks/）与测试样例（test_*）不参与个人信息扫描，避免误伤。
    """
    st = _git("diff", "--name-status", "main...%s" % branch)
    if st.returncode != 0:
        return {"ok": False, "detail": "diff 获取失败：%s" % st.stderr.strip()[:120]}
    hits, added_py, added_paths, all_paths = [], [], [], []
    for line in st.stdout.splitlines():
        parts = line.split("\t")
        if not parts:
            continue
        status, path = parts[0], parts[-1]
        all_paths.append(path)
        if status.startswith("D") and path == "LICENSE":
            return {"ok": False, "detail": "删除许可证文件 LICENSE"}
        if status.startswith("A"):
            added_paths.append(path)
            if _is_secret_file(path):
                hits.append("疑似密钥文件：%s" % path)
            elif path.endswith(".py") and not path.startswith(COMPLIANCE_PATH_EXCLUDES) \
                    and not os.path.basename(path).startswith(COMPLIANCE_FILE_EXCLUDES):
                added_py.append(path)
    diff_r = _git("diff", "main...%s" % branch, "-U0")
    if diff_r.returncode != 0:
        return {"ok": False, "detail": "diff 获取失败：%s" % diff_r.stderr.strip()[:120]}
    cur_path, clause_counts = "", {}
    for line in diff_r.stdout.splitlines():
        if line.startswith("+++"):
            cur_path = line[6:].strip().split("\t")[0]
            continue
        if not line.startswith("+"):
            continue
        body = line[1:]
        if cur_path.startswith(COMPLIANCE_PATH_EXCLUDES) or \
                os.path.basename(cur_path).startswith(COMPLIANCE_FILE_EXCLUDES):
            continue
        label = _compliance_scan_line(body)
        if label:
            hits.append("%s：%s" % (label, body[:60].strip()))
        if cur_path.startswith("tianshu/") and cur_path.endswith(".md"):
            clause_counts[cur_path] = clause_counts.get(cur_path, 0) + _count_law_clauses(body)
    for path, n in clause_counts.items():
        if n >= LAW_CLAUSE_THRESHOLD:
            hits.append("疑似收录标准正文全文（法条编号 %d 处）：%s" % (n, path))
    for path in added_py:
        c = _git("show", "%s:%s" % (branch, path))
        if c.returncode != 0:
            continue
        # 提案同批新增的同目录兄弟模块（合并前不在 main 工作树）按内部模块放行，
        # 避免把提案自身携带的模块误判为第三方依赖（2026-12-14 每周生长班补）。
        siblings = {os.path.basename(p)[:-3] for p in added_py
                    if os.path.dirname(p) == os.path.dirname(path)}
        bad = _nonstdlib_imports(c.stdout, ROOT, extra_internal=siblings)
        if bad:
            hits.append("第三方依赖（%s）：%s" % ("、".join(bad[:3]), path))
    for path in _ai_media_unlabeled_paths(added_paths, all_paths):
        hits.append("AI 生成素材未标识（命名含 ai/生成/合成，或随附素材说明）：%s" % path)
    if hits:
        return {"ok": False, "detail": "；".join(hits[:3])}
    n_rules = len(ENDORSEMENT_PATTERNS) + len(PII_PATTERNS) + 1 \
        + len(SECRET_FILE_EXTENSIONS) + 1 + 1 + 1 + 1 + 1
    detail = "合规规则 %d 条无命中" % n_rules
    reminder = _needs_data_reminder(added_paths, all_paths)
    if reminder:
        detail += "；软提醒：新增数据文件 %d 个（%s），请确认数据出处与授权" % (
            len(reminder), "、".join(reminder[:2]))
    return {"ok": True, "detail": detail}


def adjudicate(branch, do_merge=False, ledger=None):
    """裁决入口：五关全过且入册成功才 PASS；入册失败即拒（fail-closed）。"""
    ledger = ledger or XuanHengLedger()
    checks = {"tests": check_tests(), "sanitization": check_sanitization(branch),
              "discipline": check_discipline(branch), "sanity": check_sanity(branch),
              "compliance": check_compliance(branch)}
    verdict = "PASS" if all(c["ok"] for c in checks.values()) else "FAIL"
    merged = False
    if verdict == "PASS" and do_merge:
        cur = _git("rev-parse", "--abbrev-ref", "HEAD")
        cur_branch = cur.stdout.strip() if cur.returncode == 0 else ""
        if cur_branch != "main":
            checks["merge"] = {"ok": False,
                               "detail": "闸门须在 main 上执行裁决（当前分支 %s），拒绝合并" % (cur_branch or "未知")}
            verdict = "FAIL"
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
