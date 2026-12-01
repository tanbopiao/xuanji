"""开阳仓串联示例：一条守护自愈闭环。

三步走：
1. 天罡：探针巡检，异常成件交九枢；
2. 九枢：七步治乱——轻症自治复归，重症逾阈上报人工；
3. 女娲：对上报件动手修复，应急堵漏 + 五层嵌套收永逸，四真收敛判定。

在总仓根目录运行：PYTHONPATH=. python3 kaiyang/examples/guard_loop_demo.py
"""

import sys

from operators.jiushu.jiushu import ESCALATION_THRESHOLD
from operators.nuwa.nuwa import NuwaEngine
from operators.tiangang.guard import TiangangGuard


def main():
    print("== 开阳 · 守护自愈闭环演示 ==\n")
    print(f"（九枢自治阈值：严重度 ≥ {ESCALATION_THRESHOLD} 上报人工）\n")

    # 1+2. 天罡巡检：一轻一重两根探针
    guard = TiangangGuard(probes={
        "缓存抖动": lambda: (False, 3, "命中率下降，轻症"),
        "账本哈希漂移": lambda: (False, 9, "疑似篡改，重症"),
    })
    results = guard.sweep()
    for r in results:
        verdict = "已自治复归" if r["resolved"] else "逾阈上报人工"
        print(f"[天罡] 探针「{r['probe']}」严重度 {r['severity']} → {verdict}")

    # 3. 女娲：对重症件动手修复
    nuwa = NuwaEngine()
    quick = nuwa.emergency_patch()
    final = nuwa.repair()
    print(f"[女娲] 应急堵漏：{quick}；五层嵌套修复：{final}；"
          f"四真收敛：{'是' if nuwa.converged() else '否'}")

    print("\n== 守护闭环 ==")
    print(f"  巡检 {len(results)} 件：自治 {sum(1 for r in results if r['resolved'])}、"
          f"上报 {len(guard.reports)}；修复收敛 {'达成' if nuwa.converged() else '未达'}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
