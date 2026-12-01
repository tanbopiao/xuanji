"""因果锚点补桩 —— 道统算子谱（guoyin）

道统出处：观果寻因，引络成链。
工程映射：从归一经验条目抽取可机检因果桩——三元组 + 三段标签 + 孤立实体粗判；
          识别不出一律 NOT_EVALUABLE，不猜不硬填；只读输入，产出独立新结构。
生长纪律：本地生长自由，推送远端需维护者发令。
"""

import collections

# 触发桩归类（关键词 -> 标签）；保守匹配，未命中 -> NOT_EVALUABLE。可由调用方整表替换。
DEFAULT_TRIGGER_RULES = [
    ("INTERNALIZED_HABIT", ["已内化", "沉淀", "不告警"]),
    ("CHANNEL_ONLINE", ["通道在线", "上报", "记忆同步"]),
    ("PURITY_VERIFIED", ["纯度", "核验"]),
    ("DEPLOY_MIRROR", ["镜像", "部署", "只读"]),
]

EFFECT_ACTIONS = {"SKIP", "REPORT", "confirmed"}


def classify_cause(reason, rules):
    if not reason:
        return "NOT_EVALUABLE"
    for tag, kws in rules:
        if any(k in reason for k in kws):
            return tag
    return "NOT_EVALUABLE"


def build(lessons, rules=DEFAULT_TRIGGER_RULES):
    """抽取因果三元组与三段标签，返回 (triples, segments, report)。"""
    triples, segments, entities = [], [], set()
    cause_tags = collections.Counter()
    closed = not_eval = 0

    for ls in lessons:
        lid = ls.get("lesson_id")
        cap = ls.get("capability")
        node = ls.get("node")
        decision = ls.get("decision")
        reason = ls.get("reason") or ""
        cause_tag = classify_cause(reason, rules)
        effect = decision if decision in EFFECT_ACTIONS else "NOT_EVALUABLE"

        if cap:
            entities.add(cap)
        if node:
            entities.add(node)
        if cause_tag != "NOT_EVALUABLE":
            entities.add(cause_tag)

        if cause_tag != "NOT_EVALUABLE":
            triples.append({"head": cause_tag, "relation": "TRIGGERS", "tail": cap,
                            "provenance": "guoyin", "lesson_id": lid})
            cause_tags[cause_tag] += 1
        if effect != "NOT_EVALUABLE":
            triples.append({"head": cap, "relation": "PRODUCES", "tail": effect,
                            "provenance": "guoyin", "lesson_id": lid})
        if node:
            triples.append({"head": cap, "relation": "CARRIED_BY", "tail": node,
                            "provenance": "guoyin", "lesson_id": lid})

        seg = {"ref": lid, "action": cap or "NOT_EVALUABLE", "cause": cause_tag,
               "effect": effect, "carrier": node or "NOT_EVALUABLE",
               "status": "EVALUABLE" if (cause_tag != "NOT_EVALUABLE" and effect != "NOT_EVALUABLE") else "NOT_EVALUABLE",
               "provenance": "guoyin"}
        segments.append(seg)
        if seg["status"] == "EVALUABLE":
            closed += 1
        else:
            not_eval += 1

    deg = collections.Counter()
    for t in triples:
        deg[t["head"]] += 1
        deg[t["tail"]] += 1
    isolated = sorted(e for e in entities if deg[e] <= 1)

    report = {
        "input_lessons": len(lessons),
        "causal_triples": len(triples),
        "entities": len(entities),
        "segment_closed": closed,
        "segment_not_evaluable": not_eval,
        "cause_tag_distribution": dict(cause_tags),
        "isolated_entities": isolated,
        "edges": {r: sum(1 for t in triples if t["relation"] == r)
                  for r in ("TRIGGERS", "PRODUCES", "CARRIED_BY")},
    }
    return triples, segments, report


class Anchor:
    """因果锚点门面：登记经验条目，产出三元组/三段标签/孤立实体清单。"""

    def __init__(self, rules=DEFAULT_TRIGGER_RULES):
        self.rules = rules
        self._lessons = []

    def add(self, lesson):
        self._lessons.append(lesson)

    def build(self):
        return build(self._lessons, self.rules)

    def describe(self) -> dict:
        return {"name": "guoyin", "role": "因果三元组与三段标签静态补桩，不可判定即 NOT_EVALUABLE",
                "stage": "m1", "lessons": len(self._lessons)}
