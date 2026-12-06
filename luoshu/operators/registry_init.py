"""九位定编入册：九大组件按洛书本数初始化容量配额。

容量配额取洛书本数：宫位号即配额（中5=5，震3=3……艮8=8）。
如此八条线天然恒十五——配额不是拍出来的，是盘面自带的。
三段十五律校验随心跳对账每轮执行；改配额追加新版本不改写历史。

用法：python3 registry_init.py   （输出入册结果单行 JSON + 八线校验）
"""
import json
import sys
from luoshu_layout import NineGrid, POSITIONS, LINES, LINE_TOTAL

# 九位定编（承方案 v2 第三节）：宫位 -> (组件, 云端落点)
COMPONENTS = {
    5: ("内核身份与纪律层", "内核进程（omega_kernel）"),
    3: ("进化循环", "调度器（kernel_scheduler）"),
    4: ("种子闸", "种子闸工单队列"),
    9: ("对外门面与发布线", "内容站与发布班次"),
    2: ("共享大脑账本", "共享大脑账本"),
    7: ("评审裁决", "宗源令与用户确认（评审工单出口）"),
    6: ("门牌册与秩序权威", "全域门牌册（心跳对账用）"),
    1: ("心跳巡检", "每小时心跳对账班次"),
    8: ("归档仓", "归档仓（kernel-archive）"),
}


def build_registry() -> dict:
    grid = NineGrid()
    for pos, (comp, where) in COMPONENTS.items():
        # 容量配额 = 洛书本数
        grid.assign(pos, comp, capacity=float(pos))
    problems = grid.check_capacity()
    registry = {
        "册版本": "v1",
        "性质": "九位定编入册正本；配额=洛书本数，八线恒十五由盘面保证",
        "总额": LINE_TOTAL,
        "positions": {
            str(pos): {
                "卦": POSITIONS[pos][0], "方位": POSITIONS[pos][1],
                "阴阳": POSITIONS[pos][2], "说卦传": POSITIONS[pos][3],
                "组件": comp, "云端落点": where, "容量配额": pos,
            }
            for pos, (comp, where) in COMPONENTS.items()
        },
        "八线校验": "通过" if not problems else problems,
        "轮巡序": grid.patrol_order(),
    }
    return registry


def main():
    registry = build_registry()
    print(json.dumps(registry, ensure_ascii=False))
    if registry["八线校验"] != "通过":
        sys.exit(1)


if __name__ == "__main__":
    main()
