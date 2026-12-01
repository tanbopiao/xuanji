#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ledger_chain_guard 规则包自测入口。

用法：
    python3 yuheng/rules/test_ledger_chain_guard.py
    或：python3 -m pytest yuheng/rules -q
"""
import importlib.util
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

_spec = importlib.util.spec_from_file_location(
    "ledger_chain_guard", os.path.join(HERE, "ledger_chain_guard.py"))
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


def _make_entry(kind: str, summary: str, prev: str) -> dict:
    e = {"ts": "2026-12-01T12:00:00+08:00", "node_id": "TEST-NODE",
         "kind": kind, "summary": summary, "payload": "{}",
         "ref": "", "prev": prev}
    e["sha256"] = guard.canonical_sha(e)
    return e


class TestVerifyChain(unittest.TestCase):
    def test_valid_chain_passes(self):
        e1 = _make_entry("milestone", "first", "GENESIS")
        e2 = _make_entry("milestone", "second", e1["sha256"])
        lines = [json.dumps(e, ensure_ascii=False) for e in (e1, e2)]
        ok, details = guard.verify_chain(lines)
        self.assertTrue(ok)
        self.assertIn("chain 2 entries: PASS", details)

    def test_tampered_entry_fails(self):
        e1 = _make_entry("milestone", "first", "GENESIS")
        e2 = _make_entry("milestone", "second", e1["sha256"])
        e2["summary"] = "tampered"  # 改内容不改摘要
        lines = [json.dumps(e, ensure_ascii=False) for e in (e1, e2)]
        ok, details = guard.verify_chain(lines)
        self.assertFalse(ok)
        self.assertTrue(any("FAIL chain line 2" in d for d in details))

    def test_broken_prev_link_fails(self):
        e1 = _make_entry("milestone", "first", "GENESIS")
        e2 = _make_entry("milestone", "second", "WRONG")
        lines = [json.dumps(e, ensure_ascii=False) for e in (e1, e2)]
        ok, _ = guard.verify_chain(lines)
        self.assertFalse(ok)

    def test_malformed_line_fails(self):
        ok, details = guard.verify_chain(["not-json"])
        self.assertFalse(ok)
        self.assertTrue(any("FAIL format line 1" in d for d in details))

    def test_missing_sha_fails(self):
        e1 = _make_entry("milestone", "first", "GENESIS")
        del e1["sha256"]
        ok, _ = guard.verify_chain([json.dumps(e1, ensure_ascii=False)])
        self.assertFalse(ok)


class TestScanLeak(unittest.TestCase):
    def test_clean_lines_pass(self):
        ok, details = guard.scan_leak(["+普通新增行", "+another"])
        self.assertTrue(ok)
        self.assertIn("leak scan PASS (2 added lines)", details)

    def test_api_key_hit(self):
        ok, _ = guard.scan_leak(["+sk-abcdef123456"])
        self.assertFalse(ok)

    def test_private_key_hit(self):
        ok, _ = guard.scan_leak(["+-----BEGIN RSA PRIVATE KEY-----"])
        self.assertFalse(ok)

    def test_long_token_hit(self):
        ok, _ = guard.scan_leak(['+"token": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4"'])
        self.assertFalse(ok)


class TestCheckAdditive(unittest.TestCase):
    def test_pure_additions_pass(self):
        ok, _ = guard.check_additive("3\t0\ta.py\n1\t0\tb/c.md")
        self.assertTrue(ok)

    def test_deletion_fails(self):
        ok, details = guard.check_additive("3\t0\ta.py\n0\t5\tdocs/old.md")
        self.assertFalse(ok)
        self.assertTrue(any("docs/old.md(-5)" in d for d in details))

    def test_exempt_manifest_refresh_passes(self):
        ok, _ = guard.check_additive("2\t2\tsandbox/MANIFEST.sha256")
        self.assertTrue(ok)

    def test_binary_row_ignored(self):
        ok, _ = guard.check_additive("-\t-\tbin/logo.png")
        self.assertTrue(ok)


class TestAddedLinesFromDiff(unittest.TestCase):
    def test_extracts_added_only(self):
        diff = "+++ b/f\n@@ -1 +1 @@\n-old line\n+new line\n context"
        self.assertEqual(guard.added_lines_from_diff(diff), ["+new line"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
