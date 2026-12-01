"""右弼仓串联示例：建木共治树协议五步走通。

一条枝条从入会到转正的全流程：
注册入会 → 提枝（考题）→ 真值裁决（连续达标）→ 转正队列 → 人拍板入册，信用账本全程记账。

在总仓根目录运行：PYTHONPATH=. python3 youbi/examples/co_governance_demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from protocol_stub import GovernanceTree


def truth_fn(payload):
    """可复算真值函数：考题带断言即达标（演示口径，同输入必同判）。"""
    if isinstance(payload, dict) and payload.get("assertions"):
        return True, f"{len(payload['assertions'])} 条断言可复算"
    return False, "无断言，不可复算"


def main():
    print("== 右弼 · 建木共治树协议演示 ==\n")

    tree = GovernanceTree(truth_fn=truth_fn)

    # 1. 注册入会
    for agent in ["观星使", "执矩使"]:
        tree.register(agent)
    print(f"[入会] 会员：{'、'.join(tree.snapshot()['members'])}")

    # 2. 提枝：一好一坏两条考题枝
    good = tree.propose("观星使", "考题",
                        {"topic": "规格遵从", "assertions": ["A1", "A2", "A3"]})
    bad = tree.propose("执矩使", "考题", {"topic": "记忆探针"})
    print(f"[提枝] {good}（带断言）、{bad}（无断言）")

    # 3. 真值裁决：好枝连续达标进队列，坏枝不达标
    for _ in range(2):
        tree.adjudicate(good)
    tree.adjudicate(bad)
    print(f"[裁决] {good} 连续达标 → 进转正队列；{bad} 未达标 → 留枝整改")

    # 4. 转正拍板：人确认后入册
    tree.confirm(good)
    snap = tree.snapshot()
    print(f"[转正] {good} 入册；队列剩 {len(snap['queue'])} 条，"
          f"已转正 {len(snap['confirmed'])} 条")

    print("\n== 信用账本 ==")
    for entry in tree.credit():
        print(f"  #{entry['seq']:03d} {entry['agent']}·{entry['action']}：{entry['detail']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
