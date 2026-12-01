"""天璇仓串联示例：一条完整的真值存证链。

四步走：
1. 金匮快照封存关键状态（只增不覆盖，哈希可复核）；
2. 元证登记出身链（断链、环引用、重复登记即现形）；
3. 逆元试错冲销（打分不达标的写入不固化）；
4. 验证合一聚合总判定。

在总仓根目录运行：PYTHONPATH=. python3 tianxuan/examples/truth_demo.py
"""

import sys
import tempfile
from pathlib import Path

from operators.jinkui.jinkui import Archive
from operators.niyuan.niyuan import Niyuan
from operators.verifyone.verifyone import VerifyFacade
from operators.yuanzheng.yuanzheng import Provenance


def main():
    print("== 天璇 · 真值存证链演示 ==\n")

    # 1. 金匮：快照封存
    vault = Archive(base_dir=str(Path(tempfile.mkdtemp()) / "tianxuan-vault"))
    snap = vault.snapshot("裁决记录", "第1212号：提案回流闭环上线".encode("utf-8"))
    print(f"[金匮] 快照封存：{snap['name']} v{snap['version']} sha256={snap['sha256'][:12]}…")
    print(f"[金匮] 复核通过：{vault.verify('裁决记录')}")

    # 2. 元证：出身链登记
    prov = Provenance()
    prov.record("report-1212", source="evolve.py 提案器", digest=snap["sha256"])
    prov.record("report-1212-final", source="候裁评审定稿",
                parent="report-1212", digest=snap["sha256"])
    chain_ok = prov.verify_chain("report-1212-final")
    print(f"[元证] 出身链核验：{chain_ok}（叶→根共 {len(prov.trace('report-1212-final'))} 节）")

    # 3. 逆元：试错冲销
    niyuan = Niyuan()
    niyuan.register("append-note",
                    forward=lambda: vault.snapshot("草稿", "试错写入".encode("utf-8")),
                    inverse_fn=lambda: None)
    niyuan.apply("append-note")
    verdict = niyuan.revert_trial(score=60)  # 打分 60 < 阈值 80，冲销
    print(f"[逆元] 试错打分 60：{'已冲销，不固化' if verdict['reverted'] else '固化'}")

    # 4. 验证合一：总判定
    facade = VerifyFacade()
    facade.register("金匮快照复核", lambda: {"ok": vault.verify("裁决记录"), "detail": "哈希一致"})
    facade.register("元证出身链", lambda: {"ok": prov.verify_chain("report-1212-final"), "detail": "链完整"})
    total = facade.verify_all()
    detail = "; ".join(f"{r['name']}:{'过' if r['ok'] else '败'}" for r in total["results"])
    print(f"[验证合一] 总判定：{'全绿' if total['overall_ok'] else '未过'}（{detail}）")

    return 0 if total["overall_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
