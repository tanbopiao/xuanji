import unittest

from piaoyi import DriftMetric, cos, d_old, d_new


VECS = {
    "doc-0": [-0.3523, -0.6983, 0.3019, -0.8551, 0.0718, -0.2686, -0.884, 0.0149],
    "doc-1": [-0.925, -0.1327, -0.8603, -0.8186, -0.151, 0.6537, -0.7524, -0.5535],
    "doc-2": [0.2549, 0.8954, 0.1542, -0.2066, 0.9525, -0.9068, 0.7169, -0.4208],
    "doc-3": [-0.7115, -0.7644, -0.383, 0.6323, -0.6385, 0.1632, 0.2778, -0.2552],
    "doc-4": [0.0955, -0.8744, -0.8808, -0.5881, 0.3608, -0.1448, -0.3717, 0.1711],
    "doc-5": [-0.0936, -0.4005, 0.5888, 0.398, -0.5118, 0.1488, 0.0504, 0.7503],
}


class T(unittest.TestCase):
    def setUp(self):
        self.m = DriftMetric()

    def test_measure_runs_on_sample(self):
        r = self.m.measure(VECS)
        self.assertTrue(r["ok"])
        self.assertEqual(r["sample_vectors"], 6)
        props = r["properties"]
        self.assertEqual(props["non_negative"]["new_violations"], 0)
        self.assertEqual(props["symmetry"]["new_violations"], 0)
        self.assertEqual(props["triangle_inequality"]["new_violations"], 0)

    def test_too_few_vectors(self):
        r = self.m.measure({"a": [1, 0], "b": [0, 1]})
        self.assertFalse(r["ok"])

    def test_identical_vector_zero_distance(self):
        v = [1.0, 2.0, 3.0]
        self.assertAlmostEqual(d_new(v, v), 0.0, places=6)
        self.assertAlmostEqual(d_old(v, v), 0.0, places=6)

    def test_cosine_bounds(self):
        self.assertAlmostEqual(cos([1, 0], [1, 0]), 1.0, places=6)
        self.assertAlmostEqual(cos([1, 0], [0, 1]), 0.0, places=6)

    def test_describe_metadata(self):
        d = self.m.describe()
        self.assertEqual(d["name"], "piaoyi")
        self.assertEqual(len(d["axioms"]), 3)


if __name__ == "__main__":
    unittest.main()
