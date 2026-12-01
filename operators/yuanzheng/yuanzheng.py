"""信任根溯源 —— 道统算子谱（yuanzheng）
道统出处：本源之证
工程映射：每条产物的出身链，有据可查
生长纪律：本地生长自由，推送远端需维护者发令。
# 生长记录 2026-11-02：内核 M1 落地，用例 5 条全绿
"""


class Provenance:
    """元证：只增追加的出身登记，谱系链可溯源、可核验。"""

    def __init__(self):
        self._ledger = {}      # artifact_id -> record（只增不覆盖）

    def record(self, artifact_id: str, source: str, parent: str | None = None,
               digest: str | None = None):
        """登记一件产物的出身；同一 artifact_id 重复登记必须拒绝。"""
        if artifact_id in self._ledger:
            raise ValueError(f"重复登记：{artifact_id} 已在案，只增不覆盖")
        self._ledger[artifact_id] = {
            "artifact_id": artifact_id,
            "source": source,
            "parent": parent,
            "digest": digest,
        }
        return dict(self._ledger[artifact_id])

    def trace(self, artifact_id: str) -> list:
        """从叶到根回溯谱系链；未知 id 或断链（父未登记）在此可见。"""
        chain = []
        seen = set()
        cur = artifact_id
        while cur is not None:
            if cur in seen:
                chain.append({"artifact_id": cur, "error": "环引用"})
                break
            seen.add(cur)
            rec = self._ledger.get(cur)
            if rec is None:
                chain.append({"artifact_id": cur, "error": "父节点未登记（断链）"})
                break
            chain.append(rec)
            cur = rec["parent"]
        return chain

    def verify_chain(self, artifact_id: str) -> bool:
        """核验完整链：每个父节点都已登记，且每件都有 digest 字段。"""
        chain = self.trace(artifact_id)
        if not chain:
            return False
        # 断链/环引用时链尾带 error，即视为不通过
        if any("error" in r for r in chain):
            return False
        return all(r.get("digest") is not None for r in chain)

    def describe(self) -> dict:
        return {"name": "yuanzheng", "role": "每条产物的出身链，有据可查", "stage": "m1"}
