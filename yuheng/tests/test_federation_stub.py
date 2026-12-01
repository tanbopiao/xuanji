"""玉衡 L5 联邦同步接口桩测试：形状校验、fail-closed、脱敏把关。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuheng.federation import (
    FederatedNode,
    FederationStub,
    SyncManifest,
    validate_manifest,
    validate_node_ref,
)


class TestFederationStub(unittest.TestCase):
    def test_node_ref_shape_ok(self):
        """合法节点登记通过。"""
        node = FederatedNode(node_id="n1", endpoint_ref="CONF_KEY_A", role="peer")
        ok, problems = validate_node_ref(node)
        self.assertTrue(ok)
        self.assertEqual(problems, ())

    def test_node_ref_rejects_real_address(self):
        """端点引用名带实值地址特征（协议头/端口/路径）即拒。"""
        for bad in ("http://host", "host:9120", "a/b", "has space"):
            ok, _ = validate_node_ref(
                FederatedNode(node_id="n1", endpoint_ref=bad, role="peer")
            )
            self.assertFalse(ok, bad)

    def test_node_ref_rejects_blank(self):
        """空标识、空引用名、空角色均被拒。"""
        ok, problems = validate_node_ref(FederatedNode(node_id="", endpoint_ref=" ", role=""))
        self.assertFalse(ok)
        self.assertEqual(len(problems), 3)

    def test_manifest_shape(self):
        """清单形状：合法通过；坏节点、负序号、坏模式、坏条目均被拒。"""
        node = FederatedNode(node_id="n1", endpoint_ref="CONF_KEY_A")
        ok, problems = validate_manifest(
            SyncManifest(node=node, baseline_seq=3, items=("it1",), mode="pull")
        )
        self.assertTrue(ok)
        self.assertEqual(problems, ())

        ok, problems = validate_manifest(
            SyncManifest(node=node, baseline_seq=-1, items=("",), mode="sync")
        )
        self.assertFalse(ok)
        self.assertEqual(len(problems), 3)

    def test_stub_fail_closed(self):
        """桩上拉取/合并/推送恒拒（fail-closed）。"""
        stub = FederationStub()
        manifest = SyncManifest(node=FederatedNode(node_id="n1", endpoint_ref="K"))
        with self.assertRaises(NotImplementedError):
            stub.pull(manifest)
        with self.assertRaises(NotImplementedError):
            stub.merge({}, {})
        with self.assertRaises(NotImplementedError):
            stub.push(manifest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
