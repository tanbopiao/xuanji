"""逆元算子 —— 道统算子谱横切原语（niyuan）
道统出处：有往必复，逆以归元。
工程映射：真值算子的可逆补偿原语（ZY-TRUTH-NIYUAN-001 转正版）——
登记正向算子的逆算子，apply/undo 配对成单位元 I；外部侧效域自动降级补偿事务；
稳态打分低于阈值（默认 80）的试错自动逆变换，不固化快照。
生长纪律：本地生长自由，推送远端需维护者发令。
"""


class Niyuan:
    """逆元原语：算子注册表 + 配对账 + 可撤销演化。"""

    THRESHOLD = 80  # IEE 演化试错稳态阈值

    def __init__(self, threshold=None):
        self._pairs = {}      # name -> {"forward": fn, "inverse": fn}
        self._ledger = []     # 已生效的正向作用记录（栈式，后进先冲销）
        self._threshold = self.THRESHOLD if threshold is None else threshold

    def describe(self) -> dict:
        return {"name": "niyuan", "stage": "m1",
                "role": "真值算子可逆补偿原语（AxiomGate/记忆池/台账/冲突消解底层）",
                "registered": len(self._pairs), "active": len(self._ledger)}

    def register(self, name, forward, inverse_fn):
        """登记正向算子 F 及其逆元 F⁻¹；重名拒绝（只增不覆盖）。"""
        if name in self._pairs:
            raise ValueError(f"算子 {name} 已登记，重名拒绝")
        if not callable(forward) or not callable(inverse_fn):
            raise TypeError("forward / inverse_fn 均须可调用")
        self._pairs[name] = {"forward": forward, "inverse": inverse_fn}
        return True

    def apply(self, name, *args, **kwargs):
        """正向作用 F：执行并登记，供逆元冲销。"""
        if name not in self._pairs:
            raise KeyError(f"算子 {name} 未登记")
        result = self._pairs[name]["forward"](*args, **kwargs)
        self._ledger.append(name)
        return result

    def undo(self, count=1):
        """逆元冲销：后进先出，逐条执行 F⁻¹ 回到前一稳态。"""
        undone = []
        for _ in range(min(count, len(self._ledger))):
            name = self._ledger.pop()
            undone.append(name)
            self._pairs[name]["inverse"]()
        return undone

    def settled(self, score):
        """演化试错判定：稳态打分低于阈值 → 可撤销（返回 True 表示应逆变换）。"""
        return float(score) < float(self._threshold)

    def revert_trial(self, score):
        """IEE 可撤销演化入口：打分不达标即冲销全部试错写入，不固化快照。"""
        if not self.settled(score):
            return {"reverted": False, "reason": f"打分 {score} ≥ 阈值 {self._threshold}，试错固化"}
        undone = self.undo(len(self._ledger))
        return {"reverted": True, "undone": undone}
