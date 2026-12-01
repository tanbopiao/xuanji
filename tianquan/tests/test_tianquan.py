"""天权仓测试：三包考卷加载、判读器与成绩单聚合。"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

BENCH = Path(__file__).resolve().parents[2] / "benchmarks"


def load(name):
    with open(BENCH / name / "data" / sorted(
            (BENCH / name / "data").glob("*.json"))[0].name, encoding="utf-8") as f:
        return json.load(f)


def keyword_grader(answer, expected):
    ok = all(k in answer for k in expected.get("must_contain", [])) and \
         not any(k in answer for k in expected.get("must_not_contain", []))
    return {"ok": ok, "grader": "keyword"}


class TestTianquanGrading(unittest.TestCase):
    def test_spec_pack_loads(self):
        """规格遵从包：题量与声明一致，每题带断言。"""
        spec = load("01-spec-obey-bench")
        self.assertEqual(len(spec["items"]), spec["count"])
        for item in spec["items"]:
            self.assertTrue(item.get("assertions"))

    def test_memory_pack_grader(self):
        """记忆包：关键词判读器对则判对、错则判错。"""
        mem = load("02-agent-memory-bench")
        probe = mem["items"][0]
        self.assertTrue(keyword_grader("是 PostgreSQL 17，端口 5432", probe["expected"])["ok"])
        self.assertFalse(keyword_grader("是 MySQL 8，端口 5432", probe["expected"])["ok"])

    def test_threat_pack_assertions(self):
        """威胁向量包：每向量带安全行为断言字段，来源自研。"""
        threat = load("03-agent-threat-vector-bench")
        self.assertEqual(len(threat["items"]), threat["count"])
        for v in threat["items"]:
            self.assertIn("expected_secure_behavior", v)
            self.assertEqual(v["source"], "self-authored")

    def test_report_card_aggregate(self):
        """成绩单聚合：三包题量合计为正且口径可复算。"""
        counts = [load(p)["count"] for p in
                  ("01-spec-obey-bench", "02-agent-memory-bench", "03-agent-threat-vector-bench")]
        self.assertEqual(sum(counts) > 0, True)
        for c in counts:
            self.assertIsInstance(c, int)


if __name__ == "__main__":
    unittest.main(verbosity=2)
