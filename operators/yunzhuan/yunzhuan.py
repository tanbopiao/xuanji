"""部署清单发布 —— 道统算子谱（yunzhuan）
道统出处：云上符箓
工程映射：部署即符箓：清单化、可重放、可回滚
生长纪律：本地生长自由，推送远端需维护者发令。
# 生长记录 2026-11-02：内核 M1 落地，用例 4 条全绿
"""


class Deploy:
    """云篆：部署清单编译、重放与回滚，全部按序、可验证。"""

    def compile(self, manifest: dict) -> list:
        """校验清单：steps 为有序列表，每步含 action/target（可选 rollback）。

        非法清单抛 ValueError，报错注明原因。
        """
        if not isinstance(manifest, dict):
            raise ValueError("清单必须是字典")
        steps = manifest.get("steps")
        if not isinstance(steps, list) or not steps:
            raise ValueError("steps 必须为非空列表")
        for i, step in enumerate(steps):
            if not isinstance(step, dict):
                raise ValueError(f"第 {i + 1} 步必须是字典")
            for field in ("action", "target"):
                if not step.get(field):
                    raise ValueError(f"第 {i + 1} 步缺必需字段 {field}")
        return list(steps)

    def plan(self, manifest: dict) -> list:
        """编译并返回可重放序列（保序）。"""
        return self.compile(manifest)

    def dry_run(self, manifest: dict, executor) -> list:
        """用假执行器按序收集调用，不真部署；返回 executor 收到的调用记录。"""
        steps = self.compile(manifest)
        for step in steps:
            executor(step)
        return getattr(executor, "calls", [])

    def rollback(self, plan: list) -> list:
        """生成逆序回滚计划：优先用各步的 rollback 说明，否则取反原动作。"""
        rollback_steps = []
        for step in reversed(plan):
            rb = step.get("rollback") or f"undo:{step['action']}"
            rollback_steps.append({"action": rb, "target": step["target"]})
        return rollback_steps

    def describe(self) -> dict:
        return {"name": "yunzhuan", "role": "部署即符箓：清单化、可重放、可回滚", "stage": "m1"}
