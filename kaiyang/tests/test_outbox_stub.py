"""开阳通知暂存接口桩测试：形状校验、fail-closed、脱敏把关。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from kaiyang.outbox import (
    BackoffPolicy,
    OutboxRecord,
    OutboxStatus,
    OutboxStub,
    validate_backoff,
    validate_record,
)


class TestOutboxStub(unittest.TestCase):
    def test_record_shape_ok(self):
        """合法暂存行通过。"""
        ok, problems = validate_record(
            OutboxRecord(event="weekly_report_ready", provider="dingtalk_ref",
                         target="group_ref", biz_id="BIZ-1", payload_ref="PAYLOAD_REF")
        )
        self.assertTrue(ok)
        self.assertEqual(problems, ())

    def test_record_rejects_real_channel_feature(self):
        """通道/目标带实值特征（协议头/端口/路径/@）即拒。"""
        for bad in ("https://hook", "host:9120", "a/b", "has space", "someone@somewhere"):
            ok, _ = validate_record(
                OutboxRecord(event="e", provider=bad, target="t", biz_id="b")
            )
            self.assertFalse(ok, bad)
            ok, _ = validate_record(
                OutboxRecord(event="e", provider="p", target=bad, biz_id="b")
            )
            self.assertFalse(ok, bad)

    def test_record_rejects_blank_and_bad_status(self):
        """空四元组、非法刻度、负次数均被拒。"""
        ok, problems = validate_record(
            OutboxRecord(event="", provider="", target="", biz_id="",
                         status="pending", attempt_count=-1)
        )
        self.assertFalse(ok)
        self.assertEqual(len(problems), 6)

    def test_status_scale(self):
        """状态刻度四态齐全。"""
        self.assertEqual({s.value for s in OutboxStatus},
                         {"pending", "sending", "sent", "dead"})

    def test_backoff_shape(self):
        """退避档位须严格递增正整数，死信出口不可关闭。"""
        ok, _ = validate_backoff(BackoffPolicy(steps=(1, 5, 30)))
        self.assertTrue(ok)
        for bad in ((5, 1), (1, 1), (0, 5), (-1, 5)):
            ok, _ = validate_backoff(BackoffPolicy(steps=bad))
            self.assertFalse(ok, bad)
        ok, problems = validate_backoff(BackoffPolicy(steps=(1,), dead_after=False))
        self.assertFalse(ok)
        self.assertIn("死信出口不可关闭", problems[0])

    def test_stub_fail_closed(self):
        """桩上一切真实投递调用一律 NotImplementedError。"""
        stub = OutboxStub()
        rec = OutboxRecord(event="e", provider="p", target="t", biz_id="b")
        for call in (
            lambda: stub.enqueue(rec),
            lambda: stub.claim_batch(),
            lambda: stub.mark_sent(1),
            lambda: stub.mark_failed(1, "ERR_REF"),
            lambda: stub.dead_summary(),
            lambda: stub.run_worker(lambda row: None, once=True),
        ):
            with self.assertRaises(NotImplementedError):
                call()


if __name__ == "__main__":
    unittest.main()
