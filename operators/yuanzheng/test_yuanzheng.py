import unittest
from yuanzheng import Provenance

class T(unittest.TestCase):
    def test_record_and_trace_order(self):
        p = Provenance()
        p.record("root-asset", "维护者手定")
        p.record("m1", "本地生长", parent="root-asset")
        p.record("demo", "本地生长", parent="m1")
        chain = p.trace("demo")
        self.assertEqual([r["artifact_id"] for r in chain], ["demo", "m1", "root-asset"])

    def test_broken_parent_detected(self):
        p = Provenance()
        p.record("child", "本地生长", parent="幽灵节点")
        chain = p.trace("child")
        self.assertIn("error", chain[-1])

    def test_duplicate_record_rejected(self):
        p = Provenance()
        p.record("root-asset", "维护者手定")
        with self.assertRaises(ValueError):
            p.record("root-asset", "再次登记")

    def test_full_chain_verifies(self):
        p = Provenance()
        p.record("root-asset", "维护者手定", digest="F4DE…")
        p.record("m1", "本地生长", parent="root-asset", digest="ab12…")
        self.assertTrue(p.verify_chain("m1"))
        # 断链或缺 digest 都不通过
        p.record("orphan", "本地生长", parent="不存在", digest="ff")
        self.assertFalse(p.verify_chain("orphan"))
        p.record("no-digest", "本地生长", parent="m1")
        self.assertFalse(p.verify_chain("no-digest"))

    def test_unknown_id_trace_empty(self):
        p = Provenance()
        self.assertEqual(p.trace("凭空"), [{"artifact_id": "凭空", "error": "父节点未登记（断链）"}])
        self.assertFalse(p.verify_chain("凭空"))

if __name__ == "__main__":
    unittest.main()
