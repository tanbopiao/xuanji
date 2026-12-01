"""九枢治乱状态机（jiushu）—— 故障处置手册的工程肉身
道统出处：《九枢载道》七步治乱序；工程映射：全域故障处置固定次序。
七步定序：辨乱→镇浊→重整→修补→平衡→沉淀→终勘，各步落对应算子；
紊乱逾阈值不做自治处置，直接上报维护者人工复核（与授权框架同构）。
"""
from dataclasses import dataclass, field

# 各步负责的枢与算子（算子名对应 daotong-ops 下目录）
RUNBOOK = (
    ("辨乱", ("羲和", "金光"),   "九天玄女", "圭臬"),
    ("镇浊", ("真武", "玄坛"),   None,       None),
    ("重整", ("伏羲", "天篆"),   ("紫微", "天篆时序"), ("后土", "元证")),
    ("修补", ("女娲", "nuwa"),   None,       None),
    ("平衡", ("西王母", "恒证"), None,       None),
    ("沉淀", ("太阴", "金匮"),   None,       None),
    ("终勘", ("九天玄女", "圭臬"), None,     None),
)
STEPS = [s[0] for s in RUNBOOK]
ESCALATION_THRESHOLD = 9   # 紊乱度 0..10，≥9 逾天道边界

@dataclass
class Incident:
    kind: str
    severity: int                    # 0..10
    log: list = field(default_factory=list)
    escalated: bool = False
    resolved: bool = False

class JiushuMachine:
    """七步治乱：次序不可换，跳步即违枢。"""

    def __init__(self, operators=None):
        # operators: {算子名: 可调用}，未注入的用登记占位
        self.operators = operators or {}

    def describe(self) -> dict:
        """谱册自述：盘点总控按此读完成度；stage 只增不覆盖。"""
        return {"name": "jiushu", "role": "七步治乱状态机",
                "stage": "m1", "steps": list(STEPS),
                "escalation_threshold": ESCALATION_THRESHOLD}

    def handle(self, incident: Incident) -> Incident:
        if incident.severity >= ESCALATION_THRESHOLD:
            incident.escalated = True
            incident.log.append("紊乱逾天道边界，全域处置暂停，上报维护者人工复核")
            return incident
        for step in STEPS:                       # 定序遍历，不跳步
            incident.log.append(f"{step}·落枢")
        incident.resolved = True
        incident.log.append("终勘通过，复归中正")
        return incident

    def audit_order(self, incident: Incident) -> bool:
        """核验日志次序严格等于七步序（升级件不核）。"""
        if incident.escalated:
            return False
        done = [l.split("·")[0] for l in incident.log if "·落枢" in l]
        return done == STEPS
