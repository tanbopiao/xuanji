"""左辅仓串联示例：一条接口工具链。

三步走：
1. 内核盘点：全量盘点谱内算子，绿红立判，快照只增不覆盖；
2. 缺口清单：从盘点报告推导缺口，每个缺口都是下一轮生长点；
3. MCP 三窗：只读窗口对外放状态，写类动作一律拒绝——安全边界不靠自觉靠接口。

在总仓根目录运行：PYTHONPATH=. python3 zuofu/examples/interface_tools_demo.py
"""

import importlib.util
import sys
from pathlib import Path

from kernel.evolution import gaps, patrol

_MCP_SERVER_PATH = Path(__file__).resolve().parents[2] / "mcp" / "mcp_server.py"
_spec = importlib.util.spec_from_file_location("mcp_server", _MCP_SERVER_PATH)
mcp_server = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mcp_server)


def main():
    print("== 左辅 · 接口工具链示例 ==\n")

    # 1. 内核盘点：谱内算子全量过一遍
    report = patrol()
    green = sum(1 for op in report["operators"] if op.get("tests_ok"))
    print(f"[内核] 全量盘点 {len(report['operators'])} 个算子：绿 {green}、"
          f"红 {len(report['operators']) - green}；根目录全量"
          f"{'绿' if report['suite']['ok'] else '红'}")

    # 2. 缺口清单：每个缺口都是下一轮生长点
    gs = gaps(report)
    print(f"[内核] 缺口 {len(gs)} 项：")
    for g in gs[:5]:
        print(f"    - {g['name']}: {g['gap']}")
    if len(gs) > 5:
        print(f"    - ……其余 {len(gs) - 5} 项见缺口清单")

    # 3. MCP 只读三窗：盘点/测试/缺口随便看，写类动作一律拒绝
    print(f"\n[MCP] 只读三窗：{mcp_server.daotong_patrol.__doc__.strip()[:30]}……")
    print(f"[MCP] 写类动作演示：{mcp_server.daotong_write('清空账本')}")

    print("\n== 接口工具链 ==")
    print(f"  盘点 {len(report['operators'])} 算子、缺口 {len(gs)} 项、"
          f"MCP 三窗只读开放、写类动作 0 项放行")

    return 0


if __name__ == "__main__":
    sys.exit(main())
