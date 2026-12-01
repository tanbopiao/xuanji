"""经验转考题提炼方法学：文档章节、骨架桩结构与脱敏约束校验。"""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

TQ = Path(__file__).resolve().parents[1]
DOC = TQ / "经验转考题提炼方法学-v1.0.md"
SKELETON = TQ / "examples" / "experience_to_bench_skeleton.json"

# 与裁决闸脱敏规则表对齐的模式
SECRET_PATTERNS = [
    r"(?i)(api[_-]?key|secret|passwd|password|token)\s*[=:]\s*[\"']?[0-9a-zA-Z_\-]{8,}",
    r"sk-[A-Za-z0-9]{20,}",
    r"\b(?:192\.168|10\.\d+|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+\b",
    r"[A-Za-z0-9._%+-]+@(?:qq|163|gmail)\.com",
]
INTERNAL_PATH = re.compile(r"(?:/opt/|/home/)")


class TestMethodologyDoc(unittest.TestCase):
    def test_doc_exists_with_sections(self):
        self.assertTrue(DOC.is_file())
        text = DOC.read_text(encoding="utf-8")
        for section in ("映射契约", "高价值四特征", "难点四类", "考点写法",
                        "三道关", "溯源铁律", "开源边界"):
            self.assertIn(section, text)

    def test_doc_no_secret_or_internal_path(self):
        text = DOC.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            self.assertIsNone(re.search(pat, text), "文档命中脱敏规则：%s" % pat)
        self.assertIsNone(INTERNAL_PATH.search(text))


class TestSkeleton(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SKELETON.read_text(encoding="utf-8"))

    def test_required_fields(self):
        for field in ("schema", "title", "status", "self_test_status",
                      "deliverables", "hidden_difficulties", "checkpoints", "rules"):
            self.assertIn(field, self.data)

    def test_checkpoint_scores_sum_to_full_mark(self):
        total = sum(c["pts"] for c in self.data["checkpoints"])
        self.assertEqual(total, self.data["rules"]["full_mark"])
        self.assertEqual(total, 100)

    def test_checkpoint_fields_and_mapping(self):
        diff_ids = {d["id"] for d in self.data["hidden_difficulties"]}
        for cp in self.data["checkpoints"]:
            for field in ("id", "pts", "judge", "fail_if", "maps_to"):
                self.assertIn(field, cp)
            self.assertIn(cp["maps_to"], diff_ids)

    def test_each_difficulty_mapped(self):
        mapped = {cp["maps_to"] for cp in self.data["checkpoints"]}
        for d in self.data["hidden_difficulties"]:
            self.assertIn(d["id"], mapped)

    def test_skeleton_no_secret_or_internal_path(self):
        raw = SKELETON.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            self.assertIsNone(re.search(pat, raw), "样例桩命中脱敏规则：%s" % pat)
        self.assertIsNone(INTERNAL_PATH.search(raw))

    def test_unverified_before_dynamic_test(self):
        self.assertEqual(self.data["self_test_status"], "UNVERIFIED")


if __name__ == "__main__":
    unittest.main()
