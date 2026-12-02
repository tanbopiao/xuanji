#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""照胆·可复算判定 —— 道统算子谱（zhaodan）

道统出处：《照胆·可复算判定规范 v1.0》（tianquan/）T1–T5：判定可照验——任何持有留存事件与规则包的第三方，重算结论必须与原判一致。
工程映射：T1 判定记录六要素缺一即拒入链；T2 链式锚定、链头可外发存证；T3 规则包内容寻址＋确定性重放；T4 结论比对与失败归因（版本不符/环境非确定/结论不符）。
生长纪律：本地生长自由；推送远端需维护者发令。
"""
import argparse
import hashlib
import json

REQUIRED_FIELDS = (
    "input_ref", "rulepack_id", "rulepack_version",
    "component_version", "verdict", "verdict_time",
)
GENESIS = "0" * 64


def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def record_hash(prev_hash: str, record: dict) -> str:
    return hashlib.sha256((prev_hash + canonical(record)).encode("utf-8")).hexdigest()


class VerdictChain:
    """判定哈希链：T1 缺要素即拒入链；T2 链式锚定，链头定期外发。"""

    def describe(self) -> dict:
        return {"name": "zhaodan",
                "role": "可复算判定（照胆T1-T5：判定入链/锚定/离线重放/归因）",
                "stage": "m1"}

    def __init__(self):
        self.records = []
        self.head = GENESIS

    def append(self, record: dict) -> str:
        missing = [f for f in REQUIRED_FIELDS if not record.get(f)]
        if missing:
            raise ValueError("不可复算判定：缺要素 " + ",".join(missing))
        self.head = record_hash(self.head, record)
        self.records.append({"record": dict(record), "hash": self.head})
        return self.head

    def anchor(self) -> dict:
        """T2 链头外发锚定件（时间戳/外部存证由调用方接续）。"""
        return {"head": self.head, "length": len(self.records)}

    def verify(self) -> dict:
        """全链重算：任何一环被篡改即可发现。"""
        h = GENESIS
        for item in self.records:
            h = record_hash(h, item["record"])
            if h != item["hash"]:
                return {"ok": False, "broken_at": item["record"].get("verdict_time")}
        return {"ok": True, "head": h, "length": len(self.records)}


class RulePack:
    """内容寻址规则包（T3：版本不可变）。演示级确定性引擎：规则表按子串匹配取首个命中动作。"""

    def __init__(self, rules: dict, version: str):
        self.rules = dict(rules)
        self.version = version
        self.content_id = hashlib.sha256(canonical(rules).encode("utf-8")).hexdigest()[:16]

    def evaluate(self, input_ref: str) -> str:
        verdict = "allow"
        for pattern, action in self.rules.items():
            if pattern in input_ref:
                verdict = action
                break
        return verdict


def replay(record: dict, rulepack: RulePack, env: dict = None) -> dict:
    """T3/T4 离线重放：同版本规则包在独立环境重算结论并比对，失败逐项归因。"""
    if record.get("rulepack_version") != rulepack.version:
        return {"consistent": False, "cause": "rulepack_version_mismatch"}
    if env and env.get("nondeterministic"):
        return {"consistent": False, "cause": "environment_nondeterministic"}
    verdict = rulepack.evaluate(record["input_ref"])
    consistent = verdict == record["verdict"]
    return {
        "consistent": consistent,
        "replayed": verdict,
        "cause": None if consistent else "verdict_mismatch",
    }


def main():
    ap = argparse.ArgumentParser(description="照胆·可复算判定算子")
    ap.add_argument("--demo", action="store_true", help="跑一遍入链-锚定-重放演示")
    args = ap.parse_args()
    if not args.demo:
        ap.print_help()
        return
    chain = VerdictChain()
    pack = RulePack({"身份证": "block", "密码": "block"}, "v1")
    r1 = {"input_ref": "用户上传身份证.jpg", "rulepack_id": "demo", "rulepack_version": "v1",
          "component_version": "0.1", "verdict": "block", "verdict_time": "2026-12-01T00:00:00+08:00"}
    chain.append(r1)
    print("链头锚定件：", json.dumps(chain.anchor(), ensure_ascii=False))
    print("全链重算：", json.dumps(chain.verify(), ensure_ascii=False))
    print("离线重放：", json.dumps(replay(r1, pack), ensure_ascii=False))
    print("版本不符重放：", json.dumps(
        replay(r1, RulePack(pack.rules, "v2")), ensure_ascii=False))


if __name__ == "__main__":
    main()
