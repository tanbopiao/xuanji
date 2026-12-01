import unittest
from fenliu import ConfidenceRouter


class T(unittest.TestCase):
    def setUp(self):
        self.r = ConfidenceRouter()

    def test_danger_forces_full_even_high_confidence(self):
        req = {"task_type": "delete", "confidence": 0.99}
        self.assertEqual(self.r.route(req), "danger_force_full")

    def test_high_confidence_cache(self):
        self.assertEqual(self.r.route({"task_type": "inspect", "confidence": 0.9}), "cache")

    def test_medium_confidence_hotpath(self):
        self.assertEqual(self.r.route({"task_type": "inspect", "confidence": 0.6}), "hotpath")

    def test_low_confidence_full(self):
        self.assertEqual(self.r.route({"task_type": "inspect", "confidence": 0.2}), "full")

    def test_describe_metadata(self):
        d = self.r.describe()
        self.assertEqual(d["name"], "fenliu")
        self.assertEqual(d["stage"], "m2")
        self.assertIn("cache", d["routes"])


if __name__ == "__main__":
    unittest.main()
