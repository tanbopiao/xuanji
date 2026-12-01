"""建木共治树协议桩：最小参考实现（内存版）。

协议五步：注册入会 → 提枝 → 真值裁决 → 转正队列 → 信用账本。
真实共治树在体系内云端运转，本桩只示范协议口径，供分仓演示与测试。
"""

BRANCH_KINDS = ("考题", "威胁向量", "规则包")
PROMOTION_STREAK = 2  # 连续达标次数进入转正队列（演示口径）


class GovernanceTree:
    """建木共治树协议桩：人只在定初始规则与转正拍板两端出现。"""

    def __init__(self, truth_fn):
        self._truth_fn = truth_fn          # 可复算真值函数：payload -> (ok, evidence)
        self._members = []                 # 会员册（只增不覆盖）
        self._branches = {}                # branch_id -> dict
        self._seq = 0
        self._promotions = []              # 转正队列（候人拍板）
        self._confirmed = []               # 已转正枝条（人拍板后入册）
        self._credit = []                  # 信用账本（只增不覆盖）

    def _note(self, agent, action, detail):
        self._seq += 1
        self._credit.append({"seq": self._seq, "agent": agent,
                             "action": action, "detail": detail})

    def register(self, agent):
        """注册入会：同名拒绝，会员册只增不覆盖。"""
        if agent in self._members:
            raise ValueError(f"{agent} 已在会，会员册只增不覆盖")
        self._members.append(agent)
        self._note(agent, "入会", "注册入会")
        return agent

    def propose(self, agent, kind, payload):
        """提枝：会员提交考题/威胁向量/规则包，未注册者不得提枝。"""
        if agent not in self._members:
            raise ValueError(f"{agent} 未入会，不得提枝")
        if kind not in BRANCH_KINDS:
            raise ValueError(f"枝条类型限 {'/'.join(BRANCH_KINDS)}，收到 {kind}")
        self._seq += 1
        branch_id = f"BR-{self._seq:04d}"
        self._branches[branch_id] = {
            "branch_id": branch_id, "agent": agent, "kind": kind,
            "payload": payload, "streak": 0, "verdicts": [],
        }
        self._note(agent, "提枝", f"{branch_id}（{kind}）")
        return branch_id

    def adjudicate(self, branch_id):
        """真值裁决：同枝同输入必同判，结果带证据留痕。"""
        branch = self._branches[branch_id]
        ok, evidence = self._truth_fn(branch["payload"])
        branch["verdicts"].append({"ok": ok, "evidence": evidence})
        branch["streak"] = branch["streak"] + 1 if ok else 0
        if branch["streak"] >= PROMOTION_STREAK and branch_id not in self._promotions:
            self._promotions.append(branch_id)   # 只排队，不拍板
        self._note(branch["agent"], "裁决",
                   f"{branch_id} {'达标' if ok else '未达'}（证据：{evidence}）")
        return ok, evidence

    def confirm(self, branch_id):
        """转正拍板：人确认后枝条入册，机器无权代拍。"""
        if branch_id not in self._promotions:
            raise ValueError(f"{branch_id} 不在转正队列，机器只排队不拍板")
        self._promotions.remove(branch_id)
        self._confirmed.append(branch_id)
        self._note(self._branches[branch_id]["agent"], "转正", f"{branch_id} 入册")
        return branch_id

    def credit(self):
        """信用账本副本：外部改动不影响原账。"""
        import copy
        return copy.deepcopy(self._credit)

    def snapshot(self):
        return {"members": list(self._members),
                "branches": len(self._branches),
                "queue": list(self._promotions),
                "confirmed": list(self._confirmed),
                "credit_entries": len(self._credit)}
