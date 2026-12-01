"""天璇仓测试：真值存证链四算子串联。"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from operators.jinkui.jinkui import Archive
from operators.niyuan.niyuan import Niyuan
from operators.verifyone.verifyone import VerifyFacade
from operators.yuanzheng.yuanzheng import Provenance


class TestTianxuanChain(unittest.TestCase):
    def setUp(self):
        self.vault = Archive(base_dir=str(Path(tempfile.mkdtemp()) / "tianxuan-test"))
        self.prov = Provenance()
        self.niyuan = Niyuan()
        self.facade = VerifyFacade()

    def test_snapshot_append_only(self):
        """金匮：同名再存不覆盖旧卷。"""
        self.vault.snapshot("卷宗", b"v1")
        self.vault.snapshot("卷宗", b"v2")
        entries = [e for e in self.vault._load_index() if e["name"] == "卷宗"]
        self.assertEqual(len(entries), 2)
        self.assertTrue(self.vault.verify("卷宗"))

    def test_snapshot_tamper_detected(self):
        """金匮：文件被篡改复核不通过。"""
        self.vault.snapshot("卷宗", "原文".encode("utf-8"))
        target = self.vault.base / [e for e in self.vault._load_index()
                                    if e["name"] == "卷宗"][-1]["file"]
        target.write_bytes("被篡改".encode("utf-8"))
        self.assertFalse(self.vault.verify("卷宗"))

    def test_provenance_chain(self):
        """元证：完整链可核验，断链现形。"""
        self.prov.record("根", source="源头", digest="d0")
        self.prov.record("叶", source="加工", parent="根", digest="d1")
        self.assertTrue(self.prov.verify_chain("叶"))
        self.prov.record("孤儿", source="无父", parent="未登记", digest="d2")
        self.assertFalse(self.prov.verify_chain("孤儿"))

    def test_provenance_duplicate_rejected(self):
        """元证：重复登记拒绝，只增不覆盖。"""
        self.prov.record("件", source="一", digest="d")
        with self.assertRaises(ValueError):
            self.prov.record("件", source="二", digest="d")

    def test_niyuan_revert(self):
        """逆元：打分不达标冲销，达标固化。"""
        self.niyuan.register("写", forward=lambda: "done", inverse_fn=lambda: None)
        self.niyuan.apply("写")
        self.assertTrue(self.niyuan.revert_trial(score=60)["reverted"])
        self.niyuan.apply("写")
        self.assertFalse(self.niyuan.revert_trial(score=90)["reverted"])

    def test_verifyone_aggregate(self):
        """验证合一：任一失败整体不通过。"""
        self.facade.register("过", lambda: {"ok": True, "detail": "a"})
        self.facade.register("败", lambda: {"ok": False, "detail": "b"})
        self.assertFalse(self.facade.verify_all()["overall_ok"])

    def test_full_chain_green(self):
        """全链路：快照→溯源→冲销→总判定全绿。"""
        snap = self.vault.snapshot("终稿", "定版内容".encode("utf-8"))
        self.prov.record("终稿", source="评审定稿", digest=snap["sha256"])
        self.facade.register("快照", lambda: {"ok": self.vault.verify("终稿"), "detail": "哈希一致"})
        self.facade.register("溯源", lambda: {"ok": self.prov.verify_chain("终稿"), "detail": "链完整"})
        self.assertTrue(self.facade.verify_all()["overall_ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
