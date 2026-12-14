import base64
import unittest
from axiomtrust import TrustBridge, GLOSSARY, TRUSTGATE

KEY = bytes(range(32))

class T(unittest.TestCase):
    def test_make_and_verify_roundtrip(self):
        b = TrustBridge()
        env = b.make_receipt_en({"资产": "石牛山", "ver": "1.0"}, KEY, anchor="Ω")
        r = b.verify_receipt_en(env, KEY, expected_anchor="Ω")
        self.assertEqual(r["verdict_en"], "accepted")
        self.assertEqual(r["verdict"], "ACCEPTED")

    def test_tampered_mac_rejected(self):
        b = TrustBridge()
        env = b.make_receipt_en({"payload": "真"}, KEY)
        env["receipt"]["mac"] = "f" * 64                # 篡改
        r = b.verify_receipt_en(env, KEY)
        self.assertEqual(r["verdict_en"], "rejected")
        self.assertTrue(any("HMAC" in x for x in r["reasons"]))

    def test_glossary_bidirectional(self):
        b = TrustBridge()
        g = b.glossary()
        self.assertGreaterEqual(len(g), 6)
        for zh, en in g.items():
            self.assertIn(zh, GLOSSARY)
            self.assertEqual(b.glossary_reverse()[en], zh)   # 双向完整

    def test_encoding_trick_rejected_by_xuangui(self):
        """base64 形态的 mac 走玄圭原判定被拒（规范化层拒绝编码混淆）。"""
        b = TrustBridge()
        env = b.make_receipt_en({"payload": "x"}, KEY)
        env["receipt"]["mac"] = base64.b64encode(b"deadbeef").decode()
        r = b.verify_receipt_en(env, KEY)
        self.assertEqual(r["verdict_en"], "rejected")
        self.assertIn("编码混淆", "".join(r["reasons"]))

    def test_malformed_envelope_rejected_at_entry(self):
        b = TrustBridge()
        r = b.verify_receipt_en({"lexicon": "axiomtrust"}, KEY)
        self.assertEqual(r["verdict_en"], "rejected")
        self.assertEqual(r["reason_en"], "malformed envelope")

    def test_inner_receipt_untouched(self):
        """签发后信封只在外层，内层回执与玄圭原函数产物逐字节一致。"""
        b = TrustBridge()
        env = b.make_receipt_en({"a": 1}, KEY)
        raw = TRUSTGATE.make_receipt({"a": 1}, KEY)
        self.assertEqual(env["receipt"], raw)
        self.assertEqual(env["lexicon"], "axiomtrust")
        self.assertEqual(env["operator"], "Dark Jade Tablet (xuangui)")

if __name__ == "__main__":
    unittest.main()
