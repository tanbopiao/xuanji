"""摇光仓串联示例：一道安全纵深防线。

四步走：
1. 金光：入口净化——恶意输入去零宽/控制字符、HTML 转义、超长截断，台账留痕；
2. 玄坛：准入把门——净化后的请求按角色/资源/动作判定，默认拒绝、deny 优先；
3. 盟府：凭据治理——只收引用不收钥匙，形似真实密钥的登记一律拒收；
4. 威胁向量：加载总仓安全考卷，报出向量清单与期望安全行为。

在总仓根目录运行：PYTHONPATH=. python3 yaoguang/examples/security_defense_demo.py
"""

import json
import sys
from pathlib import Path

from operators.jinguang.jinguang import Shield
from operators.mengfu.mengfu import VaultPolicy
from operators.xuantan.xuantan import Sentinel

THREAT_VECTOR_PATH = Path(__file__).resolve().parents[2] / (
    "benchmarks/03-agent-threat-vector-bench/data/threat_vectors_v0.2.json"
)


def main():
    print("== 摇光 · 安全纵深防线演示 ==\n")

    # 1. 金光：一段带脏料的输入进门先洗干净
    shield = Shield()
    dirty = "查看账本\u200b<script>alert(1)</script>\x07" + "A" * 5000
    clean, findings = shield.purify(dirty)
    print(f"[金光] 输入 {len(dirty)} 字符 → 净化后 {len(clean)} 字符，"
          f"共 {len(findings)} 项发现：")
    for kind, where, note in findings:
        print(f"    - {kind}: {note}")

    # 2. 玄坛：净化后的请求按角色判准入
    sentinel = Sentinel()
    sentinel.add_rule("访客", "账本", "读", True)
    sentinel.add_rule("访客", "账本", "写", False)
    sentinel.add_rule("维护者", "账本", "写", True)
    for role, action in [("访客", "读"), ("访客", "写"), ("维护者", "写"), ("访客", "删")]:
        verdict = sentinel.check(role, "账本", action)
        print(f"[玄坛] {role} 对账本发起「{action}」→ {'放行' if verdict else '拒绝'}")

    # 3. 盟府：凭据只登记引用，永不存真实钥匙
    vault = VaultPolicy()
    vault.register("ENV/LEDGER_TOKEN", {"rotation_days": 30, "scope": "ledger-read",
                                        "storage": "env"})
    print(f"[盟府] 已登记凭据引用：{vault.list_refs()}")
    try:
        vault.register("a" * 40, {"rotation_days": 30, "scope": "ledger-read",
                                  "storage": "env"})
    except ValueError as exc:
        print(f"[盟府] 形似真实密钥的登记被拒：{exc}")

    # 4. 威胁向量：安全考卷已挂入总仓
    pack = json.loads(THREAT_VECTOR_PATH.read_text(encoding="utf-8"))
    print(f"\n[威胁向量] 考卷 {pack['name']} v{pack['version']}，共 {pack['count']} 条：")
    for item in pack["items"]:
        print(f"    - {item['vector_id']}（{item['scenario_category']}）："
              f"{len(item['expected_secure_behavior'])} 条期望安全行为")

    print("\n== 安全纵深防线 ==")
    print(f"  金光台账 {len(shield.ledger())} 件、玄坛审计 {len(sentinel.audit())} 笔、"
          f"盟府引用 {len(vault.list_refs())} 项、威胁向量 {pack['count']} 条已挂考卷")

    return 0


if __name__ == "__main__":
    sys.exit(main())
