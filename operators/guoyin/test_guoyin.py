import unittest

from guoyin import build, Anchor


class T(unittest.TestCase):
    LESSONS = [
        {"lesson_id": "L-001", "capability": "report_channel", "node": "node-a",
         "decision": "REPORT", "reason": "通道在线，继续上报"},
        {"lesson_id": "L-002", "capability": "reuse_check", "node": "node-b",
         "decision": "SKIP", "reason": "已内化，不告警"},
        {"lesson_id": "L-003", "capability": "mirror_sync", "node": "node-a",
         "decision": "confirmed", "reason": "镜像部署，只读核验"},
        {"lesson_id": "L-004", "capability": "unknown_cap", "node": "",
         "decision": "DEFER", "reason": "理由不足，无法归类"},
    ]

    def test_triples_and_segments(self):
        triples, segments, report = build(self.LESSONS)
        self.assertEqual(report["edges"]["TRIGGERS"], 3)
        self.assertEqual(report["edges"]["PRODUCES"], 3)
        self.assertEqual(report["edges"]["CARRIED_BY"], 3)
        self.assertEqual(report["segment_closed"], 3)
        self.assertEqual(report["segment_not_evaluable"], 1)

    def test_unevaluable_not_fabricated(self):
        _, segments, _ = build(self.LESSONS)
        last = segments[-1]
        self.assertEqual(last["status"], "NOT_EVALUABLE")
        self.assertEqual(last["cause"], "NOT_EVALUABLE")
        self.assertEqual(last["effect"], "NOT_EVALUABLE")

    def test_isolated_entities(self):
        _, _, report = build(self.LESSONS)
        self.assertIn("unknown_cap", report["isolated_entities"])

    def test_empty_input(self):
        triples, segments, report = build([])
        self.assertEqual(triples, [])
        self.assertEqual(segments, [])
        self.assertEqual(report["causal_triples"], 0)

    def test_anchor_facade(self):
        a = Anchor()
        for ls in self.LESSONS:
            a.add(ls)
        _, _, report = a.build()
        self.assertEqual(report["input_lessons"], 4)
        d = a.describe()
        self.assertEqual(d["name"], "guoyin")
        self.assertEqual(d["stage"], "m1")


if __name__ == "__main__":
    unittest.main()
