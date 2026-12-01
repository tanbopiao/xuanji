"""左辅仓测试：接口工具链——内核缺口推导、MCP 只读边界、快照只增不覆盖。"""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import kernel.evolution as evolution

_MCP_SERVER_PATH = Path(__file__).resolve().parents[2] / "mcp" / "mcp_server.py"
_spec = importlib.util.spec_from_file_location("mcp_server", _MCP_SERVER_PATH)
mcp_server = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mcp_server)


def _fake_report():
    """构造一份盘点报告，覆盖五类缺口。"""
    return {
        "ts": "2026-12-01T00:00:00+08:00",
        "operators": [
            {"name": "甲", "core_file": None, "test_files": [], "import_ok": False,
             "import_note": "no module", "describe": None, "tests_ok": False},
            {"name": "乙", "core_file": "x.py", "test_files": ["t.py"],
             "import_ok": True, "import_note": None, "describe": None,
             "tests_ok": False},
            {"name": "丁", "core_file": "z.py", "test_files": ["t3.py"],
             "import_ok": True, "import_note": None, "describe": {"stage": "m1"},
             "tests_ok": False},
            {"name": "丙", "core_file": "y.py", "test_files": ["t2.py"],
             "import_ok": True, "import_note": None, "describe": {"stage": "m1"},
             "tests_ok": True},
        ],
        "xuangui": {"exists": True, "tests_ok": False, "tests_tail": "1 failed"},
        "suite": {"ok": False, "tail": "collect error"},
    }


class TestGapsDerivation(unittest.TestCase):
    def test_gap_kinds(self):
        """缺口推导：五类缺口逐项落名。"""
        gs = evolution.gaps(_fake_report())
        by_name = {}
        for g in gs:
            by_name.setdefault(g["name"], []).append(g["gap"])
        self.assertIn("核心文件缺失", by_name["甲"])
        self.assertIn("无用例文件（补 test_*.py）", by_name["甲"])
        self.assertTrue(any(g.startswith("导入失败") for g in by_name["甲"]))
        self.assertIn("缺 describe() 自述（stage 不可盘）", by_name["乙"])
        self.assertTrue(any(g.startswith("用例未全绿") for g in by_name["丁"]))
        self.assertTrue(any(g.startswith("谱外玄圭用例未全绿") for g in by_name["xuangui"]))
        self.assertTrue(any(g.startswith("根目录全量收集失败") for g in by_name["daotong-ops"]))

    def test_clean_report_no_gaps(self):
        """缺口推导：全绿报告零缺口。"""
        report = _fake_report()
        for op in report["operators"]:
            op.update(core_file="x.py", test_files=["t.py"], import_ok=True,
                      import_note=None, describe={"stage": "m1"}, tests_ok=True)
        report["xuangui"]["tests_ok"] = True
        report["suite"]["ok"] = True
        self.assertEqual(evolution.gaps(report), [])

    def test_xuangui_absent_no_gap(self):
        """缺口推导：谱外路径未落位时跳过，不记缺口（整改 20261201）。"""
        report = _fake_report()
        report["xuangui"] = {"exists": False, "tests_ok": False, "tests_tail": None}
        gs = evolution.gaps(report)
        self.assertFalse(any(g["name"] == "xuangui" for g in gs))


class TestMcpReadOnly(unittest.TestCase):
    def test_write_always_denied(self):
        """MCP 铁律：写类动作一律拒绝并提示需维护者发令。"""
        for action in ["清空账本", "删除快照", "推送远端"]:
            msg = mcp_server.daotong_write(action)
            self.assertIn("[拒绝]", msg)
            self.assertIn("需维护者发令", msg)

    def test_readonly_windows_exist(self):
        """MCP 三窗：盘点/测试/缺口三个只读窗口在位。"""
        for name in ["daotong_patrol", "daotong_test", "daotong_gaps"]:
            self.assertTrue(callable(getattr(mcp_server, name)))


class TestSnapshotAppendOnly(unittest.TestCase):
    def test_snapshot_append_only(self):
        """快照：JSON 落盘 + jsonl 台账追加，两次快照台账两行（只增不覆盖）。"""
        report = _fake_report()
        with tempfile.TemporaryDirectory() as tmp:
            old_dir = evolution.LEDGER_DIR
            evolution.LEDGER_DIR = tmp
            try:
                evolution.snapshot(report)
                evolution.snapshot(report)
            finally:
                evolution.LEDGER_DIR = old_dir
            lines = Path(tmp, "evolution-log.jsonl").read_text(
                encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 2)
            first, second = json.loads(lines[0]), json.loads(lines[1])
            self.assertEqual(first["ts"], second["ts"])
            self.assertEqual(first["operators"], 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
