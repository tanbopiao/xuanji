#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slice_chain_push 规则包自测入口。

用法：
    python3 yuheng/rules/test_slice_chain_push.py
    或：python3 -m pytest yuheng/rules -q
"""
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

_spec = importlib.util.spec_from_file_location(
    "slice_chain_push", os.path.join(HERE, "slice_chain_push.py"))
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def _git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, check=True,
                   capture_output=True, text=True)


class TestValidate(unittest.TestCase):
    def _write(self, tmp, date, body):
        p = os.path.join(tmp, "memory-slices", date + ".md")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)
        return p

    def test_bad_name_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "slice.md")
            with open(p, "w", encoding="utf-8") as f:
                f.write("# 记忆切片 · 2026-12-20\n")
            with self.assertRaises(mod.Fail):
                mod.validate_slice(p)

    def test_missing_prev_link_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self._write(tmp, "2026-12-20",
                            "# 记忆切片 · 2026-12-20\n\n无前链。\n")
            with self.assertRaises(mod.Fail):
                mod.validate_slice(p)

    def test_header_date_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self._write(tmp, "2026-12-20",
                            "# 记忆切片 · 2026-12-19\n\n"
                            "[memory-slices/2026-12-19.md](2026-12-19.md)\n")
            with self.assertRaises(mod.Fail):
                mod.validate_slice(p)

    def test_valid_slice_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self._write(tmp, "2026-12-20",
                            "# 记忆切片 · 2026-12-20\n\n"
                            "> 前一日：[memory-slices/2026-12-19.md](2026-12-19.md)\n")
            date, prev = mod.validate_slice(p)
            self.assertEqual((date, prev), ("2026-12-20", "2026-12-19"))


class TestChainStatus(unittest.TestCase):
    def test_gap_and_broken_link_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "memory-slices")
            os.makedirs(d)
            with open(os.path.join(d, "2026-12-18.md"), "w", encoding="utf-8") as f:
                f.write("# 记忆切片 · 2026-12-18\n")
            with open(os.path.join(d, "2026-12-20.md"), "w", encoding="utf-8") as f:
                f.write("# 记忆切片 · 2026-12-20\n\n无前链。\n")
            st = mod.chain_status(tmp)
            self.assertEqual(st["count"], 2)
            self.assertEqual(len(st["date_gaps"]), 1)
            self.assertEqual(st["broken_prev_links"], ["2026-12-20"])

    def test_missing_dir_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(mod.Fail):
                mod.chain_status(tmp)


class TestEndToEnd(unittest.TestCase):
    def test_push_roundtrip_and_dirty_tree_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            bare = os.path.join(tmp, "remote.git")
            _git("init", "--bare", bare)
            work = os.path.join(tmp, "work")
            _git("clone", bare, work)
            _git("config", "user.email", "t@t", cwd=work)
            _git("config", "user.name", "t", cwd=work)
            d = os.path.join(work, "memory-slices")
            os.makedirs(d)
            d1, d2 = "2026-12-19", "2026-12-20"
            with open(os.path.join(d, d1 + ".md"), "w", encoding="utf-8") as f:
                f.write("# 记忆切片 · %s\n" % d1)
            _git("add", "memory-slices/%s.md" % d1, cwd=work)
            _git("commit", "-m", "slice: %s" % d1, cwd=work)
            p2 = os.path.join(d, d2 + ".md")
            with open(p2, "w", encoding="utf-8") as f:
                f.write("# 记忆切片 · %s\n\n"
                        "> 前一日：[memory-slices/%s.md](%s.md)\n" % (d2, d1, d1))
            r = mod.push_slice(work, p2, ["origin"])
            self.assertTrue(r["remotes"]["origin"]["ok"])
            # 脏工作树不受波及
            noise = os.path.join(work, "noise.txt")
            with open(noise, "w", encoding="utf-8") as f:
                f.write("other\n")
            out = subprocess.run(["git", "status", "--porcelain"], cwd=work,
                                 capture_output=True, text=True).stdout.strip()
            self.assertEqual(out, "?? noise.txt")


if __name__ == "__main__":
    unittest.main()
