"""右弼仓测试：建木共治树协议桩五步治理要点。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from protocol_stub import BRANCH_KINDS, GovernanceTree


def truth_fn(payload):
    if isinstance(payload, dict) and payload.get("assertions"):
        return True, "断言可复算"
    return False, "无断言"


def fresh_tree():
    tree = GovernanceTree(truth_fn=truth_fn)
    tree.register("观星使")
    return tree


class TestRegister(unittest.TestCase):
    def test_register_and_duplicate(self):
        """入会：注册成功，同名拒绝（会员册只增不覆盖）。"""
        tree = fresh_tree()
        with self.assertRaises(ValueError):
            tree.register("观星使")

    def test_unregistered_cannot_propose(self):
        """提枝门槛：未入会不得提枝。"""
        tree = fresh_tree()
        with self.assertRaises(ValueError):
            tree.propose("散人", "考题", {"assertions": ["A1"]})


class TestPropose(unittest.TestCase):
    def test_kind_restricted(self):
        """提枝：枝条类型限三选，越类拒绝。"""
        tree = fresh_tree()
        for kind in BRANCH_KINDS:
            self.assertTrue(tree.propose("观星使", kind, {"assertions": ["A1"]}))
        with self.assertRaises(ValueError):
            tree.propose("观星使", "广告", {})


class TestAdjudicate(unittest.TestCase):
    def test_deterministic_verdict(self):
        """真值裁决：同枝同输入必同判。"""
        tree = fresh_tree()
        bid = tree.propose("观星使", "考题", {"assertions": ["A1"]})
        first = tree.adjudicate(bid)
        second = tree.adjudicate(bid)
        self.assertEqual(first, second)
        self.assertEqual(len(tree._branches[bid]["verdicts"]), 2)

    def test_streak_resets_on_failure(self):
        """达标连击：未达即清零，不进转正队列。"""
        tree = fresh_tree()
        bid = tree.propose("观星使", "考题", {"assertions": ["A1"]})
        tree.adjudicate(bid)
        tree._branches[bid]["payload"] = {}          # 模拟枝条变质
        tree.adjudicate(bid)
        self.assertEqual(tree._branches[bid]["streak"], 0)
        self.assertEqual(tree.snapshot()["queue"], [])


class TestPromotion(unittest.TestCase):
    def test_queue_needs_human_confirm(self):
        """转正：机器只排队，人拍板后才入册。"""
        tree = fresh_tree()
        bid = tree.propose("观星使", "考题", {"assertions": ["A1"]})
        tree.adjudicate(bid)
        tree.adjudicate(bid)
        self.assertEqual(tree.snapshot()["queue"], [bid])
        self.assertEqual(tree.snapshot()["confirmed"], [])
        tree.confirm(bid)
        self.assertEqual(tree.snapshot()["confirmed"], [bid])

    def test_confirm_requires_queue(self):
        """转正拍板：不在队列的枝条不得转正。"""
        tree = fresh_tree()
        with self.assertRaises(ValueError):
            tree.confirm("BR-9999")


class TestCredit(unittest.TestCase):
    def test_credit_append_only(self):
        """信用账本：逐笔记账、只增不覆盖，副本改动不影响原账。"""
        tree = fresh_tree()
        bid = tree.propose("观星使", "考题", {"assertions": ["A1"]})
        tree.adjudicate(bid)
        ledger = tree.credit()
        before = len(ledger)
        ledger.clear()
        self.assertEqual(len(tree.credit()), before)
        self.assertEqual(tree.credit()[0]["action"], "入会")


if __name__ == "__main__":
    unittest.main(verbosity=2)
