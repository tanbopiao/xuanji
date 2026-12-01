#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""review_sanity_rules 规则包自测入口。

用法：
    python3 yuheng/rules/test_review_sanity_rules.py
    或：python3 -m pytest yuheng/rules -q
"""
import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ACCESS_DIR = os.path.join(REPO_ROOT, "yuheng", "access")
if ACCESS_DIR not in sys.path:
    sys.path.insert(0, ACCESS_DIR)

RULES_PATH = os.path.join(HERE, "review_sanity_rules.json")


def _load_engine():
    spec = importlib.util.spec_from_file_location(
        "fence_rule_engine", os.path.join(ACCESS_DIR, "fence_rule_engine.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.FenceEngine(RULES_PATH)


class ReviewSanityRulesTest(unittest.TestCase):
    def test_package_assembles(self):
        """规则包可被围栏引擎装配，四条规则在册。"""
        engine = _load_engine()
        self.assertEqual(engine.package, "review-sanity-rules")
        self.assertEqual(len(engine.rules), 4)
        ids = {r["id"] for r in engine.rules}
        self.assertEqual(ids, {"RS-R1", "RS-R2", "RS-R3", "RS-R4"})

    def test_secret_text_blocked(self):
        # 形似密钥的占位串在运行时拼出，源码行不出现凭据赋值字面量，避免脱敏关误判夹具
        leak = "sk-" + "K" * 24
        event = {"text": "样例提交夹带：" + leak, "meta": {"has_increment": True}}
        verdict = _load_engine().evaluate(event)
        self.assertEqual(verdict["decision"], "BLOCK")
        self.assertTrue(any(h["rule"] == "RS-R1" for h in verdict["hits"]))

    def test_clean_event_passes(self):
        event = {
            "text": "补充算子说明与单测断言",
            "diff": {"deleted_joined": "", "paths_joined": "operators/x/demo.py"},
            "meta": {"has_increment": True},
        }
        verdict = _load_engine().evaluate(event)
        self.assertEqual(verdict["decision"], "PASS")

    def test_protected_path_deletion_blocked(self):
        event = {
            "text": "整理文档目录",
            "diff": {"deleted_joined": "docs/old.md", "paths_joined": "docs/old.md"},
            "meta": {"has_increment": True},
        }
        verdict = _load_engine().evaluate(event)
        self.assertEqual(verdict["decision"], "BLOCK")
        self.assertTrue(any(h["rule"] == "RS-R2" for h in verdict["hits"]))

    def test_shadow_rule_only_not_block(self):
        """影子规则只记账不拦截：命中 R4 时仍 PASS，notes 留痕。"""
        event = {
            "text": "补充示例说明",
            "diff": {"paths_joined": "output/_bak/draft.html", "deleted_joined": ""},
            "meta": {"has_increment": True},
        }
        verdict = _load_engine().evaluate(event)
        self.assertEqual(verdict["decision"], "PASS")
        self.assertTrue(any(n["rule"] == "RS-R4" for n in verdict["notes"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
