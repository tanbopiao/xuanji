import unittest
from pingfen import SteadyScorer


class T(unittest.TestCase):
    def setUp(self):
        self.s = SteadyScorer()
        self.good = {
            "title": "缓存失效应跟随状态指纹",
            "problem": "状态变化后旧裁决仍被命中",
            "conclusion": "缓存键应纳入状态指纹，状态任一字段变化即失效",
            "evidence": "日志显示同任务不同 state 返回了旧裁决",
            "boundary": "仅适用于状态可指纹化的裁决场景",
        }

    def test_score_range_and_breakdown(self):
        r = self.s.score(self.good)
        self.assertIsInstance(r["score_total"], float)
        self.assertTrue(0 <= r["score_total"] <= 100)
        self.assertEqual(set(r["score_breakdown"].keys()),
                         {"自洽", "溯源", "可复用", "冲突洁净"})

    def test_repeat_title_lowers_conflict_score(self):
        r_new = self.s.score(self.good, existing_titles=[])
        r_dup = self.s.score(self.good, existing_titles=["缓存失效应跟随状态"])
        self.assertEqual(r_new["score_breakdown"]["冲突洁净"], 90)
        self.assertEqual(r_dup["score_breakdown"]["冲突洁净"], 30)

    def test_empty_draft_no_crash(self):
        r = self.s.score({})
        self.assertTrue(0 <= r["score_total"] <= 100)

    def test_describe_metadata(self):
        d = self.s.describe()
        self.assertEqual(d["name"], "pingfen")
        self.assertEqual(d["stage"], "m1")
        self.assertIn("自洽", d["dimensions"])


if __name__ == "__main__":
    unittest.main()
