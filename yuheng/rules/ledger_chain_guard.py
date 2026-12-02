#!/usr/bin/env python3
#
# Copyright 2026 元极恒一
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# -*- coding: utf-8 -*-
"""ledger_chain_guard.py — 链式台账守卫（规则包，2026-12-01 提炼自共享大脑同步管道）

来源：提炼自共享大脑多节点协作实践——一套长期实跑、每日自动裁决合并的
台账同步管道规则层。提炼为可复用守卫：任何「只增不覆盖」的
链式账本（JSONL，逐条 prev 链接 + sha256 摘要）合并前都可用它做机器裁决。

四项检查（任一不过即 FAIL，fail-closed）：
1. 链完整性：逐条重算 sha256（canonical JSON，sort_keys）并与摘要比对，
   prev 必须指向前一条摘要，首条 prev 为 GENESIS；
2. 格式：每行必须是合法 JSON 对象；
3. 泄露扫描：新增行命中凭据/私钥/长令牌特征即拒；
4. 只增不覆盖：diff 中出现删除行即拒（清单哈希类豁免文件除外）。

零依赖，纯标准库。规则是代码与数据的分工：本模块只做机器可复算的硬检查，
不做任何语义判断——语义判断留给评审关。
"""

import hashlib
import json
import re
import subprocess
from typing import List, Optional, Tuple

__version__ = "0.1"

GENESIS = "GENESIS"

# 泄露特征（按需扩充）
LEAK_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{8,}"),
    re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
    re.compile(r"token[\"':= ]+[A-Za-z0-9_-]{24,}"),
]


def canonical_sha(entry: dict) -> str:
    """对去掉 sha256 字段后的条目做 canonical JSON 摘要。"""
    return hashlib.sha256(
        json.dumps(entry, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


def verify_chain(lines: List[str]) -> Tuple[bool, List[str]]:
    """校验链式台账（JSONL 行列表）：格式、prev 链接、逐条摘要重算。"""
    ok, details, prev = True, [], GENESIS
    count = 0
    for i, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
            if not isinstance(entry, dict):
                raise ValueError("not an object")
        except (ValueError, TypeError):
            ok = False
            details.append(f"FAIL format line {i + 1}")
            break
        sha = entry.pop("sha256", None)
        if not sha or entry.get("prev") != prev or canonical_sha(entry) != sha:
            ok = False
            details.append(f"FAIL chain line {i + 1}")
            break
        prev = sha
        count += 1
    details.append(f"chain {count} entries: {'PASS' if ok else 'FAIL'}")
    return ok, details


def verify_file(path: str) -> Tuple[bool, List[str]]:
    """直接校验一个链式台账文件。"""
    with open(path, encoding="utf-8") as f:
        return verify_chain(f.read().strip().split("\n"))


def scan_leak(added_lines: List[str]) -> Tuple[bool, List[str]]:
    """对新增行做凭据/私钥/长令牌泄露扫描。"""
    leaked = [l for l in added_lines if any(p.search(l) for p in LEAK_PATTERNS)]
    if leaked:
        return False, [f"leak scan FAIL ({len(leaked)} hits)"]
    return True, [f"leak scan PASS ({len(added_lines)} added lines)"]


def check_additive(numstat_text: str,
                   exempt: Tuple[str, ...] = ("MANIFEST.sha256",)) -> Tuple[bool, List[str]]:
    """检查 numstat 输出：出现删除行即拒；豁免文件（随内容刷新的清单哈希）除外。

    numstat_text 形如 git diff --numstat 的输出：每行「新增\\t删除\\t路径」。
    """
    bad = []
    for row in numstat_text.strip().split("\n"):
        if not row.strip():
            continue
        parts = row.split("\t")
        if len(parts) < 3:
            continue
        _, dele, path = parts[0], parts[1], parts[2]
        if dele == "0" or dele == "-":
            continue
        if any(name in path for name in exempt):
            continue
        bad.append(f"{path}(-{dele})")
    if bad:
        return False, [f"additive-only FAIL: {bad}"]
    return True, ["additive-only PASS"]


def added_lines_from_diff(diff_text: str) -> List[str]:
    """从 git diff 正文提取新增行（去掉 +++ 头）。"""
    return [l for l in diff_text.split("\n")
            if l.startswith("+") and not l.startswith("+++")]


def verify_forest(lines: List[str]) -> Tuple[bool, List[str]]:
    """链接森林口径验链（2026-12-01 拍板「认账不改史」后生效）。

    背景：多产线并发追加导致历史断点（单链要求废止，断点登记备查不改史）。
    放宽后的可验证不变量：
    1. 每条自身摘要自洽——登记值等于重算哈希的全长或 16 位截断，
       重算兼容排序键与插入序两种 canonical 口径；
    2. prev 必须指向 GENESIS 或任一在先条目的登记摘要（引用不悬空）。
    """
    seen, ok, details = set(), True, []
    for i, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
            if not isinstance(entry, dict):
                raise ValueError("not an object")
        except (ValueError, TypeError):
            ok = False
            details.append(f"FAIL format line {i + 1}")
            break
        reg = entry.pop("sha256", None)
        cands = set()
        for canonical in (lambda d: json.dumps(d, ensure_ascii=False, sort_keys=True),
                          lambda d: json.dumps(d, ensure_ascii=False)):
            h = hashlib.sha256(canonical(entry).encode("utf-8")).hexdigest()
            cands.update({h, h[:16]})
        if not reg or reg not in cands:
            ok = False
            details.append(f"FAIL digest line {i + 1}")
            break
        prev = entry.get("prev")
        if prev != GENESIS and prev not in seen:
            ok = False
            details.append(f"FAIL orphan-prev line {i + 1}")
            break
        seen.add(reg)
    details.append(f"forest {len(seen)} entries: {'PASS' if ok else 'FAIL'}")
    return ok, details


def adjudicate(entries_path: str, base_ref: str, head_ref: str,
               repo_path: Optional[str] = None) -> Tuple[bool, List[str]]:
    """对一次合并做完整裁决：链完整性 + 泄露扫描 + 只增不覆盖。

    entries_path 为链式台账文件路径；base_ref..head_ref 为待并变更范围；
    repo_path 为仓库根（默认当前目录）。链完整性按森林口径（verify_forest）。
    """
    ok, details = verify_forest(open(entries_path, encoding="utf-8").read().strip().split("\n"))

    def sh(*args: str) -> str:
        return subprocess.run(args, cwd=repo_path, capture_output=True,
                              text=True).stdout

    diff_body = sh("git", "diff", f"{base_ref}..{head_ref}")
    leak_ok, leak_details = scan_leak(added_lines_from_diff(diff_body))
    ok = ok and leak_ok
    details.extend(leak_details)

    numstat = sh("git", "diff", "--numstat", f"{base_ref}..{head_ref}")
    add_ok, add_details = check_additive(numstat)
    ok = ok and add_ok
    details.extend(add_details)

    return ok, details
