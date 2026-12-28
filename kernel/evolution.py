"""道统算子谱总控 —— 巡检·盘点·生长点输出（evolution）

道统出处：谱册即纲，进化即命。
工程映射：每日进化轮的总控入口——盘点全部算子现状、跑测试、输出缺口清单、
留痕快照（只增不覆盖）。本模块自身也遵守同一纪律。

生长纪律：本地生长自由；推送远端需维护者发令。
用法：
    python3 evolution.py patrol          # 全量盘点，落快照，打印摘要
    python3 evolution.py gaps            # 只打印缺口清单
    python3 evolution.py test            # 只跑全量测试
"""
import importlib.util
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 总仓根目录
LEDGER_DIR = os.path.join(ROOT, "ledger")

# 谱系总表：名字 -> (目录, 工程职能)
OPERATORS = [
    ("nuwa",      "双引擎拓扑修复状态机（应急链环+五层嵌套）"),
    ("tiangang",  "守护自愈引擎（巡检-发现-交枢-上报）"),
    ("jiushu",    "七步治乱状态机（辨乱→镇浊→重整→修补→平衡→沉淀→终勘）"),
    ("tianzhuan", "任务指令 DSL / 调度（秩序编译）"),
    ("jinkui",    "档案 / 快照 / 冷备（只增不覆盖）"),
    ("hengzheng", "心跳 / 持续验证（活性证明）"),
    ("guinie",    "质量门禁 / 规范校验（统一标尺）"),
    ("mengfu",    "凭据政策 / 保险库规范（永不存真实钥匙）"),
    ("jiheng",    "可观测性 / 度量（观天象而知体系）"),
    ("yunzhuan",  "部署清单 / 云端发布（可重放、可回滚）"),
    ("yuanzheng", "信任根 / 来源追溯（万物有据可查）"),
    ("jinguang",  "输入净化 / 防护（入口净化层）"),
    ("xuantan",   "准入控制 / 哨兵（门卫）"),
    ("axiomtrust", "玄圭英文别名桥（对外英文信任语义，内层回执原样经玄圭）"),
    ("verifyone", "统一验证门面（聚合恒证/圭臬/玄圭）"),
    ("niyuan",    "逆元补偿原语（可逆撤销/补偿事务/可撤销演化，ZY-TRUTH-NIYUAN-001）"),
    ("wailian",   "外域HTTP逻辑链路（全域外联通衢/链路注册/探活留痕，ZY-TRUTH-WAILIAN-001）"),
    ("xingyuan",  "算力路由算子（无状态寻址/标签匹配/水位分发/fallback切换，SRS-ROUTING-OPERATOR-001）"),
    ("xunheng",   "资源水位巡检算子（配额水位探针/亏盈台账/越阈上报）"),
    ("guiyuan",   "异构信号归一原语（统一令牌/跨硬件泛化，候选，灵感源：LingBot-Touch 触觉基础模型 2026-11-10）"),
    ("quchong",   "哈希指纹去重分桶（流水线前置去重）"),
    ("fenlei",    "真值记录四类打标与 L1–L4 价值分级"),
    ("yizhi",     "拓扑契约与算子索引一致性校验"),
    ("duizhang",  "基线清单与现扫文件对账（新增/删除/变更）"),
    ("piaoyi",    "概念漂移度量与度量公理校验"),
    ("fanjian",   "出口脱敏 / 镜像护盾（域内敏感词出仓前替换为域代号，台账只增不覆盖）"),
    ("paihang",   "提案分级队列（要件核验+桶位归类，只排队不自裁自执）"),
    ("guoyin",    "因果锚点补桩（三元组+三段标签+孤立实体粗判，不可判定即 NOT_EVALUABLE）"),
    ("xiaolv",    "适应度 Φ 回测（外部价值/成本聚合，数据缺失标 NOT_EVALUABLE）"),
    ("rongduan",  "红线熔断（权限/配额/资产保护/单源真值四类硬校验，命中即拒）"),
    ("fenliu",    "置信分流（高危强制全量，按置信度 cache/hotpath/full）"),
    ("pingfen",   "稳态评分（自洽/溯源/可复用/冲突洁净四维加权百分制）"),
    ("zhaodan",   "可复算判定（照胆T1-T5：判定入链/锚定/离线重放/归因）"),
    ("toumingdu", "透明度标尺机检（S1-S7：配置声明/逐题留痕/静默失败检测等）"),
    ("aem",       "元御AEM分级（A/E/M三轴定档+降档铁律+过程判据封顶）"),
    ("zhengfanhe", "正反合三关机检（行号复核/删AI味/四问绑事实）"),
    ("duanrong",  "推演栈分段熔断（分段快照、链式哈希、越限熔断）", "segment_fuse.py"),
    ("jinhua",    "进化分支版本树（分支提交、版本树、负向回滚）", "evolution_tree.py"),
]

# 角色速查：兼容二元组与三元组（第三位为核心文件名，缺省为 <名字>.py）
ROLE_MAP = {e[0]: e[1] for e in OPERATORS}
CORE_FILE_MAP = {e[0]: e[2] for e in OPERATORS if len(e) > 2}

# 玄圭（谱册原型示范）在谱外独立目录
XUANGUI_PATH = os.environ.get("XUANGUI_PATH", "./xuangui")


def _load_module(py_path):
    """按文件路径加载模块，规避 sys.path 歧义；失败返回 (None, 原因)。"""
    try:
        spec = importlib.util.spec_from_file_location(
            "daotong_probe_" + os.path.splitext(os.path.basename(py_path))[0], py_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod, None
    except Exception as exc:  # noqa: BLE001 —— 盘点不得因单个算子崩坏中断
        return None, f"{type(exc).__name__}: {exc}"


def _find_class_with_describe(mod):
    for name in dir(mod):
        obj = getattr(mod, name)
        if isinstance(obj, type) and hasattr(obj, "describe") and obj.__module__ == mod.__name__:
            try:
                return obj().describe()
            except Exception:
                pass  # 实例化失败（如需参构造器）时退回类级自述，盘点不中断
            try:
                bound = obj.__dict__.get("describe")
                if isinstance(bound, (classmethod, staticmethod)):
                    return obj.describe()
            except Exception:
                return None
            return None
    return None


def run_tests(target_path, cwd=None):
    """在 ROOT 下跑指定路径的 pytest；返回 (ok, 摘要尾行)。

    子进程注入 DAOTONG_EVOLUTION_NESTED=1，test_evolution.py 据此跳过
    真实谱树冒烟用例，避免「测试→盘点→再跑测试」的进程套娃。
    """
    env = dict(os.environ, DAOTONG_EVOLUTION_NESTED="1")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", target_path],
        cwd=cwd or ROOT, capture_output=True, text=True, timeout=120, env=env)
    tail = (proc.stdout or "").strip().splitlines()
    tail = tail[-1] if tail else (proc.stderr or "").strip().splitlines()[-1:]
    return proc.returncode == 0, (tail[0] if tail else "无输出")


def _operator_status(name, rel):
    op_dir = os.path.join(ROOT, rel)
    core = os.path.join(op_dir, CORE_FILE_MAP.get(name, f"{name}.py"))
    tests = sorted(
        f for f in os.listdir(op_dir)
        if f.startswith("test_") and f.endswith(".py")) if os.path.isdir(op_dir) else []
    info = {
        "name": name, "role": ROLE_MAP[name],
        "dir": rel, "core_file": os.path.exists(core),
        "test_files": tests, "import_ok": False, "import_note": None,
        "describe": None, "stage": None,
    }
    if info["core_file"]:
        mod, note = _load_module(core)
        info["import_ok"] = mod is not None
        info["import_note"] = note
        if mod is not None:
            desc = _find_class_with_describe(mod)
            info["describe"] = desc
            info["stage"] = desc.get("stage") if isinstance(desc, dict) else None
    if tests:
        ok, tail = run_tests(op_dir)
        info["tests_ok"] = ok
        info["tests_tail"] = tail
    else:
        info["tests_ok"] = False
        info["tests_tail"] = "无用例文件"
    return info


# 北京时间固定偏移：时间戳不依赖机器时区（GitHub Actions 机器为 UTC）
_BJT = timezone(timedelta(hours=8))


def _bj_now_iso():
    """返回真实北京时间的时间戳字符串（含 +08:00 后缀）。"""
    return datetime.now(_BJT).strftime("%Y-%m-%dT%H:%M:%S+08:00")


def patrol():
    """全量盘点：谱内 37 算子 + 谱外玄圭，返回报告 dict。"""
    report = {
        "ts": _bj_now_iso(),
        "operators": [], "xuangui": None, "suite": None,
    }
    for entry in OPERATORS:
        report["operators"].append(_operator_status(entry[0], os.path.join("operators", entry[0])))
    xu = {"name": "xuangui", "dir": XUANGUI_PATH, "role": "验签回执三件套（谱册原型示范）"}
    xu["exists"] = os.path.isdir(XUANGUI_PATH)
    if xu["exists"]:
        # 玄圭用例已按 __file__ 自定位（2026-12-07 落位修正），从总仓根收集即可
        ok, tail = run_tests(XUANGUI_PATH)
        xu["tests_ok"] = ok
        xu["tests_tail"] = tail
    report["xuangui"] = xu
    ok, tail = run_tests(ROOT)
    report["suite"] = {"ok": ok, "tail": tail}
    return report


def gaps(report):
    """从盘点报告推导缺口清单：每个缺口都是下一轮生长点。"""
    out = []
    for op in report["operators"]:
        if not op.get("core_file"):
            out.append({"name": op["name"], "gap": "核心文件缺失"})
        if not op.get("test_files"):
            out.append({"name": op["name"], "gap": "无用例文件（补 test_*.py）"})
        if not op.get("import_ok"):
            out.append({"name": op["name"], "gap": f"导入失败：{op.get('import_note')}"})
        elif not op.get("describe"):
            out.append({"name": op["name"], "gap": "缺 describe() 自述（stage 不可盘）"})
        elif not op.get("tests_ok"):
            out.append({"name": op["name"], "gap": f"用例未全绿：{op.get('tests_tail')}"})
    xu = report.get("xuangui") or {}
    if xu and xu.get("exists") and not xu.get("tests_ok", False):
        out.append({"name": "xuangui", "gap": f"谱外玄圭用例未全绿：{xu.get('tests_tail')}"})
    suite = report.get("suite") or {}
    if not suite.get("ok", False):
        out.append({"name": "daotong-ops", "gap": f"根目录全量收集失败：{suite.get('tail')}"})
    return out


def snapshot(report):
    """落快照：ledger/ 下时间戳 JSON（只增不覆盖）+ 追加 jsonl 台账。"""
    os.makedirs(LEDGER_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns() % 1_000_000:06d}"
    path = os.path.join(LEDGER_DIR, f"evolution-{stamp}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LEDGER_DIR, "evolution-log.jsonl"), "a", encoding="utf-8") as f:
        summary = {
            "ts": report["ts"],
            "operators": len(report["operators"]),
            "green": sum(1 for o in report["operators"] if o.get("tests_ok")),
            "suite_ok": report["suite"]["ok"],
            "gaps": len(gaps(report)),
        }
        f.write(json.dumps(summary, ensure_ascii=False) + "\n")
    return path


def _print_summary(report):
    print(f"盘点时间 {report['ts']}")
    for op in report["operators"]:
        flag = "绿" if op.get("tests_ok") else "红"
        stage = op.get("stage") or "?"
        n_tests = len(op.get("test_files") or [])
        print(f"[{flag}] {op['name']:<12} stage={stage:<3} 用例文件={n_tests}  {op['role']}")
    xu = report["xuangui"]
    if xu.get("exists"):
        print(f"[{'绿' if xu.get('tests_ok') else '红'}] xuangui      （谱外） {xu.get('tests_tail')}")
    else:
        print(f"[跳] xuangui      （谱外） 路径未落位，候文件就位后再判")
    print(f"根目录全量：{'绿' if report['suite']['ok'] else '红'}  {report['suite']['tail']}")
    gs = gaps(report)
    if gs:
        print("缺口：")
        for g in gs:
            print(f"  - {g['name']}: {g['gap']}")
    else:
        print("缺口：无")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "patrol"
    if cmd == "test":
        ok, tail = run_tests(ROOT)
        print(("全绿：" if ok else "未绿：") + tail)
        sys.exit(0 if ok else 1)
    report = patrol()
    if cmd == "gaps":
        gs = gaps(report)
        for g in gs:
            print(f"{g['name']}: {g['gap']}")
        sys.exit(0 if not gs else 2)
    path = snapshot(report)
    _print_summary(report)
    print(f"快照：{path}")


if __name__ == "__main__":
    main()
