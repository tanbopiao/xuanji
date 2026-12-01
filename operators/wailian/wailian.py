"""外域HTTP逻辑链路 —— 道统算子谱（wailian）
道统出处：外联通衢，脉动有据
工程映射：通过 HTTP 与全域外域互联网构建逻辑链路——链路注册、探活、
分级判色、快照留痕（只增不覆盖）。本域探测（localhost 网关）同表登记，
标 domain=intra 区分内外，呼应内外域硬隔离法则。
生长纪律：本地生长自由，推送远端需维护者发令。
用法：
    python3 wailian.py --probe          # 全链路探活，快照落 ledger/
    python3 wailian.py --probe --quiet  # 只出摘要行
"""
import json
import os
import subprocess
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_DIR = os.path.join(ROOT, "ledger")

# 外域链路注册表：name -> (url, domain)；只增不覆盖，新链路入表即被盘点
# 开源版：默认表仅示例占位，实际链路清单由部署方自行登记（links 参数注入）
DEFAULT_LINKS = {
    "example-extra":   ("https://example.com",         "extra"),
    "example-intra":   ("http://127.0.0.1:9120",       "intra"),
}

# 判色：2xx/3xx 绿；4xx/5xx 黄（链路通、服务端拒）；异常/超时 红
GREEN_CODES = range(200, 400)


def _default_fetch(url, timeout):
    req = urllib.request.Request(url, method="GET",
                                 headers={"User-Agent": "daotong-wailian/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status


class Wailian:
    """外域HTTP逻辑链路：probe 探活，probe_all 全表巡检，快照只增不覆盖。

    fetch 可注入（测试用），签名 fetch(url, timeout) -> http_status int。
    """

    def __init__(self, links=None, now=None, fetch=None):
        self._links = dict(links) if links else dict(DEFAULT_LINKS)
        self._now = now or time.time
        self._fetch = fetch or _default_fetch
        self._history = {}                   # {name: [(ts, color), ...]} 只增不覆盖

    def describe(self) -> dict:
        return {"name": "wailian", "role": "外域HTTP逻辑链路构建与心跳",
                "stage": "m1", "links": len(self._links)}

    def register(self, name, url, domain="extra"):
        """登记新链路：入表即被后续盘点覆盖；重名覆盖同键视为改表，需留痕调用方自理。"""
        if name in self._links:
            raise KeyError(f"链路已登记，只增不覆盖：{name}")
        self._links[name] = (url, domain)

    def probe(self, name, timeout=6.0):
        """探一条链路：返回 {name,url,domain,color,code,ms,ts}。"""
        url, domain = self._links[name]
        ts = self._now()
        t0 = time.perf_counter()
        try:
            code = self._fetch(url, timeout)
            color = "green" if code in GREEN_CODES else "yellow"
        except Exception as exc:  # noqa: BLE001 —— 探活不得因单链路崩坏中断
            code, color = f"{type(exc).__name__}", "red"
        ms = round((time.perf_counter() - t0) * 1000, 1)
        record = {"name": name, "url": url, "domain": domain,
                  "color": color, "code": code, "ms": ms, "ts": ts}
        self._history.setdefault(name, []).append((ts, color))
        return record

    def probe_all(self, timeout=6.0):
        """全表巡检：逐条探活，返回报告（不落盘，落盘由 CLI 快照负责）。"""
        results = [self.probe(n, timeout=timeout) for n in sorted(self._links)]
        return {
            "ts": self._now(),
            "links": results,
            "green": sum(1 for r in results if r["color"] == "green"),
            "yellow": sum(1 for r in results if r["color"] == "yellow"),
            "red": sum(1 for r in results if r["color"] == "red"),
        }

    def dead_links(self, report):
        """从报告中摘出红/黄链路（绿不列）。"""
        return [r for r in report["links"] if r["color"] != "green"]


def _snapshot_dir():
    path = os.path.join(LEDGER_DIR, "external-links")
    os.makedirs(path, exist_ok=True)
    return path


# 守护自愈（2026-11-14）：沙箱周期回收后台进程，9120 网关消亡窗口实测约 110~126 分钟
# （gw.log 30+ 次启动零崩溃堆栈，系环境清场非网关故障）。宿主无 crontab/cron，
# 故把既定守护口径「红→重试确认→ctl.sh start 拉起→复验」内嵌探活，自动处置仅限此链路。
GW_NAME = "kunlun-gw-9120"
GW_CTL = os.path.normpath(os.path.join(ROOT, os.pardir, "kunlun-gw-9120", "ctl.sh"))


def _selfheal_gateway(report, timeout=6.0):
    """9120 红→复测确认→ctl.sh start→复验；返回处置记录（未触发返回 None）。"""
    gw = next((r for r in report["links"] if r.get("name") == GW_NAME), None)
    if gw is None or gw.get("color") != "red":
        return None
    recheck = Wailian(links={GW_NAME: ("http://127.0.0.1:9120", "intra")})
    confirm = recheck.probe(GW_NAME, timeout=timeout)
    if confirm.get("color") != "red":
        record = {"action": "flap_confirmed_green", "confirm": confirm}
    elif not os.path.exists(GW_CTL):
        record = {"action": "ctl_missing", "ctl": GW_CTL}
    else:
        try:
            subprocess.run(["bash", GW_CTL, "start"], capture_output=True,
                           timeout=30, check=False)
            time.sleep(2)
        except Exception as exc:  # noqa: BLE001 —— 自愈失败不阻断探活报告
            record = {"action": "start_failed", "error": f"{type(exc).__name__}: {exc}"}
        else:
            after = recheck.probe(GW_NAME, timeout=timeout)
            record = {"action": "restarted", "after": after}
            if after.get("color") == "green":
                gw.update(color="green", code=after["code"], ms=after["ms"],
                          ts=after["ts"], healed=True)
    report["selfheal"] = record
    report["green"] = sum(1 for r in report["links"] if r["color"] == "green")
    report["yellow"] = sum(1 for r in report["links"] if r["color"] == "yellow")
    report["red"] = sum(1 for r in report["links"] if r["color"] == "red")
    return record


def run_probe(timeout=6.0, quiet=False):
    """CLI 入口：全链路探活 + 快照落盘（时间戳JSON只增不覆盖 + jsonl追加）。"""
    report = Wailian().probe_all(timeout=timeout)
    selfheal = _selfheal_gateway(report, timeout=timeout)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = os.path.join(_snapshot_dir(), f"external-links-{stamp}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    with open(os.path.join(_snapshot_dir(), "external-links.jsonl"), "a",
              encoding="utf-8") as f:
        f.write(json.dumps({"ts": report["ts"], "green": report["green"],
                            "yellow": report["yellow"], "red": report["red"]},
                           ensure_ascii=False) + "\n")
    line = (f"外联链路 {len(report['links'])} 条：绿 {report['green']}"
            f" / 黄 {report['yellow']} / 红 {report['red']}")
    if not quiet:
        for r in report["links"]:
            mark = {"green": "[绿]", "yellow": "[黄]", "red": "[红]"}[r["color"]]
            line += f"\n{mark} {r['name']:<16} {r['code']} {r['ms']}ms  {r['url']}"
    print(line)
    if selfheal:
        print(f"守护自愈：{selfheal.get('action')} -> "
              f"{selfheal.get('after', {}).get('color', selfheal.get('confirm', {}).get('color', 'n/a'))}")
    print(f"快照：{path}")
    return report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--timeout", type=float, default=6.0)
    args = ap.parse_args()
    if args.probe:
        run_probe(timeout=args.timeout, quiet=args.quiet)
    else:
        ap.print_help()
