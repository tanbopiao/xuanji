"""玉衡记忆提案同步环接口桩测试：形状校验、fail-closed、脱敏把关。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuheng.memorysync import (
    IngestReceipt,
    MemorySyncStub,
    PackKind,
    ProposalPack,
    validate_pack,
    validate_receipt,
)


class TestMemorySyncStub(unittest.TestCase):
    def test_pack_shape_ok(self):
        """合法提案包通过。"""
        ok, problems = validate_pack(
            ProposalPack(fingerprint="0123456789abcdef", source_ref="EXPLORE_SHIFT_7",
                         kind=PackKind.FINDING, content_ref="PACK_BODY_REF")
        )
        self.assertTrue(ok)
        self.assertEqual(problems, ())

    def test_pack_rejects_bad_fingerprint(self):
        """指纹非 16 位十六进制即拒。"""
        for bad in ("", "xyz", "0123456789ABCDEF", "0123456789abcdeff", "0123456789abcde"):
            ok, _ = validate_pack(
                ProposalPack(fingerprint=bad, source_ref="S", kind="finding")
            )
            self.assertFalse(ok, bad)

    def test_pack_rejects_real_value_feature(self):
        """来源/内容带实值特征（路径分隔/协议头/空白）即拒。"""
        for bad in ("/root/ops/x", "https://x", "a b", "host:1"):
            ok, _ = validate_pack(
                ProposalPack(fingerprint="0123456789abcdef", source_ref=bad, kind="k")
            )
            self.assertFalse(ok, bad)
            ok, _ = validate_pack(
                ProposalPack(fingerprint="0123456789abcdef", source_ref="S",
                             kind="k", content_ref=bad)
            )
            self.assertFalse(ok, bad)

    def test_pack_rejects_blank(self):
        """空来源、空类型被拒。"""
        ok, problems = validate_pack(
            ProposalPack(fingerprint="0123456789abcdef", source_ref="", kind=" ")
        )
        self.assertFalse(ok)
        self.assertEqual(len(problems), 2)

    def test_receipt_shape(self):
        """回执形状：合法通过；非法号、负包数、坏指纹被拒。"""
        ok, _ = validate_receipt(IngestReceipt(entry_no=1215, pack_count=5))
        self.assertTrue(ok)
        ok, problems = validate_receipt(
            IngestReceipt(entry_no=0, pack_count=-1, conflicts=("zz",))
        )
        self.assertFalse(ok)
        self.assertEqual(len(problems), 3)

    def test_stub_fail_closed(self):
        """桩上一切真实同步调用一律 NotImplementedError。"""
        stub = MemorySyncStub()
        pack = ProposalPack(fingerprint="0123456789abcdef", source_ref="S", kind="k")
        for call in (
            lambda: stub.fetch_packs(),
            lambda: stub.ingest((pack,)),
            lambda: stub.publish_feed(IngestReceipt(entry_no=1, pack_count=1)),
        ):
            with self.assertRaises(NotImplementedError):
                call()


if __name__ == "__main__":
    unittest.main()
