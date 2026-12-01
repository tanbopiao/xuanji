import unittest
from jinguang import purify, Shield

class T(unittest.TestCase):
    def test_control_chars_removed(self):
        clean, findings = purify("a\x00b\x07c\x1f d")
        self.assertEqual(clean, "abc d")
        self.assertTrue(any(f[0] == "control_char" for f in findings))

    def test_zero_width_chars_detected_and_removed(self):
        clean, findings = purify("正\u200b常\u200f文\u2060字\ufeff")
        self.assertEqual(clean, "正常文字")
        self.assertTrue(any(f[0] == "zero_width" for f in findings))

    def test_overlong_truncation(self):
        clean, findings = purify("甲乙丙丁戊己庚辛" * 1000, max_len=100)
        self.assertEqual(len(clean), 100)
        self.assertTrue(any(f[0] == "truncated" and f[1] == 8000 - 100 for f in findings))

    def test_plain_text_passes_untouched(self):
        clean, findings = purify("今天天气不错，走走走。")
        self.assertEqual(clean, "今天天气不错，走走走。")
        self.assertEqual(findings, [])

    def test_html_escape(self):
        clean, findings = purify("<b>标题</b>")
        self.assertEqual(clean, "&lt;b&gt;标题&lt;/b&gt;")
        self.assertTrue(any(f[0] == "html_escape" and f[1] == 4 for f in findings))

    def test_sanitizer_ledger_append_only(self):
        s = Shield(max_len=10)
        s.purify("a\x00b")
        s.purify("普通文本")            # 无发现，不记
        s.purify("\u200b偷渡")
        led = s.ledger()
        self.assertEqual([e["seq"] for e in led], [1, 2])
        self.assertEqual(len(led[0]["findings"]), 1)
        # 篡改副本不影响原账
        led[0]["findings"].clear()
        self.assertTrue(s.ledger()[0]["findings"])

if __name__ == "__main__":
    unittest.main()
