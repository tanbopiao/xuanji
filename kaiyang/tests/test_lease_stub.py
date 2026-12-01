"""开阳领导租约接口桩测试：形状校验、fail-closed、脱敏把关。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from kaiyang.lease import (
    LeaseRecord,
    LeaseStub,
    LeaseView,
    validate_lease,
    validate_view,
)


class TestLeaseStub(unittest.TestCase):
    def test_lease_shape_ok(self):
        """合法租约行通过。"""
        ok, problems = validate_lease(
            LeaseRecord(scope="weekly-report", holder_ref="INSTANCE_REF_A",
                        epoch=1, ttl_seconds=60)
        )
        self.assertTrue(ok)
        self.assertEqual(problems, ())

    def test_lease_rejects_real_instance_feature(self):
        """持有者/竞争对象带实值特征（协议头/端口/路径/@）即拒。"""
        for bad in ("http://host", "host-1:12345", "a/b", "has space", "me@host"):
            ok, _ = validate_lease(
                LeaseRecord(scope="s", holder_ref=bad)
            )
            self.assertFalse(ok, bad)
            ok, _ = validate_lease(
                LeaseRecord(scope=bad, holder_ref="H")
            )
            self.assertFalse(ok, bad)

    def test_lease_rejects_blank_and_bad_numbers(self):
        """空引用名、非正代数、非正租期均被拒。"""
        ok, problems = validate_lease(
            LeaseRecord(scope="", holder_ref="", epoch=0, ttl_seconds=0)
        )
        self.assertFalse(ok)
        self.assertEqual(len(problems), 4)

    def test_view_shape(self):
        """观测视图：空竞争对象、负代数被拒。"""
        ok, _ = validate_view(LeaseView(scope="s", epoch=3))
        self.assertTrue(ok)
        ok, problems = validate_view(LeaseView(scope="", epoch=-1))
        self.assertFalse(ok)
        self.assertEqual(len(problems), 2)

    def test_stub_fail_closed(self):
        """桩上一切真实抢约调用一律 NotImplementedError。"""
        stub = LeaseStub()
        lease = LeaseRecord(scope="s", holder_ref="H")
        for call in (
            lambda: stub.acquire(lease),
            lambda: stub.renew("s", "H"),
            lambda: stub.held("s", "H"),
            lambda: stub.current("s"),
            lambda: stub.release("s", "H"),
        ):
            with self.assertRaises(NotImplementedError):
                call()


if __name__ == "__main__":
    unittest.main()
