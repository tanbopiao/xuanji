import unittest
from fenlei import TruthClassifier


class T(unittest.TestCase):
    def setUp(self):
        self.clf = TruthClassifier()
        self.records = [
            {"text": "元法则：单源真值，唯一权威基线，变更前先拉取远端最新。",
             "path": "rule/single-source.md", "tags": ["axiom", "protocol"], "sha256": "a1", "bytes": 120},
            {"text": "本次部署完成：同步脚本上线，回执已入账，巡检通过。",
             "path": "experience/deploy-2026.md", "tags": ["deploy", "sync", "verify"], "sha256": "b2", "bytes": 88},
            {"text": "资产归档于数据集仓，含索引清单与文件指纹。",
             "path": "fact/asset-index.json", "tags": ["asset", "ledger"], "sha256": "c3", "bytes": 64},
            {"text": "ping heartbeat keepalive empty placeholder test123",
             "path": "noise/probe.txt", "tags": ["heartbeat"], "sha256": "", "bytes": 0},
        ]

    def test_four_types(self):
        r = self.clf.run(self.records)
        types = {x["path"]: x["type"] for x in r["records"]}
        self.assertEqual(types["rule/single-source.md"], "rule")
        self.assertEqual(types["experience/deploy-2026.md"], "experience")
        self.assertEqual(types["fact/asset-index.json"], "fact")
        self.assertEqual(types["noise/probe.txt"], "noise")

    def test_grade_bands(self):
        r = self.clf.run(self.records)
        grades = {x["path"]: x["grade"] for x in r["records"]}
        self.assertEqual(grades["rule/single-source.md"], "L1")
        self.assertEqual(grades["fact/asset-index.json"], "L2")
        self.assertEqual(grades["noise/probe.txt"], "L4")

    def test_summary_counts(self):
        r = self.clf.run(self.records)
        self.assertEqual(r["summary"]["records"], 4)
        self.assertEqual(r["summary"]["by_type"]["rule"], 1)
        self.assertEqual(r["summary"]["by_type"]["noise"], 1)

    def test_describe_metadata(self):
        d = self.clf.describe()
        self.assertEqual(d["name"], "fenlei")
        self.assertEqual(len(d["types"]), 4)
        self.assertEqual(len(d["grades"]), 4)

    def test_grade_boundaries(self):
        self.assertEqual(TruthClassifier.grade(80), "L1")
        self.assertEqual(TruthClassifier.grade(60), "L2")
        self.assertEqual(TruthClassifier.grade(30), "L3")
        self.assertEqual(TruthClassifier.grade(29), "L4")


if __name__ == "__main__":
    unittest.main()
