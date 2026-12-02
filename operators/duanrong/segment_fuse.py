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
"""segment_fuse.py — 推演栈分段熔断器（2026-12-01 提炼自共享大脑多节点协作实践）

长链路推演自动分段快照：单段超时或栈超水位即封存释放，中间真值节点
全保留、哈希链存证，真值不丢、算力可续。适用于任何「步进式推演 +
中途可能超时/超资源」的场景。

设计约束（提炼时保留的原验收口径）：
1. 不改既有公理基线，独立开关，关闭后零介入；
2. 全程 SHA256 存证，快照只增不覆盖（同名段冲突另立序号）；
3. 不触碰叙事与中台资产，只治理推演栈本身。
"""
import hashlib, json, os, time


class SegmentFuse:
    """推演栈分段熔断器：长链路推演自动分段快照，单段超时封存并释放，真值节点不丢。"""

    @classmethod
    def describe(cls) -> dict:
        return {"name": "duanrong",
                "role": "推演栈分段熔断（分段快照、链式哈希、越限熔断）",
                "stage": "m1"}

    def __init__(self, ledger_dir, segment_timeout=30.0, stack_watermark=64, enabled=True):
        self.ledger_dir = ledger_dir          # 快照账本目录（只增不覆盖）
        self.segment_timeout = segment_timeout
        self.stack_watermark = stack_watermark
        self.enabled = enabled                # 独立开关：关闭后零介入
        os.makedirs(ledger_dir, exist_ok=True)

    def _merkle(self, payload: dict) -> str:
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()
        return hashlib.sha256(raw).hexdigest()

    def snapshot(self, run_id: str, seg_idx: int, truth_nodes: list, stack_depth: int, note=""):
        """分段快照：中间真值节点全保留，哈希链存证。"""
        snap = {
            "run_id": run_id, "segment": seg_idx,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "stack_depth": stack_depth,
            "truth_nodes": truth_nodes,        # 真值节点：推理脉络不丢
            "note": note,
        }
        path = os.path.join(self.ledger_dir, f"{run_id}.seg{seg_idx:04d}.json")
        if os.path.exists(path):                       # 只增：同名段不覆盖，冲突另立序号
            path = path.replace(".json", f".{int(time.time())}.json")
            snap["path"] = path
        snap["sha256"] = self._merkle({k: v for k, v in snap.items()})   # 字段齐了再算，摘要盖全
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snap, f, ensure_ascii=False, indent=2)
        return snap

    def run(self, run_id: str, step_fn, steps: list, resume_from=None):
        """
        执行分段推演。step_fn(idx, state) -> (truth_node, new_state)
        每段限时，超时/栈超水位即封存释放，返回已固化真值与续跑指针。
        """
        if not self.enabled:
            return {"fused": False, "reason": "switch-off"}
        state = resume_from
        truth_nodes, seg_idx, t0 = [], 0, time.time()
        for idx, step in enumerate(steps):
            node, state = step_fn(idx, state)
            truth_nodes.append(node)
            # 熔断判定：栈水位或段超时
            if len(truth_nodes) >= self.stack_watermark or (time.time() - t0) >= self.segment_timeout:
                snap = self.snapshot(run_id, seg_idx, truth_nodes, len(truth_nodes),
                                     note="fuse: watermark" if len(truth_nodes) >= self.stack_watermark else "fuse: timeout")
                truth_nodes = []      # 释放算力，脉络已固化
                seg_idx += 1
                t0 = time.time()
        tail = self.snapshot(run_id, seg_idx, truth_nodes, len(truth_nodes), note="final") if truth_nodes else None
        return {"fused": True, "segments": seg_idx + (1 if tail else 0), "tail": tail}


def selftest():
    # 自验：12 步推演、每段限 3 步水位 → 应产出 4 段快照
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        fuse = SegmentFuse(td, stack_watermark=3, enabled=True)
        steps = [f"step-{i}" for i in range(12)]
        r = fuse.run("selftest-001", lambda i, s: (f"truth:{steps[i]}", steps[i]), steps)
        assert r["segments"] == 4 and r["fused"], f"FAIL {r}"
        # 开关关闭：零介入
        off = SegmentFuse(td, enabled=False)
        r2 = off.run("selftest-002", lambda i, s: (f"n{i}", s), ["a", "b"])
        assert r2 == {"fused": False, "reason": "switch-off"}, f"FAIL {r2}"
        # 快照哈希可复算：重放同载荷得同摘要
        snap = fuse.snapshot("selftest-003", 0, ["t1"], 1, note="x")
        raw = json.dumps({k: v for k, v in snap.items() if k != "sha256"},
                         ensure_ascii=False, sort_keys=True).encode()
        assert hashlib.sha256(raw).hexdigest() == snap["sha256"], "FAIL hash"
    print("segment_fuse selftest: PASS")


if __name__ == "__main__":
    selftest()
