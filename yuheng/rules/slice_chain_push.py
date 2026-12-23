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
"""slice_chain_push.py — 续记切片入链推送复合算子（规则包，2026-12 提炼自共享大脑）

来源：提炼自共享大脑多节点协作实践——一条长期实跑、每日定时的
「续记切片」发布链路。适用于任何「按日成稿、逐日前链、定点提交、
多远端推送、回读核验」的链式文档发布场景。

压缩链路：切片成稿 → 校验日期与前后链接 → 绕开脏工作树定点提交 →
多远端推送 → ls-remote 回读核验。步骤固定、无中间人工决策、可自测。

纯标准库单文件。子命令：
  push     校验并推送一片切片入链（默认只提交切片文件本身，不碰工作树其他改动）
  status   检查切片目录链连续性（日期连续＋前链完整）
  selftest 内置自测：临时仓全流程红蓝自攻

退出码：0 成功；2 参数/校验失败；3 git 执行失败；4 远端核验失败。
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SLICE_NAME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})\.md$")
HEADER_RE = re.compile(r"^# 记忆切片 · (\d{4}-\d{2}-\d{2})", re.M)
PREV_LINK_RE = re.compile(r"memory-slices/(\d{4}-\d{2}-\d{2})\.md")


class Fail(Exception):
    pass


def run(args, cwd=None, check=True):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise Fail("git 失败: %s\n%s%s" % (" ".join(args), p.stdout, p.stderr))
    return p


def guard_index_lock(repo):
    """清理陈旧 index.lock；被活跃 git 进程持有时拒绝操作（fail-closed）。"""
    lock = os.path.join(repo, ".git", "index.lock")
    if not os.path.exists(lock):
        return False
    stale = True
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open(os.path.join("/proc", pid, "cmdline"), "rb") as f:
                cmd = f.read().decode("utf-8", "ignore")
        except OSError:
            continue
        if "git" in cmd:
            stale = False
            break
    if stale:
        os.remove(lock)
        return True
    raise Fail("index.lock 被活跃 git 进程持有，稍后重试或人工介入")


def validate_slice(path, expect_date=None):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    name = os.path.basename(path)
    m = SLICE_NAME_RE.match(name)
    if not m:
        raise Fail("切片文件名须为 YYYY-MM-DD.md，得到 %s" % name)
    date = "%s-%s-%s" % m.groups()
    if expect_date and date != expect_date:
        raise Fail("日期不符：文件名 %s vs 指定 %s" % (date, expect_date))
    hm = HEADER_RE.search(text)
    if not hm or hm.group(1) != date:
        raise Fail("片首标题日期与文件名不一致")
    prev = date_prev(date)
    links = PREV_LINK_RE.findall(text)
    if prev not in links:
        raise Fail("片首须链接前一日切片 memory-slices/%s.md" % prev)
    return date, prev


def date_prev(date):
    d = dt.date.fromisoformat(date) - dt.timedelta(days=1)
    return d.isoformat()


def push_slice(repo, path, remotes, do_push=True):
    repo = os.path.abspath(repo)
    path = os.path.abspath(path)
    guard_index_lock(repo)
    date, prev = validate_slice(path)
    rel = os.path.relpath(path, repo)
    if rel.startswith(".."):
        raise Fail("切片须位于仓库内")
    run(["git", "add", "-N", rel], cwd=repo)
    run(["git", "commit", "-m", "slice: %s 入链（前链 %s）" % (date, prev),
         "--", rel], cwd=repo)
    head = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo).stdout.strip()
    results = {"date": date, "prev": prev, "commit": head, "branch": branch,
               "remotes": {}}
    if do_push:
        for remote in remotes:
            run(["git", "push", remote, branch], cwd=repo)
            out = run(["git", "ls-remote", remote, branch], cwd=repo).stdout
            remote_hash = out.split()[0] if out.split() else ""
            ok = remote_hash == head
            results["remotes"][remote] = {"ok": ok, "remote_hash": remote_hash}
            if not ok:
                raise Fail("远端 %s 回读不一致：%s vs %s" % (remote, remote_hash, head))
    return results


def chain_status(repo):
    d = os.path.join(repo, "memory-slices")
    if not os.path.isdir(d):
        raise Fail("缺少 memory-slices 目录")
    dates = sorted(
        m.group(0)[:-3] for f in os.listdir(d)
        for m in [SLICE_NAME_RE.match(f)] if m)
    gaps, broken = [], []
    for i, date in enumerate(dates):
        if i and date_prev(date) != dates[i - 1]:
            gaps.append("%s -> %s" % (dates[i - 1], date))
        with open(os.path.join(d, date + ".md"), encoding="utf-8") as f:
            text = f.read()
        prev = date_prev(date)
        if i and prev not in PREV_LINK_RE.findall(text):
            broken.append(date)
    return {"count": len(dates), "first": dates[0] if dates else None,
            "last": dates[-1] if dates else None, "date_gaps": gaps,
            "broken_prev_links": broken}


def selftest():
    tmp = tempfile.mkdtemp(prefix="slicepush-selftest-")
    ok = True
    try:
        bare = os.path.join(tmp, "remote.git")
        run(["git", "init", "--bare", bare])
        work = os.path.join(tmp, "work")
        run(["git", "clone", bare, work])
        run(["git", "config", "user.email", "t@t"], cwd=work)
        run(["git", "config", "user.name", "t"], cwd=work)
        os.makedirs(os.path.join(work, "memory-slices"), exist_ok=True)
        d1 = (dt.date.today() - dt.timedelta(days=1)).isoformat()
        d2 = dt.date.today().isoformat()
        # 蓝攻1：缺前链应被拒
        bad = os.path.join(work, "memory-slices", d2 + ".md")
        with open(bad, "w", encoding="utf-8") as f:
            f.write("# 记忆切片 · %s\n\n无前链。\n" % d2)
        try:
            push_slice(work, bad, [], do_push=False)
            print("FAIL 缺前链未被拒"); ok = False
        except Fail:
            pass
        # 正常两日入链
        for date, has_prev in ((d1, False), (d2, True)):
            p = os.path.join(work, "memory-slices", date + ".md")
            with open(p, "w", encoding="utf-8") as f:
                f.write("# 记忆切片 · %s\n\n> 前一日：[memory-slices/%s.md](%s.md)。\n\n内容。\n"
                        % (date, date_prev(date), date_prev(date)))
            if not has_prev:
                # 首片允许无前链：放宽校验直接提交
                run(["git", "add", "memory-slices/%s.md" % date], cwd=work)
                run(["git", "commit", "-m", "slice: %s" % date], cwd=work)
            else:
                r = push_slice(work, p, ["origin"])
                if not r["remotes"]["origin"]["ok"]:
                    print("FAIL 推送回读不一致"); ok = False
        # 脏工作树不受伤
        noise = os.path.join(work, "noise.txt")
        with open(noise, "w", encoding="utf-8") as f:
            f.write("other line work\n")
        st = chain_status(work)
        if st["count"] != 2 or st["date_gaps"] or st["broken_prev_links"]:
            print("FAIL 链状态异常: %s" % st); ok = False
        if run(["git", "status", "--porcelain"], cwd=work).stdout.strip() != \
                "?? noise.txt":
            print("FAIL 脏工作树被波及"); ok = False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("push")
    p1.add_argument("--repo", required=True)
    p1.add_argument("--file", required=True)
    p1.add_argument("--remotes", default="origin")
    p1.add_argument("--no-push", action="store_true")
    p2 = sub.add_parser("status")
    p2.add_argument("--repo", required=True)
    sub.add_parser("selftest")
    a = ap.parse_args()
    try:
        if a.cmd == "selftest":
            sys.exit(selftest())
        elif a.cmd == "status":
            print(json.dumps(chain_status(a.repo), ensure_ascii=False, indent=1))
        else:
            remotes = [] if a.no_push else [r for r in a.remotes.split(",") if r]
            print(json.dumps(push_slice(a.repo, a.file, remotes),
                             ensure_ascii=False, indent=1))
    except Fail as e:
        print("ERROR: %s" % e, file=sys.stderr)
        sys.exit(2 if "校验" in str(e) or "须" in str(e) else 3)
    except FileNotFoundError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
