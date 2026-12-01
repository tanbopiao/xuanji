"""归元 —— 道统算子谱（guiyuan，候选）
道统出处：万流归元（异而归一，一以贯之）
灵感来源：LingBot-Touch 统一触觉 Token 范式（蚂蚁灵波，2026-11-10 开源）——
  异构传感原理（磁触觉/视触觉/压阻式）各自编码入口，
  统一映射到标准化坐标空间，共享变换产出通用令牌，
  下游策略不必直面原始信号即可获得物理语义。
工程映射：异构信号归一原语——多源感知各自登记布局，
  统一映射到规范化坐标空间，产出跨硬件可泛化的令牌；
  下游消费方只认令牌，不认硬件。
生长纪律：本地生长自由，推送远端需维护者发令。
状态：候选（candidate），转正待维护者令。
"""


class Guiyuan:
    """异构信号归一原语。

    每个源（传感器/硬件）登记通道数与原始布局（布局为通道的归一化坐标表），
    encode() 把原始读数翻译为规范化令牌：
        {"token", "source", "channel", "pos": (qx, qy), "value"}
    其中 pos 为规范化坐标空间（0..255 量化）中的位置，与具体硬件解耦——
    同一物理位置在不同硬件上得到相同 pos，从而跨硬件可泛化。
    """

    QUANT = 255

    def __init__(self):
        self._layouts = {}      # {source: [(x_norm, y_norm), ...]}，坐标为 0..1
        self._registry = []     # 只增不覆盖的登记台账

    def describe(self) -> dict:
        return {"name": "guiyuan", "role": "异构信号归一原语（统一令牌/跨硬件泛化）",
                "stage": "candidate", "sources": len(self._layouts)}

    def register_source(self, source, layout):
        """登记一个源的布局。layout：每通道的归一化坐标 [(x,y), ...]，取值 0..1。

        重复登记同名源视为违规（只增不覆盖），需换名或显式注销后重登。
        """
        if source in self._layouts:
            raise ValueError(f"源已登记，只增不覆盖：{source}")
        if not layout:
            raise ValueError("布局不可为空")
        for (x, y) in layout:
            if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
                raise ValueError(f"坐标须归一化到 0..1：{(x, y)}")
        self._layouts[source] = list(layout)
        self._registry.append({"source": source, "channels": len(layout)})
        return len(self._layouts[source])

    def channels(self, source):
        return len(self._layouts[source])

    def encode(self, source, channel, value=1.0):
        """把某源某通道的原始读数翻译为规范化令牌。

        令牌语义：value 为强度（约定 0..1），pos 为规范化坐标空间中的位置。
        硬件差异全部被 register_source 的布局映射吸收，下游只见令牌。
        """
        if source not in self._layouts:
            raise KeyError(f"未登记的源（先连中枢先登记，不得凭空行事）：{source}")
        layout = self._layouts[source]
        if not (0 <= channel < len(layout)):
            raise IndexError(f"通道越界：{channel}/{len(layout)}")
        x, y = layout[channel]
        qx = round(x * self.QUANT)
        qy = round(y * self.QUANT)
        return {"token": f"GY.{qx:03d}.{qy:03d}", "source": source,
                "channel": channel, "pos": (qx, qy), "value": float(value)}

    def align(self, token_a, token_b):
        """判断两枚令牌是否落在同位（跨硬件对齐的判据：量化坐标一致）。"""
        return token_a["token"] == token_b["token"]

    def registry(self):
        """登记台账（只增不覆盖）。"""
        return list(self._registry)
