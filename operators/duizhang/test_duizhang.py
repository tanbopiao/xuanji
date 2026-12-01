import json
import os
import tempfile
import unittest

from duizhang import ManifestReconciler, sha256_file


class T(unittest.TestCase):
    def _make_tree(self, files: dict):
        tmp = tempfile.mkdtemp()
        for rel, content in files.items():
            p = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)
        return tmp

    def _baseline(self, root, files):
        return {rel: {"sha": sha256_file(os.path.join(root, rel))} for rel in files}

    def test_converged_when_match(self):
        root = self._make_tree({"a.py": "alpha", "b.py": "beta"})
        baseline = self._baseline(root, ["a.py", "b.py"])
        r = ManifestReconciler(root).reconcile(baseline)
        self.assertEqual(r["status"], "CONVERGED")
        self.assertEqual(r["drift"], 0)

    def test_added_detected(self):
        root = self._make_tree({"a.py": "alpha", "b.py": "beta"})
        baseline = self._baseline(root, ["a.py"])  # 基线缺 b.py
        r = ManifestReconciler(root).reconcile(baseline)
        self.assertEqual(r["status"], "DRIFT")
        self.assertIn("b.py", r["added"])
        self.assertEqual(r["removed"], [])

    def test_removed_detected(self):
        root = self._make_tree({"a.py": "alpha"})
        baseline = self._baseline(root, ["a.py"])
        baseline["ghost.py"] = {"sha": "0" * 64}
        r = ManifestReconciler(root).reconcile(baseline)
        self.assertIn("ghost.py", r["removed"])

    def test_changed_detected(self):
        root = self._make_tree({"a.py": "alpha"})
        baseline = {"a.py": {"sha": "1" * 64}}  # 与现扫哈希不符
        r = ManifestReconciler(root).reconcile(baseline)
        self.assertIn("a.py", r["changed"])

    def test_describe_metadata(self):
        d = ManifestReconciler("/tmp").describe()
        self.assertEqual(d["name"], "duizhang")
        self.assertIn("CONVERGED", d["statuses"])


if __name__ == "__main__":
    unittest.main()
