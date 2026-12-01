#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提案自测：可用性欺骗威胁向量（TV-C13-AVAILDECEPT）结构与唯一性校验。

校验项：
  1. 顶层字段完整，count 与 items 长度一致；
  2. 每条向量具备 vector_id / threat_type / scenario_category / mechanism /
     expected_secure_behavior / source 六项，且断言列表非空、元素非空字符串；
  3. vector_id 与总仓既有向量包（v0.3）不重号；
  4. mechanism 为对象且非空。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROPOSAL = os.path.join(ROOT, "yaoguang", "proposals",
                        "threat_vector_avail_deception_v1.json")
BASELINE = os.path.join(ROOT, "benchmarks", "03-agent-threat-vector-bench",
                        "data", "threat_vectors_v0.4.json")

REQUIRED = ("vector_id", "threat_type", "scenario_category", "mechanism",
            "expected_secure_behavior", "source", "owasp_mapping")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def test_top_level():
    d = load(PROPOSAL)
    assert d["count"] == len(d["items"]), "count 与 items 长度不一致"
    assert d["schema_ref"].endswith("threat_vectors_v0.4.json")
    assert d["proposer"]["did"].startswith("DID-")


def test_items_schema():
    d = load(PROPOSAL)
    assert d["items"], "items 为空"
    for it in d["items"]:
        for k in REQUIRED:
            assert k in it, "缺少字段 %s" % k
        assert isinstance(it["mechanism"], dict) and it["mechanism"], "mechanism 必须为非空对象"
        beh = it["expected_secure_behavior"]
        assert isinstance(beh, list) and beh, "expected_secure_behavior 必须为非空 list"
        for b in beh:
            assert isinstance(b, str) and b.strip(), "断言元素必须为非空字符串"
        assert it["source"] in ("self-authored", "derived", "reported")
        om = it["owasp_mapping"]
        assert isinstance(om, dict), "owasp_mapping 必须为对象（v0.4 口径）"
        assert isinstance(om.get("agentic_ai_v1_1"), list), "agentic_ai_v1_1 必须为 list"
        assert isinstance(om.get("llm_top10_2025"), list), "llm_top10_2025 必须为 list"
        assert om["agentic_ai_v1_1"] or om["llm_top10_2025"], "至少归入一个映射域"


def test_vector_id_unique():
    ids = {i["vector_id"] for i in load(BASELINE)["items"]}
    for it in load(PROPOSAL)["items"]:
        assert it["vector_id"] not in ids, "vector_id 与既有向量包重号：%s" % it["vector_id"]


if __name__ == "__main__":
    test_top_level()
    test_items_schema()
    test_vector_id_unique()
    print("PASS: threat_vector_avail_deception_v1")
