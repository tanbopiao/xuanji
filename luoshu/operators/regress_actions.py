"""回归动作派发：把级位动作翻译成体系内可执行的回归操作。

动作分级（与洛书级位对应）：
- observe  只记账，交由系统自愈；
- warn     预警并留痕，不干预运行；
- review   转人工/评审候裁；
- throttle 降频限速，收窄变化通道；
- throttle_hard 深度限速，仅保留核心班次；
- rollback 回滚到最近基线，强制归中。
"""

from typing import Callable, Dict, List

ACTION_ORDER = ["observe", "warn", "review", "throttle", "throttle_hard", "rollback"]


class RegressDispatcher:
    """注册各动作的执行器，派发回归指令；未注册的动作降级为留痕。"""

    def __init__(self) -> None:
        self._handlers: Dict[str, Callable] = {}
        self.journal: List[str] = []

    def bind(self, action: str, handler: Callable) -> None:
        if action not in ACTION_ORDER:
            raise ValueError(f"未知动作：{action}")
        self._handlers[action] = handler

    def dispatch(self, action: str, context: dict) -> str:
        """派发动作；返回实际执行结果说明。"""
        if action in ("none", "observe"):
            line = f"[留痕] {context}"
            self.journal.append(line)
            return line
        handler = self._handlers.get(action)
        if handler is None:
            # 未绑定执行器时向下降级到最近已绑定动作，保证体系总有回应
            fallback = next((a for a in reversed(ACTION_ORDER[:ACTION_ORDER.index(action)])
                             if a in self._handlers), None)
            if fallback is None:
                line = f"[留痕·降级] {action} 无执行器，按留痕处理：{context}"
                self.journal.append(line)
                return line
            line = f"[降级执行] {action} 无执行器，降级为 {fallback}：{context}"
            self.journal.append(line)
            handler(fallback, context)
            return line
        line = handler(action, context)
        self.journal.append(f"[执行] {action}: {line}")
        return line
