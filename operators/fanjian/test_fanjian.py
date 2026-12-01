import unittest

from fanjian import sanitize_value, MirrorShield


class T(unittest.TestCase):
    TERMS = ["private-project", "internal-batch"]

    def test_hit_term_replaced_with_code(self):
        out = sanitize_value({"content": "private-project 内部批次 internal-batch-20261120"},
                             domain_terms=self.TERMS, salt="unit-test-salt")
        self.assertNotIn("private-project", json_dumps(out))
        self.assertNotIn("internal-batch", json_dumps(out))
        self.assertIn("_mirror", out)

    def test_plain_value_passes_untouched(self):
        value = {"content": "公开正常发布的自有作品台账"}
        out = sanitize_value(value, domain_terms=self.TERMS, salt="unit-test-salt")
        self.assertEqual(out, value)

    def test_fingerprint_deterministic_and_short(self):
        a = sanitize_value({"content": "private-project 甲"}, domain_terms=self.TERMS, salt="s1")
        b = sanitize_value({"content": "private-project 甲"}, domain_terms=self.TERMS, salt="s1")
        self.assertEqual(a["_mirror"]["fp"], b["_mirror"]["fp"])
        self.assertEqual(len(a["_mirror"]["fp"]), 16)

    def test_ledger_append_only_and_copy_isolation(self):
        s = MirrorShield(domain_terms=self.TERMS, salt="s2")
        s.sanitize({"content": "普通文本，不命中"})
        s.sanitize({"content": "private-project 第一件"})
        s.sanitize({"content": "internal-batch 第二件"})
        led = s.ledger()
        self.assertEqual([e["seq"] for e in led], [1, 2])
        self.assertEqual(led[0]["redacted"], 1)
        led[0]["fp"] = "tampered"
        self.assertNotEqual(s.ledger()[0]["fp"], "tampered")

    def test_recursive_dict_and_list(self):
        value = {"a": ["private-project 项", {"b": "internal-batch 件"}]}
        out = sanitize_value(value, domain_terms=self.TERMS, salt="s3")
        self.assertNotIn("private-project", json_dumps(out))
        self.assertNotIn("internal-batch", json_dumps(out))

    def test_describe(self):
        d = MirrorShield(domain_terms=self.TERMS).describe()
        self.assertEqual(d["name"], "fanjian")
        self.assertEqual(d["stage"], "m1")
        self.assertEqual(d["terms"], 2)


def json_dumps(obj):
    import json
    return json.dumps(obj, ensure_ascii=False)


if __name__ == "__main__":
    unittest.main()
