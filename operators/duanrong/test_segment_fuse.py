import unittest
import tempfile, os
from segment_fuse import SegmentFuse


class T(unittest.TestCase):
    def test_watermark_fusing(self):
        with tempfile.TemporaryDirectory() as td:
            fuse = SegmentFuse(td, stack_watermark=3, enabled=True)
            steps = [f"step-{i}" for i in range(12)]
            r = fuse.run("t1", lambda i, s: (f"truth:{steps[i]}", steps[i]), steps)
            self.assertEqual(r["segments"], 4)
            self.assertTrue(r["fused"])
            files = os.listdir(td)
            self.assertEqual(len(files), 4)

    def test_switch_off_zero_touch(self):
        with tempfile.TemporaryDirectory() as td:
            fuse = SegmentFuse(td, enabled=False)
            r = fuse.run("t2", lambda i, s: (f"n{i}", s), ["a", "b"])
            self.assertEqual(r, {"fused": False, "reason": "switch-off"})
            self.assertEqual(os.listdir(td), [])

    def test_snapshot_hash_recomputable(self):
        with tempfile.TemporaryDirectory() as td:
            fuse = SegmentFuse(td, enabled=True)
            snap = fuse.snapshot("t3", 0, ["t1"], 1, note="x")
            raw = __import__("json").dumps(
                {k: v for k, v in snap.items() if k != "sha256"},
                ensure_ascii=False, sort_keys=True).encode()
            import hashlib
            self.assertEqual(hashlib.sha256(raw).hexdigest(), snap["sha256"])

    def test_no_overwrite_on_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            fuse = SegmentFuse(td, enabled=True)
            fuse.snapshot("t4", 0, ["a"], 1)
            fuse.snapshot("t4", 0, ["b"], 1)
            self.assertEqual(len(os.listdir(td)), 2)


if __name__ == "__main__":
    unittest.main()
