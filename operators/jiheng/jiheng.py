"""可观测性度量 —— 道统算子谱（jiheng）
道统出处：璇玑玉衡，以齐七政
工程映射：指标采集与仪表，观天象而知体系
生长纪律：本地生长自由，推送远端需维护者发令。
"""
import copy

class Metrics:
    """可观测性度量：计数、仪表、观测分位与深拷贝快照。"""

    def __init__(self):
        self._counters = {}                  # {name: int}
        self._gauges = {}                    # {name: value}
        self._observations = {}              # {name: {"min","max","count","sum"}}

    def describe(self) -> dict:
        return {"name": "jiheng", "role": "指标采集与仪表，观天象而知体系",
                "stage": "m1",
                "counters": len(self._counters), "gauges": len(self._gauges),
                "series": len(self._observations)}

    def incr(self, name, n=1):
        """计数累加；未登记自动建桶。"""
        if n != int(n):
            raise ValueError("计数增量必须为整数")
        self._counters[name] = self._counters.get(name, 0) + int(n)
        return self._counters[name]

    def gauge(self, name, value):
        """仪表：直接记当前值（后写覆盖前值属仪表语义，非台账）。"""
        self._gauges[name] = value
        return value

    def observe(self, name, value):
        """观测采样：未登记自动建桶，累计 min/max/count/sum。"""
        if not isinstance(value, (int, float)):
            raise TypeError("观测值必须为数值")
        bucket = self._observations.setdefault(
            name, {"min": value, "max": value, "count": 0, "sum": 0})
        bucket["min"] = min(bucket["min"], value)
        bucket["max"] = max(bucket["max"], value)
        bucket["count"] += 1
        bucket["sum"] += value
        return bucket

    def snapshot(self):
        """深拷贝快照：改快照不影响内部状态。"""
        return copy.deepcopy({"counters": self._counters, "gauges": self._gauges,
                              "observations": self._observations})
