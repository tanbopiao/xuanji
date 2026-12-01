"""进化轮守护驱动（G4 · 守护化常驻，SRS 无，本地备料版）
道统出处：天纲自转，不假人手。
工程映射：把 evolution.py 的 patrol/test 循环守护化——定时盘点、全量测试、
失败上报不静默、快照只增不覆盖。本地生长自由；部署远端（推送/常驻上线）
需维护者发令（谱内纪律）。
用法：
    python3 evolution_daemon.py --once          # 单轮自检（验证用，不循环）
    python3 evolution_daemon.py --patrol-interval 3600 --test-interval 86400
边界：只运行盘点与测试，不改站内、不动模型池配置、不判真值。
"""
import argparse
import json
import os
import subprocess
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
ALERT_DIR = os.path.join(ROOT, "ledger", "alerts")


class EvolutionDaemon:
    """G4 守护驱动：注入 clock/sleeper 便于测试，生产用 time 单调时钟。

    - patrol 每隔 patrol_interval 秒一轮（evolution.py patrol）；
    - test 每隔 test_interval 秒一轮（evolution.py test）；
    - 任一命令非零退出：追加告警记录（只增不覆盖）且循环不中断；
    - --once 模式只跑一轮 patrol＋按需一轮 test，供部署前验证。
    """

    def __init__(self, patrol_interval=3600, test_interval=86400,
                 runner=subprocess.run, clock=time.monotonic, sleeper=time.sleep):
        self.patrol_interval = max(60, int(patrol_interval))
        self.test_interval = max(self.patrol_interval, int(test_interval))
        self._runner = runner
        self._clock = clock
        self._sleeper = sleeper
        self.state = {"patrols": 0, "tests": 0, "alerts": 0, "last": None}
        self._alerts = []

    # ------------------------------------------------------------------
    def _run_step(self, args, label):
        detail = None
        try:
            r = self._runner(["python3", os.path.join(ROOT, "evolution.py")] + args,
                             capture_output=True, text=True, timeout=600)
            ok = (r.returncode == 0)
            if not ok:
                detail = (r.stderr or r.stdout or "")[-2000:]
        except Exception as exc:  # noqa: BLE001 —— 命令级故障当失败处理
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        if not ok:
            self._emit_alert(label, detail)  # 每步失败只告警一次，循环不中断
        self.state["last"] = {"step": label, "ok": ok, "ts": int(self._clock())}
        return ok

    def _emit_alert(self, label, detail):
        self.state["alerts"] += 1
        rec = {"ts": int(self._clock()), "step": label, "detail": detail}
        self._alerts.append(rec)
        os.makedirs(ALERT_DIR, exist_ok=True)
        path = os.path.join(ALERT_DIR, f"daemon-{time.strftime('%Y%m%d')}.jsonl")
        with open(path, "a", encoding="utf-8") as f:  # 只增不覆盖
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # ------------------------------------------------------------------
    def run_once(self, now=None):
        """跑一轮 patrol；距上次 test 超过 test_interval 则追加一轮 test。"""
        now = self._clock() if now is None else now
        self._run_step(["patrol"], "patrol")
        self.state["patrols"] += 1
        if not hasattr(self, "_last_test") or (now - self._last_test) >= self.test_interval:
            self._run_step(["test"], "test")
            self.state["tests"] += 1
            self._last_test = now
        return dict(self.state)

    def run_forever(self):
        last = self._clock()
        while True:
            self.run_once(now=last)
            self._sleeper(self.patrol_interval)
            last = self._clock()


def main():
    ap = argparse.ArgumentParser(description="进化轮守护驱动（G4 备料版）")
    ap.add_argument("--once", action="store_true", help="单轮自检，不循环")
    ap.add_argument("--patrol-interval", type=int, default=3600)
    ap.add_argument("--test-interval", type=int, default=86400)
    a = ap.parse_args()
    d = EvolutionDaemon(a.patrol_interval, a.test_interval)
    if a.once:
        print(json.dumps(d.run_once(), ensure_ascii=False))
    else:
        d.run_forever()


if __name__ == "__main__":
    main()
