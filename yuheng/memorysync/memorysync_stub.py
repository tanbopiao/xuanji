"""玉衡记忆提案同步环接口桩——云端提案、本地入档、增量回传的读写闭环协议。

道统出处：同步环（云端探索班出记忆提案包 → 本地取号入档，只增不覆盖、
改前备份 → 增量回执下发云端，下一班引用增量）。
提炼纪律：云端路径、通道实值、取号器实现与台账文件实址属体系内档案，
一道不带出；本模块只给接口约定与形状校验，真实实现候令后专项提炼。

fail-closed：桩上一切真实同步调用一律 NotImplementedError；
桩不取号、不入档、不下发——只定协议形状与校验器。

五条铁律（协议层，实现方必须遵守）：
1. 云端只提案：云端只出提案包，不改本地正本；
2. 只增不覆盖：入档条目只追加，改前先备份；
3. 取号入册：每批入档先取连续号，一号一档，台账追加留痕；
4. 冲突裁决：提案与本地正本冲突按既定优先级裁决，
   裁不了的挂裁决单候人工，不静默改写；
5. 静默约定：无待入档提案时静默退出，不产生空档。
"""

import re
from dataclasses import dataclass
from typing import Any, Dict, Tuple

_STUB_MSG = (
    "玉衡记忆提案同步环为接口桩：真实同步依赖云端通道与档案实址，"
    "属体系内档案，按提炼纪律不随桩下发，候令后专项提炼。"
)

_FINGERPRINT_RE = re.compile(r"^[0-9a-f]{16}$")


class PackKind:
    """提案类型的协议刻度（只定刻度名，类型全集由实现方登记扩充）。

    finding  探索发现；decision  裁决口径；knowledge  知识沉淀。
    """

    FINDING = "finding"
    DECISION = "decision"
    KNOWLEDGE = "knowledge"


@dataclass(frozen=True)
class ProposalPack:
    """提案包的协议形状（只描述结构，不含内容实值与路径实值）。

    字段约定：
    - fingerprint: 提案指纹，16 位十六进制串（幂等去重依据）；
    - source_ref:  来源班次引用名（非班次实值）；
    - kind:        提案类型（PackKind 刻度或实现方登记名）；
    - content_ref: 提案内容引用名（非内容实值，原文属体系内档案）。
    """

    fingerprint: str
    source_ref: str
    kind: str
    content_ref: str = "UNSPECIFIED"


@dataclass(frozen=True)
class IngestReceipt:
    """入档回执的协议形状（只描述结构，不含档案实址）。

    字段约定：
    - entry_no:   入档号（连续取号，正整数）；
    - pack_count: 本批入档包数，非负整数；
    - feed_ref:   增量回执引用名（非回执实值）；
    - conflicts:  未裁决冲突指纹元组（裁不了的挂裁决单，不静默改写）。
    """

    entry_no: int
    pack_count: int
    feed_ref: str = "UNSPECIFIED"
    conflicts: Tuple[str, ...] = ()


def validate_pack(pack: ProposalPack) -> Tuple[bool, Tuple[str, ...]]:
    """校验提案包形状。返回 (是否合法, 问题列表)。

    只查协议形状：指纹须为 16 位十六进制；来源与类型非空；
    内容只收引用名，出现路径分隔、协议头等实值特征即拒。
    """
    problems = []
    if not _FINGERPRINT_RE.match(pack.fingerprint or ""):
        problems.append("fingerprint 须为 16 位十六进制")
    if not pack.source_ref.strip():
        problems.append("source_ref 为空")
    elif any(m in pack.source_ref for m in ("/", ":", " ")):
        problems.append("source_ref 含实值特征，须为引用名")
    if not pack.kind.strip():
        problems.append("kind 为空")
    if any(m in pack.content_ref for m in ("/", ":", " ")):
        problems.append("content_ref 含实值特征，须为引用名")
    return (len(problems) == 0, tuple(problems))


def validate_receipt(receipt: IngestReceipt) -> Tuple[bool, Tuple[str, ...]]:
    """校验入档回执形状：号须为正整数，包数非负，冲突指纹合法。"""
    problems = []
    if not isinstance(receipt.entry_no, int) or receipt.entry_no <= 0:
        problems.append("entry_no 须为正整数")
    if not isinstance(receipt.pack_count, int) or receipt.pack_count < 0:
        problems.append("pack_count 须为非负整数")
    for fp in receipt.conflicts:
        if not _FINGERPRINT_RE.match(fp or ""):
            problems.append("冲突指纹须为 16 位十六进制")
    return (len(problems) == 0, tuple(problems))


class MemorySyncStub:
    """记忆提案同步环桩：只定接口，真实同步一律 NotImplementedError。

    - fetch_packs()：取回云端待入档提案包（无包则静默，铁律五）；
    - ingest(packs)：取号入档——一号一档、只增不覆盖、改前备份
      （铁律二、三），冲突按优先级裁决，裁不了的挂裁决单（铁律四）；
    - publish_feed(receipt)：增量回执下发云端，下一班引用（闭环收口）。
    """

    def fetch_packs(self) -> Tuple[ProposalPack, ...]:
        raise NotImplementedError(_STUB_MSG)

    def ingest(self, packs: Tuple[ProposalPack, ...]) -> IngestReceipt:
        raise NotImplementedError(_STUB_MSG)

    def publish_feed(self, receipt: IngestReceipt) -> None:
        raise NotImplementedError(_STUB_MSG)
