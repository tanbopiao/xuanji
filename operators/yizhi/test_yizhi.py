import unittest
from yizhi import IndexConsistency


TOPO = {"layers": [
    {"name": "truth", "operators": [
        {"op_id": "OP-01", "permissions": ["readonly"]},
        {"op_id": "OP-02", "permissions": ["internal"]},
    ]}
]}

INDEX = {"operators": [
    {"op_id": "OP-01", "tags": ["dedup", "readonly"], "permissions": ["readonly"], "layer": "truth"},
    {"op_id": "OP-02", "tags": ["classify", "internal"], "permissions": ["internal"], "layer": "truth"},
], "by_tag": {"dedup": ["OP-01"], "readonly": ["OP-01"],
              "classify": ["OP-02"], "internal": ["OP-02"]},
    "by_permission": {"readonly": ["OP-01"], "internal": ["OP-02"]}}


class T(unittest.TestCase):
    def setUp(self):
        self.gate = IndexConsistency()

    def test_consistent_passes(self):
        r = self.gate.check(TOPO, INDEX)
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["issues"], [])
        self.assertEqual(r["coverage"]["operators"], 2)

    def test_extra_operator_fails(self):
        idx = json_loads(INDEX)
        idx["operators"].append({"op_id": "OP-09", "tags": ["x"], "permissions": ["readonly"], "layer": "truth"})
        r = self.gate.check(TOPO, idx)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertTrue(any("多余算子" in i for i in r["issues"]))

    def test_dangling_tag_fails(self):
        idx = json_loads(INDEX)
        idx["by_tag"]["ghost"] = ["OP-99"]
        r = self.gate.check(TOPO, idx)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertTrue(any("悬挂标签" in i for i in r["issues"]))

    def test_invalid_permission_fails(self):
        topo = json_loads(TOPO)
        idx = json_loads(INDEX)
        idx["operators"][0]["permissions"] = ["admin"]
        r = self.gate.check(topo, idx)
        self.assertEqual(r["verdict"], "FAIL")

    def test_describe_metadata(self):
        d = self.gate.describe()
        self.assertEqual(d["name"], "yizhi")
        self.assertEqual(len(d["checks"]), 4)


def json_loads(obj):
    import copy
    return copy.deepcopy(obj)


if __name__ == "__main__":
    unittest.main()
