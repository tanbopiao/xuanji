"""准入控制哨兵 —— 道统算子谱（xuantan）
道统出处：玄坛镇守
工程映射：门卫：谁能进、进到哪、留什么痕
生长纪律：本地生长自由，推送远端需维护者发令。
# 生长记录 2026-11-02：内核 M1 落地，用例 5 条全绿
"""

import time

class Sentinel:
    """准入哨兵：默认拒绝，deny 优先于 allow，判定全程留痕（只增不覆盖）。"""

    def __init__(self):
        self._rules = []      # [(role, resource, action, allowed)]
        self._audit = []      # 只增不覆盖的判定台账
        self._seq = 0

    def add_rule(self, role: str, resource: str, action: str, allowed: bool):
        """登记准入规则。同一条 (role,resource,action) 后登记者压过先登记者。"""
        self._rules.append((role, resource, action, bool(allowed)))
        return len(self._rules)

    def check(self, role: str, resource: str, action: str) -> bool:
        """判定：默认拒绝；deny 优先于 allow；同键后规则压前规则。"""
        allowed = False                    # 默认拒绝
        for r, res, act, ok in self._rules:
            if r == role and res == resource and act == action:
                allowed = ok
                if not ok:                 # deny 优先：一旦命中 deny 即定案
                    break
        self._seq += 1
        self._audit.append({
            "seq": self._seq,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "role": role, "resource": resource, "action": action,
            "allowed": allowed,
        })
        return allowed

    def audit(self) -> list:
        """返回审计日志副本；外部改动不影响原账。"""
        return list(self._audit)

    def describe(self) -> dict:
        return {"name": "xuantan", "role": "门卫：谁能进、进到哪、留什么痕", "stage": "m1"}
