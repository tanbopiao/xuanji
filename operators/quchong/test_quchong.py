import unittest
from quchong import DedupBucketer


class T(unittest.TestCase):
    def setUp(self):
        self.b = DedupBucketer()
        self.candidates = [
            {"path": "a.png", "sha256": "aaa", "bytes": 100, "ext": "png"},
            {"path": "b.mp4", "sha256": "bbb", "bytes": 9000, "ext": "mp4"},
            {"path": "c/debug/x.png", "sha256": "ccc", "bytes": 50, "ext": "png"},
            {"path": "dup.png", "sha256": "ddd", "bytes": 70, "ext": "png"},
        ]
        self.existing = [{"sha256": "ddd"}]

    def test_four_buckets_partition(self):
        r = self.b.bucket(self.candidates, self.existing)
        s = r["summary"]
        self.assertEqual(s["fresh_image"]["count"], 1)
        self.assertEqual(s["av_local_only"]["count"], 1)
        self.assertEqual(s["reject"]["count"], 1)
        self.assertEqual(s["dup_existing"]["count"], 1)

    def test_no_existing_baseline_no_dup(self):
        r = self.b.bucket(self.candidates)
        self.assertEqual(r["summary"]["dup_existing"]["count"], 0)
        self.assertEqual(r["summary"]["fresh_image"]["count"], 2)

    def test_describe_metadata(self):
        d = self.b.describe()
        self.assertEqual(d["name"], "quchong")
        self.assertIn("fresh_image", d["buckets"])

    def test_bytes_summed(self):
        r = self.b.bucket(self.candidates, self.existing)
        self.assertEqual(r["summary"]["av_local_only"]["bytes"], 9000)


if __name__ == "__main__":
    unittest.main()
