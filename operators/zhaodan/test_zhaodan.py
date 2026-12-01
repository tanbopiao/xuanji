# -*- coding: utf-8 -*-
"""照胆算子测试：T1 缺要素拒入、T2 链式锚定与篡改发现、T3/T4 重放一致与归因。"""
import unittest

from zhaodan import GENESIS, RulePack, VerdictChain, record_hash, replay


def rec(**kw):
    base = {"input_ref": "x", "rulepack_id": "d", "rulepack_version": "v1",
            "component_version": "0.1", "verdict": "allow", "verdict_time": "t1"}
    base.update(kw)
    return base


class TestVerdictChain(unittest.TestCase):
    def test_t1_missing_field_rejected(self):
        chain = VerdictChain()
        for field in ("input_ref", "rulepack_version", "verdict", "verdict_time"):
            r = rec()
            r.pop(field)
            with self.assertRaises(ValueError):
                chain.append(r)

    def test_t2_chain_and_tamper_detection(self):
        chain = VerdictChain()
        chain.append(rec(verdict_time="t1"))
        chain.append(rec(verdict_time="t2"))
        self.assertTrue(chain.verify()["ok"])
        self.assertEqual(chain.verify()["head"], chain.head)
        chain.records[0]["record"]["verdict"] = "block"  # 篡改历史
        self.assertFalse(chain.verify()["ok"])

    def test_t2_anchor_shape(self):
        chain = VerdictChain()
        chain.append(rec())
        a = chain.anchor()
        self.assertEqual(a["length"], 1)
        self.assertNotEqual(a["head"], GENESIS)


class TestReplay(unittest.TestCase):
    def test_t4_consistent(self):
        pack = RulePack({"身份证": "block"}, "v1")
        r = rec(input_ref="身份证.jpg", verdict="block")
        self.assertTrue(replay(r, pack)["consistent"])

    def test_t4_version_mismatch_attributed(self):
        pack = RulePack({}, "v2")
        out = replay(rec(), pack)
        self.assertFalse(out["consistent"])
        self.assertEqual(out["cause"], "rulepack_version_mismatch")

    def test_t4_nondeterministic_env_attributed(self):
        pack = RulePack({}, "v1")
        out = replay(rec(), pack, env={"nondeterministic": True})
        self.assertEqual(out["cause"], "environment_nondeterministic")

    def test_t4_verdict_mismatch_attributed(self):
        pack = RulePack({}, "v1")
        out = replay(rec(verdict="block"), pack)
        self.assertEqual(out["cause"], "verdict_mismatch")

    def test_hash_deterministic(self):
        self.assertEqual(record_hash("a", {"k": 1}), record_hash("a", {"k": 1}))


if __name__ == "__main__":
    unittest.main()
