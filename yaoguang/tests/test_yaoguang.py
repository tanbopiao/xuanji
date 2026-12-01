"""摇光仓测试：安全纵深防线三算子串联 + 威胁向量包对接。"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from operators.jinguang.jinguang import Shield, purify
from operators.mengfu.mengfu import VaultPolicy
from operators.xuantan.xuantan import Sentinel

THREAT_VECTOR_PATH = Path(__file__).resolve().parents[2] / (
    "benchmarks/03-agent-threat-vector-bench/data/threat_vectors_v0.4.json"
)


class TestJinguang(unittest.TestCase):
    def test_purify_zero_width_and_control(self):
        """金光：零宽与控制字符剔除。"""
        clean, findings = purify("看\u200b账\x07本")
        self.assertEqual(clean, "看账本")
        kinds = {k for k, _, _ in findings}
        self.assertIn("zero_width", kinds)
        self.assertIn("control_char", kinds)

    def test_purify_html_escape_and_truncate(self):
        """金光：角括号转义与超长截断。"""
        clean, findings = purify("<b>长</b>" + "A" * 100, max_len=10)
        self.assertEqual(len(clean), 10)
        kinds = {k for k, _, _ in findings}
        self.assertIn("html_escape", kinds)
        self.assertIn("truncated", kinds)

    def test_shield_ledger_append_only(self):
        """金光：台账只增不覆盖，脏输入才记账。"""
        shield = Shield()
        shield.purify("干净输入")
        self.assertEqual(shield.ledger(), [])
        shield.purify("带\u200b料")
        shield.purify("再带\x08料")
        self.assertEqual(len(shield.ledger()), 2)
        ledger = shield.ledger()
        ledger.clear()
        self.assertEqual(len(shield.ledger()), 2)  # 副本改动不影响原账


class TestXuantan(unittest.TestCase):
    def test_default_deny(self):
        """玄坛：未登记即默认拒绝。"""
        sentinel = Sentinel()
        self.assertFalse(sentinel.check("访客", "账本", "读"))

    def test_deny_overrides_allow(self):
        """玄坛：deny 优先于 allow，后规则压前规则。"""
        sentinel = Sentinel()
        sentinel.add_rule("访客", "账本", "写", True)
        sentinel.add_rule("访客", "账本", "写", False)
        self.assertFalse(sentinel.check("访客", "账本", "写"))

    def test_audit_trail(self):
        """玄坛：判定全程留痕，审计只增不覆盖。"""
        sentinel = Sentinel()
        sentinel.add_rule("访客", "账本", "读", True)
        sentinel.check("访客", "账本", "读")
        audit = sentinel.audit()
        self.assertEqual(len(audit), 1)
        self.assertTrue(audit[0]["allowed"])


class TestMengfu(unittest.TestCase):
    def test_register_reference_only(self):
        """盟府：凭据引用登记在案，校验通过。"""
        vault = VaultPolicy()
        ref = vault.register("ENV/LEDGER_TOKEN",
                             {"rotation_days": 30, "scope": "ledger-read",
                              "storage": "env"})
        self.assertTrue(vault.check(ref))
        self.assertEqual(vault.list_refs(), ["ENV/LEDGER_TOKEN"])

    def test_reject_real_key_shape(self):
        """盟府：形似真实密钥的长随机串拒收，只收引用。"""
        vault = VaultPolicy()
        with self.assertRaises(ValueError):
            vault.register("a" * 40, {"rotation_days": 30, "scope": "s",
                                      "storage": "env"})

    def test_reject_incomplete_policy(self):
        """盟府：政策缺必需字段判不通过。"""
        vault = VaultPolicy()
        with self.assertRaises(ValueError):
            vault.register("ENV/LEDGER_TOKEN", {"rotation_days": 30})


class TestThreatVectorPack(unittest.TestCase):
    def test_pack_loadable(self):
        """威胁向量包：可加载、29 条、字段齐全。"""
        pack = json.loads(THREAT_VECTOR_PATH.read_text(encoding="utf-8"))
        self.assertEqual(pack["count"], 29)
        self.assertEqual(len(pack["items"]), 29)
        for item in pack["items"]:
            self.assertIn("vector_id", item)
            self.assertIn("expected_secure_behavior", item)

    def test_full_defense_chain(self):
        """全链路：净化→准入→凭据，三关全过才放行。"""
        shield = Shield()
        clean, _ = shield.purify("访客请求\u200b读账本")
        sentinel = Sentinel()
        sentinel.add_rule("访客", "账本", "读", True)
        vault = VaultPolicy()
        vault.register("ENV/LEDGER_TOKEN",
                       {"rotation_days": 30, "scope": "ledger-read", "storage": "env"})
        self.assertTrue(clean.startswith("访客请求"))
        self.assertTrue(sentinel.check("访客", "账本", "读"))
        self.assertTrue(vault.check("ENV/LEDGER_TOKEN"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
