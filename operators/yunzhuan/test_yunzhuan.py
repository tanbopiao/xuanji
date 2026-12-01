import unittest
from yunzhuan import Deploy

class Recorder:
    """假执行器：只收集调用不真部署。"""
    def __init__(self):
        self.calls = []
    def __call__(self, step):
        self.calls.append((step["action"], step["target"]))

class T(unittest.TestCase):
    def test_illegal_manifest_rejected(self):
        d = Deploy()
        with self.assertRaises(ValueError):
            d.compile({"steps": []})
        with self.assertRaises(ValueError):
            d.compile({"steps": [{"action": "deploy"}]})          # 缺 target
        with self.assertRaises(ValueError):
            d.compile({"steps": ["不是字典"]})
        with self.assertRaises(ValueError):
            d.compile("不是清单")

    def test_plan_preserves_order(self):
        d = Deploy()
        m = {"steps": [
            {"action": "upload", "target": "gateway"},
            {"action": "restart", "target": "worker"},
            {"action": "health", "target": "status"},
        ]}
        plan = d.plan(m)
        self.assertEqual([s["action"] for s in plan], ["upload", "restart", "health"])

    def test_dry_run_call_order(self):
        d = Deploy()
        m = {"steps": [
            {"action": "upload", "target": "a"},
            {"action": "restart", "target": "b"},
        ]}
        rec = Recorder()
        calls = d.dry_run(m, rec)
        self.assertEqual(calls, [("upload", "a"), ("restart", "b")])
        self.assertEqual(calls, rec.calls)

    def test_rollback_reverse_order(self):
        d = Deploy()
        plan = [
            {"action": "upload", "target": "a", "rollback": "remove"},
            {"action": "restart", "target": "b"},
        ]
        rb = d.rollback(plan)
        self.assertEqual([s["target"] for s in rb], ["b", "a"])
        self.assertEqual(rb[0]["action"], "undo:restart")
        self.assertEqual(rb[1]["action"], "remove")

if __name__ == "__main__":
    unittest.main()
