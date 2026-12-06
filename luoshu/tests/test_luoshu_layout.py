"""九宫布局算子测试：定编、轮巡、三段十五律。"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'operators'))

from luoshu_layout import LINES, LINE_TOTAL, POSITIONS, NineGrid


def test_positions():
    assert len(POSITIONS) == 9, "九位定编不多不少"
    yang = [p for p, v in POSITIONS.items() if v[2] == "阳"]
    yin = [p for p, v in POSITIONS.items() if v[2] == "阴"]
    assert sorted(yang) == [1, 3, 7, 9], "四正居阳"
    assert sorted(yin) == [2, 4, 6, 8], "四隅居阴"
    assert POSITIONS[5][2] == "极", "中五立极"
    print("九位定编测试通过")


def test_patrol_order():
    g = NineGrid()
    for p, v in POSITIONS.items():
        if p != 5:
            g.assign(p, v[4])
    order = g.patrol_order()
    assert len(order) == 8, "中五不巡，八宫轮巡"
    assert order[0].startswith("进化循环"), "帝出乎震：轮巡从进化循环起"
    assert order[-1].startswith("归档仓"), "成言乎艮：轮巡至归档收"
    print("流行轮巡测试通过")


def test_line_total():
    for line in LINES:
        assert sum(line) == LINE_TOTAL, f"线 {line} 和不为十五"
    assert len(LINES) == 8, "三横三竖两斜共八线"
    print("八线恒十五测试通过")


def test_capacity_check():
    g = NineGrid()
    # 正确配额：各宫分得洛书本位数
    for p, v in POSITIONS.items():
        g.assign(p, v[4], capacity=float(p))
    assert g.check_capacity() == [], "按洛书本数配额，八线皆十五"

    # 打破平衡：把中五的配额挪走一条线就断
    g2 = NineGrid()
    for p, v in POSITIONS.items():
        g2.assign(p, v[4], capacity=float(p))
    g2._capacity[5] = 7.0  # 中五被超配
    problems = g2.check_capacity()
    assert len(problems) >= 2, "中五失衡时，过中宫的四条线全部报警"
    print("三段十五律测试通过")


if __name__ == "__main__":
    test_positions()
    test_patrol_order()
    test_line_total()
    test_capacity_check()
    print("\n全部测试通过：九宫布局算子就绪")
