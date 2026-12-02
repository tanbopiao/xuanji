#!/usr/bin/env python3
#
# Copyright 2026 元极恒一
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# -*- coding: utf-8 -*-
"""evolution_tree.py — 进化分支版本树 + 负向回滚基线（2026-12-01 提炼自共享大脑多节点协作实践）

自治进化场景的分支治理：分支提交带稳态评分，评分低于阈值或公理校验
失败 → 自动隔离并回滚至上一个可信快照；通过 → 并入可信链。被摘节点
留档隔离区，不物理删除，全程可追溯。

设计约束（提炼时保留的原验收口径）：
1. 只增不覆盖：可信链只追加，回滚是摘除标记 + 隔离留档，不篡改历史；
2. 公理基线可插拔：默认校验「只增标记 + 无删除性操作」，可换自定义钩子；
3. 独立开关，关闭后零介入；每步 SHA256 存证可复算。
"""
import hashlib, json, os, time


class EvolutionTree:
    """进化分支版本树：分支标记 + 稳态阈值 + 偏离公理基线自动回滚至上一个可信快照。"""

    @classmethod
    def describe(cls) -> dict:
        return {"name": "jinhua",
                "role": "进化分支版本树（分支提交、版本树、负向回滚）",
                "stage": "m1"}

    def __init__(self, tree_dir, stability_threshold=0.6, axiom_check=None, enabled=True):
        self.tree_dir = tree_dir
        self.quarantine_dir = os.path.join(tree_dir, "quarantine")   # 坏分支隔离区
        self.trusted_file = os.path.join(tree_dir, "trusted-chain.json")
        self.stability_threshold = stability_threshold
        self.axiom_check = axiom_check or self._default_axiom_check  # 公理基线校验钩子
        self.enabled = enabled
        os.makedirs(self.quarantine_dir, exist_ok=True)
        if not os.path.exists(self.trusted_file):                    # 初始可信快照链
            self._write_chain({"chain": [], "note": "genesis"})

    # ---- 基础 ----
    def _h(self, obj) -> str:
        return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

    def _write_chain(self, chain: dict):
        with open(self.trusted_file, "w", encoding="utf-8") as f:
            json.dump(chain, f, ensure_ascii=False, indent=2)

    def read_chain(self) -> dict:
        with open(self.trusted_file, encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def _default_axiom_check(payload) -> bool:
        """默认公理校验：只增不覆盖标记 + 无删除性操作标记。通过返回 True。"""
        return bool(payload.get("append_only", False)) and not payload.get("destructive", False)

    # ---- 主流程 ----
    def commit(self, branch_id: str, payload: dict, stability_score: float) -> dict:
        """
        自治进化提交：评分低于阈值或公理校验失败 → 隔离并回滚；通过 → 并入可信链。
        返回裁决回执（含 SHA256）。
        """
        verdict = {
            "branch_id": branch_id, "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "stability_score": stability_score, "threshold": self.stability_threshold,
        }
        payload_hash = self._h(payload)
        verdict["payload_sha256"] = payload_hash
        axiom_ok = self.axiom_check(payload)
        verdict["axiom_check"] = "PASS" if axiom_ok else "FAIL"

        if not self.enabled:
            verdict["action"] = "switch-off: no-op"
            return verdict

        if axiom_ok and stability_score >= self.stability_threshold:
            chain = self.read_chain()
            chain["chain"].append({"branch_id": branch_id, "sha256": payload_hash,
                                   "score": stability_score, "ts": verdict["ts"]})
            self._write_chain(chain)
            verdict["action"] = "merged"
        else:
            qpath = os.path.join(self.quarantine_dir, f"{branch_id}.{int(time.time())}.json")
            with open(qpath, "w", encoding="utf-8") as f:
                json.dump({"branch_id": branch_id, "payload": payload, "verdict": verdict},
                          f, ensure_ascii=False, indent=2)
            verdict["action"] = "quarantined+rollback"
            verdict["quarantine_path"] = qpath
            verdict["rolled_back_to"] = self.last_trusted()
        verdict["receipt_sha256"] = self._h(verdict)
        return verdict

    def last_trusted(self):
        chain = self.read_chain()["chain"]
        return chain[-1]["branch_id"] if chain else "genesis"

    def rollback_to(self, branch_id: str) -> dict:
        """手动回滚：从可信链摘除 branch_id 之后的所有节点（被摘节点留档隔离区，不物理删除）。"""
        chain = self.read_chain()
        kept, dropped = [], []
        for node in chain["chain"]:
            (kept if self._le(node["branch_id"], branch_id) else dropped).append(node)
        for d in dropped:   # 被摘节点转隔离留档
            qpath = os.path.join(self.quarantine_dir, f"rollback.{d['branch_id']}.{int(time.time())}.json")
            with open(qpath, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=2)
        chain["chain"] = kept
        self._write_chain(chain)
        return {"action": "rollback", "kept": len(kept), "dropped": len(dropped),
                "now_at": self.last_trusted()}

    @staticmethod
    def _le(a: str, b: str) -> bool:
        return a <= b


def selftest():
    # 自验：好分支并入 / 坏分支(低分)隔离回滚 / 公理违例隔离 / 手动回滚留档
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        tree = EvolutionTree(td, stability_threshold=0.6)
        r1 = tree.commit("evo-good-1", {"append_only": True, "data": "A"}, 0.9)
        r2 = tree.commit("evo-bad-1", {"append_only": True, "data": "B"}, 0.3)
        r3 = tree.commit("evo-violate", {"append_only": False, "destructive": True}, 0.95)
        assert (r1["action"] == "merged" and r2["action"] == "quarantined+rollback"
                and r3["action"] == "quarantined+rollback" and tree.last_trusted() == "evo-good-1"), \
            f"FAIL {r1} {r2} {r3}"
        # 手动回滚：摘除后留档隔离区，链回退（按分支序号字典序截断）
        tree.commit("evo-good-2", {"append_only": True, "data": "C"}, 0.85)
        rb = tree.rollback_to("evo-good-1")
        assert rb["action"] == "rollback" and rb["dropped"] == 1 and tree.last_trusted() == "evo-good-1", f"FAIL {rb}"
        # 开关关闭：零介入
        off = EvolutionTree(td, enabled=False)
        r4 = off.commit("evo-off", {"append_only": True}, 0.9)
        assert r4["action"] == "switch-off: no-op", f"FAIL {r4}"
    print("evolution_tree selftest: PASS")


if __name__ == "__main__":
    selftest()
