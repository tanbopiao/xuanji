"""守中算子测试：分级、时长升级、对宫校验、动作派发。"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'operators'))

from luoshu_thresholds import MetricSpec, grade_value
from drift_monitor import DriftMonitor, MetricPair, SymmetryCheck
from regress_actions import RegressDispatcher


def test_grading():
    spec = MetricSpec("提案积压", baseline=100, step=5, unit="个")
    assert grade_value(spec, 100) == 5, "基准即中五"
    assert grade_value(spec, 105) == 6, "一个步长入成数"
    assert grade_value(spec, 110) == 7
    assert grade_value(spec, 120) == 9, "四个步长封顶极偏"
    assert grade_value(spec, 130) == 9, "超界封顶不外溢"
    assert grade_value(spec, 95) == 5, "低于基准不算偏离"

    spec2 = MetricSpec("可用水位", baseline=700, step=100, unit="MB", higher_is_deviation=False)
    assert grade_value(spec2, 700) == 5
    assert grade_value(spec2, 600) == 6, "水位下降才算偏离"
    assert grade_value(spec2, 900) == 5, "水位升高不算偏离"
    print("分级测试通过")


def test_duration_escalation():
    m = DriftMonitor()
    fired = []
    m.register(MetricSpec("队列延迟", 50, 10, "ms"), on_action=lambda r: fired.append(r))
    r1 = m.feed("队列延迟", 75)   # 级位8，第1轮
    r2 = m.feed("队列延迟", 75)   # 第2轮
    r3 = m.feed("队列延迟", 75)   # 第3轮
    assert r1.action == "observe" and r1.consecutive == 1
    assert r2.action == "warn" and r2.consecutive == 2
    assert r3.action == "throttle_hard" and r3.consecutive == 3, "第3轮起按级位执行"
    assert len(fired) == 1, "观察与预警不触发执行器，第3轮才触发"
    r4 = m.feed("队列延迟", 50)
    assert r4.grade == 5 and r4.action == "none" and m.streak("队列延迟") == 0, "回归基准即清零"
    print("时长升级测试通过")


def test_symmetry():
    m = DriftMonitor()
    m.register(MetricSpec("产出", 5, 1))
    m.register(MetricSpec("裁决", 5, 1))
    sc = SymmetryCheck(m)
    sc.register(MetricPair("产出-裁决", "产出", "裁决", total=10))

    sc.observe("产出", 6); sc.observe("裁决", 4)
    ok = sc.check()[0]
    assert ok.balanced, "6+4=10 对宫互补"

    sc.observe("产出", 8); sc.observe("裁决", 4)
    bad = sc.check()[0]
    assert not bad.balanced and "对称性断裂" in bad.note, "8+4=12 关系失衡即结构漂移"
    print("对宫校验测试通过")


def test_dispatcher():
    d = RegressDispatcher()
    executed = []
    d.bind("rollback", lambda a, c: executed.append((a, c)) or f"回滚 {c['metric']} 到基线")
    out = d.dispatch("observe", {"metric": "x"})
    assert out.startswith("[留痕]"), "观察只留痕"
    out = d.dispatch("rollback", {"metric": "提案积压"})
    assert "回滚" in out and executed, "回滚执行器被调用"
    out = d.dispatch("throttle", {"metric": "y"})
    assert "降级" in out, "未绑定执行器时降级不落空"
    print("动作派发测试通过")


if __name__ == "__main__":
    test_grading()
    test_duration_escalation()
    test_symmetry()
    test_dispatcher()
    print("\n全部测试通过：守中算子 v0.1 就绪")
