"""玉衡 L5 联邦记忆同步接口桩（op_012/013/014）。

蓝图所载 L5 联邦同步属体系内资产：涉及记忆网关内网端口与节点拓扑，
按提炼纪律只出接口桩与协议文档，不搬实现——候令后专项提炼。

本包只含三样东西：
- 接口约定（协议数据结构与函数签名）；
- 桩实现（真实拉取/合并/推送一律 NotImplementedError，fail-closed）；
- 形状校验器（纯协议层校验，不含任何内网端口、节点拓扑实值）。

协议文档见同目录 PROTOCOL.md。
"""

from yuheng.federation.federation_stub import (
    FederatedNode,
    SyncManifest,
    FederationStub,
    validate_node_ref,
    validate_manifest,
)

__all__ = [
    "FederatedNode",
    "SyncManifest",
    "FederationStub",
    "validate_node_ref",
    "validate_manifest",
]
