"""洛书九宫布局册：九位定编、流行轮巡、三段十五律。

布局律（阳正阴隅）：
- 四正位（奇数·阳）：1坎、3震、7兑、9离——放执行班次（主动、对外、运行）；
- 四隅位（偶数·阴）：2坤、4巽、6乾、8艮——放支撑班次（承载、缓冲、归档）；
- 中五位：立极之位，身份与纪律层，永不轮空。

流行轮巡序（说卦传）：帝出乎震→齐乎巽→相见乎离→致役乎坤→说言乎兑→战乎乾→劳乎坎→成言乎艮。
中五不由轮巡检查——它由八条线的恒十五来隐式验证。

三段十五律：洛书任一横竖斜之和恒为 15。凡完整链路（采集→处理→沉淀等）
其容量配额沿链合计必须等于总额，任何一条链超配或欠配即布局失衡。
"""

from typing import Dict, List, Optional, Tuple

# 洛书盘面：行优先
# 4 9 2
# 3 5 7
# 8 1 6
LUOSHU_GRID: Tuple[Tuple[int, int, int], ...] = ((4, 9, 2), (3, 5, 7), (8, 1, 6))

# 九位定编：宫位号 -> (卦, 方位, 阴阳, 说卦传角色, 体系组件)
POSITIONS: Dict[int, Tuple[str, str, str, str, str]] = {
    5: ("中", "中宫", "极", "立极不动", "内核身份与纪律层"),
    3: ("震", "东", "阳", "帝出乎震", "进化循环（变化由此发动）"),
    4: ("巽", "东南", "阴", "齐乎巽", "种子闸（号令齐整之门）"),
    9: ("离", "南", "阳", "相见乎离", "对外门面与发布线（相见）"),
    2: ("坤", "西南", "阴", "致役乎坤", "共享大脑账本（承载服役）"),
    7: ("兑", "西", "阳", "说言乎兑", "评审裁决（言说而断）"),
    6: ("乾", "西北", "阴", "战乎乾", "门牌册与秩序权威（刚健）"),
    1: ("坎", "北", "阳", "劳乎坎", "心跳巡检（劳行不辍）"),
    8: ("艮", "东北", "阴", "成言乎艮", "归档仓（成终成始）"),
}

# 流行轮巡序：说卦传八卦次序，中五不巡
PATROL_ORDER: Tuple[int, ...] = (3, 4, 9, 2, 7, 6, 1, 8)

# 八条线（3 横、3 竖、2 斜），每条和恒为 15
LINES: Tuple[Tuple[int, int, int], ...] = (
    (4, 9, 2), (3, 5, 7), (8, 1, 6),          # 横
    (4, 3, 8), (9, 5, 1), (2, 7, 6),          # 竖
    (4, 5, 6), (2, 5, 8),                     # 斜
)

LINE_TOTAL = 15


class NineGrid:
    """九宫布局册：登记组件占位、产出轮巡序、校验容量配额。"""

    def __init__(self) -> None:
        self._assign: Dict[int, str] = {}
        self._capacity: Dict[int, float] = {}

    def assign(self, position: int, component: str,
               capacity: Optional[float] = None) -> None:
        if position not in POSITIONS:
            raise ValueError(f"非法宫位：{position}")
        if position in self._assign:
            raise ValueError(f"宫位 {position}（{POSITIONS[position][0]}）已被 {self._assign[position]} 占用")
        self._assign[position] = component
        if capacity is not None:
            self._capacity[position] = capacity

    def patrol_order(self) -> List[str]:
        """按流行序返回轮巡队列；未占位的宫跳过。"""
        return [self._assign[p] for p in PATROL_ORDER if p in self._assign]

    def check_capacity(self) -> List[str]:
        """三段十五律：八条线容量配额之和必须恒等于总额。"""
        problems = []
        for line in LINES:
            if not all(p in self._capacity for p in line):
                continue
            s = sum(self._capacity[p] for p in line)
            if abs(s - LINE_TOTAL) > 1e-9:
                problems.append(f"线 {line} 合计 {s:g} ≠ {LINE_TOTAL}，链路配额失衡")
        return problems

    def layout_summary(self) -> str:
        rows = []
        for row in LUOSHU_GRID:
            cells = []
            for p in row:
                name = POSITIONS[p][0]
                comp = self._assign.get(p, "空")
                cells.append(f"{p}{name}:{comp}")
            rows.append(" | ".join(cells))
        return "\n".join(rows)
