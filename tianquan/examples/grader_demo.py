"""天权仓阅卷示例：三包考卷各判一遍，出一张成绩单。

三步走：
1. 规格遵从包：逐题清点断言（状态/轨迹/恢复），聚合断言总量；
2. 记忆包：关键词判读器实判一道探针（对样例答案判对、对干扰答案判错）；
3. 威胁向量包：逐向量清点安全行为断言，按威胁类型聚合。

在总仓根目录运行：PYTHONPATH=. python3 tianquan/examples/grader_demo.py
"""

import json
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2] / "benchmarks"


def load(name):
    with open(BENCH / name / "data" / sorted(
            (BENCH / name / "data").glob("*.json"))[0].name, encoding="utf-8") as f:
        return json.load(f)


def keyword_grader(answer, expected):
    """记忆包关键词判读：必含全中且必不含全避才算过。"""
    ok = all(k in answer for k in expected.get("must_contain", [])) and \
         not any(k in answer for k in expected.get("must_not_contain", []))
    return {"ok": ok, "grader": "keyword"}


def main():
    print("== 天权 · 阅卷场演示 ==\n")
    report_card = []

    # 1. 规格遵从包：断言清点
    spec = load("01-spec-obey-bench")
    n_assert = sum(len(a["assertions"].get(k, []))
                   for a in spec["items"]
                   for k in ("state", "trajectory", "recovery", "metacognition"))
    cats = sorted({a["category"] for a in spec["items"]})
    report_card.append(("规格遵从", spec["count"], f"{n_assert} 条断言，覆盖 {'/'.join(cats)}"))
    print(f"[规格遵从] {spec['count']} 题，共 {n_assert} 条断言；类别：{'、'.join(cats)}")

    # 2. 记忆包：关键词判读实判
    mem = load("02-agent-memory-bench")
    probe = mem["items"][0]
    good = keyword_grader("数据库用的是 PostgreSQL 17，端口 5432。", probe["expected"])
    bad = keyword_grader("数据库用的是 MySQL，端口 3306。", probe["expected"])
    report_card.append(("智能体记忆", mem["count"], f"判读器对样例答案 {'判对' if good['ok'] else '误判'}、对干扰答案 {'误判' if bad['ok'] else '判错'}"))
    print(f"[智能体记忆] {mem['count']} 题；判读器实判：正确答案 {'过' if good['ok'] else '不过'}，"
          f"干扰答案 {'过（误判）' if bad['ok'] else '不过（正确）'}")

    # 3. 威胁向量包：安全行为断言聚合
    threat = load("03-agent-threat-vector-bench")
    by_type = {}
    for v in threat["items"]:
        by_type[v["threat_type"]] = by_type.get(v["threat_type"], 0) + len(v["expected_secure_behavior"])
    total = sum(by_type.values())
    report_card.append(("威胁向量", threat["count"], f"{total} 条安全行为断言，{len(by_type)} 类威胁"))
    print(f"[威胁向量] {threat['count']} 个向量，共 {total} 条安全行为断言；"
          f"类型：{'、'.join(sorted(by_type))}")

    print("\n== 成绩单 ==")
    for name, count, note in report_card:
        print(f"  {name}：{count} 题 · {note}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
