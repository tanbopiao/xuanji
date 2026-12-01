"""玉衡记忆提案同步环接口桩（云端提案、本地入档、增量回传的读写闭环）。

同步环属体系内活资产：云端探索班出提案包、本地取号入档、增量回传，
按提炼纪律只出接口桩与协议文档，不搬实现——候令后专项提炼。

本包只含三样东西：
- 接口约定（协议数据结构与函数签名）；
- 桩实现（真实同步一律 NotImplementedError，fail-closed）；
- 形状校验器（纯协议层校验，不含任何云端路径与档案实址）。

协议文档见同目录 PROTOCOL.md。
"""

from yuheng.memorysync.memorysync_stub import (
    IngestReceipt,
    MemorySyncStub,
    PackKind,
    ProposalPack,
    validate_pack,
    validate_receipt,
)

__all__ = [
    "IngestReceipt",
    "MemorySyncStub",
    "PackKind",
    "ProposalPack",
    "validate_pack",
    "validate_receipt",
]
