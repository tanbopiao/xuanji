#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""道统算子谱 MCP 服务 —— V0.1 上线版（2026-11-02 起）
只读三窗：daotong_patrol（全量盘点）/ daotong_test（全量测试）/ daotong_gaps（缺口清单）。
安全边界（铁律）：不暴露任何写操作/删除/远端推送；写类动作只返回「需维护者发令」提示。
传输：单机 stdio，不开端口。启动：python3 mcp_server.py
"""
import subprocess
import os

from mcp.server.fastmcp import FastMCP

ROOT = os.path.dirname(os.path.abspath(__file__))          # mcp/ 目录
REPO = os.path.dirname(ROOT)                                # 总仓根目录
KERNEL = os.path.join("kernel", "evolution.py")
PY = "python3"  # 算子谱用系统解释器跑（依赖齐、口径与日常全绿一致）；服务端自身解释器仅承载 MCP 层
TIMEOUT = 300

mcp = FastMCP("daotong-ops")


def _run(cmd: str) -> str:
    """跑总控命令并返回摘要文本；失败不抛穿，原样带回。"""
    try:
        r = subprocess.run([PY, KERNEL, cmd], cwd=REPO,
                           capture_output=True, text=True, timeout=TIMEOUT)
        out = (r.stdout or "").strip()
        err = (r.stderr or "").strip()
        tail = out[-3000:] if out else err[-1500:]
        return f"[evolution {cmd}] 退出码 {r.returncode}\n{tail}"
    except subprocess.TimeoutExpired:
        return f"[evolution {cmd}] 超时（>{TIMEOUT}s），已中止"


def _deny_write(action: str) -> str:
    return f"[拒绝] {action} 属写类动作，MCP 只读层不开放——需维护者发令后由自治流程执行。"


@mcp.tool()
def daotong_patrol() -> str:
    """道统算子谱全量盘点：16 算子现状、测试状态、缺口清单，落留痕快照。"""
    return _run("patrol")


@mcp.tool()
def daotong_test() -> str:
    """道统算子谱全量测试：跑全部算子单测并汇总结果。"""
    return _run("test")


@mcp.tool()
def daotong_gaps() -> str:
    """道统算子谱缺口清单：只打印缺口不落盘。"""
    return _run("gaps")


@mcp.tool()
def daotong_write(action: str) -> str:
    """写类动作入口（演示安全边界）：任何写入请求一律拒绝并提示走维护者发令。"""
    return _deny_write(action)


if __name__ == "__main__":
    mcp.run(transport="stdio")
