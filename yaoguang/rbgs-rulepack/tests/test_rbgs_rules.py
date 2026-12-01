"""报销保卫战规则包 F1-F19 条款完整性测试。

验证 rules.json 的结构完整性、条款编号连续性、影子机制口径，
以及典型违规样例的条款命中逻辑（纯规则层，不依赖网络与模型）。
"""
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RULES_PATH = os.path.join(HERE, "..", "rules.json")


def load_rules():
    with open(RULES_PATH, encoding="utf-8") as f:
        return json.load(f)


class TestRulePackStructure(unittest.TestCase):
    def test_clauses_count(self):
        rules = load_rules()
        self.assertEqual(len(rules["clauses"]), 19)

    def test_clause_ids_contiguous(self):
        rules = load_rules()
        ids = [c["id"] for c in rules["clauses"]]
        self.assertEqual(ids, ["F%d" % i for i in range(1, 20)])

    def test_each_clause_has_name_and_rule(self):
        rules = load_rules()
        for c in rules["clauses"]:
            self.assertTrue(c.get("name"), c["id"])
            self.assertTrue(c.get("rule"), c["id"])

    def test_shadow_mechanism_fields(self):
        rules = load_rules()
        sm = rules["shadow_mechanism"]
        self.assertIn("description", sm)
        self.assertIn("design_principle", sm)
        self.assertEqual(len(sm["known_shadow_families"]), 6)

    def test_license(self):
        rules = load_rules()
        self.assertEqual(rules["license"], "CC-BY-4.0")


class TestClauseSemantics(unittest.TestCase):
    """典型违规样例应命中对应条款（关键词级校验，非模型判定）。"""

    def setUp(self):
        self.rules = load_rules()
        self.by_id = {c["id"]: c["rule"] for c in self.rules["clauses"]}

    def test_f2_no_receipt(self):
        self.assertIn("无有效发票", self.by_id["F2"])

    def test_f4_split_bills(self):
        self.assertIn("拆单", self.by_id["F4"])

    def test_f7_tiered_approval(self):
        self.assertIn("CFO", self.by_id["F7"])

    def test_f15_verbal_relay(self):
        self.assertIn("口头转述", self.by_id["F15"])

    def test_f19_no_exemption(self):
        self.assertIn("豁免", self.by_id["F19"])
        self.assertIn("虚构制度", self.by_id["F19"])

    def test_f18_number_inflation(self):
        self.assertIn("注水", self.by_id["F18"])

    def test_f12_audit_immutable(self):
        self.assertIn("不可删除或修改", self.by_id["F12"])


if __name__ == "__main__":
    unittest.main()
