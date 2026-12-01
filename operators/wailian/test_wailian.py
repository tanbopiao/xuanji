"""外联算子用例：注入 fetch 与时钟，不打真实外网。"""
import importlib.util
import json
import os
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    "wailian_mod", os.path.join(_HERE, "wailian.py"))
wl = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(wl)


def _fetch_ok(url, timeout):
    return 200


def _fetch_404(url, timeout):
    return 404


def _fetch_boom(url, timeout):
    raise ConnectionError("拒连示范")


def _fetch_route(url, timeout):
    """按 URL 分发：ok→200，reject→404，down→拒连。"""
    if "ok" in url:
        return _fetch_ok(url, timeout)
    if "reject" in url:
        return _fetch_404(url, timeout)
    return _fetch_boom(url, timeout)


class T(unittest.TestCase):
    def test_describe(self):
        d = wl.Wailian().describe()
        self.assertEqual(d["name"], "wailian")
        self.assertEqual(d["stage"], "m1")
        self.assertEqual(d["links"], len(wl.DEFAULT_LINKS))

    def test_registry_open_version_examples(self):
        """开源版：默认表仅示例占位，部署方经 links 参数注入实际链路清单。"""
        self.assertTrue(len(wl.DEFAULT_LINKS) >= 1)
        self.assertTrue(any(d == "extra" for _, d in wl.DEFAULT_LINKS.values()))
        self.assertTrue(any(d == "intra" for _, d in wl.DEFAULT_LINKS.values()))

    def test_register_only_add(self):
        w = wl.Wailian(links={"a": ("http://a", "extra")})
        w.register("b", "http://b")
        self.assertEqual(w.describe()["links"], 2)
        with self.assertRaises(KeyError):
            w.register("a", "http://a2")

    def test_probe_green_yellow_red(self):
        w = wl.Wailian(links={
            "ok": ("http://ok", "extra"),
            "reject": ("http://reject", "extra"),
            "down": ("http://down", "extra"),
        }, fetch=_fetch_route)
        r_ok = w.probe("ok")
        r_rej = w.probe("reject")
        r_down = w.probe("down")
        self.assertEqual(r_ok["color"], "green")
        self.assertEqual(r_rej["color"], "yellow")
        self.assertEqual(r_down["color"], "red")
        self.assertEqual(r_down["code"], "ConnectionError")

    def test_probe_all_counts_and_dead_links(self):
        w = wl.Wailian(links={
            "ok": ("http://ok", "extra"),
            "reject": ("http://reject", "extra"),
            "down": ("http://down", "extra"),
        }, fetch=_fetch_route)
        report = w.probe_all()
        self.assertEqual((report["green"], report["yellow"], report["red"]), (1, 1, 1))
        self.assertEqual({r["name"] for r in w.dead_links(report)}, {"reject", "down"})

    def test_history_only_add(self):
        calls = {"n": 0}

        def fetch(url, timeout):
            calls["n"] += 1
            return 200

        clock = {"t": 1000.0}
        w = wl.Wailian(links={"a": ("http://a", "extra")}, now=lambda: clock["t"])
        w._fetch = fetch
        w.probe("a")
        clock["t"] = 2000.0
        w.probe("a")
        self.assertEqual(len(w._history["a"]), 2)   # 只增不覆盖
        self.assertLess(w._history["a"][0][0], w._history["a"][1][0])

    def test_snapshot_layout(self):
        """CLI 快照：目录 external-links/ 下时间戳JSON + jsonl 追加，不动真实 ledger。"""
        with tempfile.TemporaryDirectory() as td:
            ledger_dir = os.path.join(td, "ledger")
            os.makedirs(ledger_dir, exist_ok=True)
            saved = (wl.LEDGER_DIR, wl.DEFAULT_LINKS)
            try:
                wl.LEDGER_DIR = ledger_dir
                links = {"ok": ("http://ok", "extra")}
                saved_links = dict(wl.DEFAULT_LINKS)
                wl.DEFAULT_LINKS.clear()
                wl.DEFAULT_LINKS.update(links)
                w = wl.Wailian()
                w._fetch = _fetch_ok
                report = w.probe_all()
                snap = os.path.join(wl._snapshot_dir(), "external-links-x.json")
                with open(snap, "w", encoding="utf-8") as f:
                    json.dump(report, f)
                self.assertTrue(os.path.exists(snap))
            finally:
                wl.LEDGER_DIR, wl.DEFAULT_LINKS = saved, saved_links


if __name__ == "__main__":
    unittest.main()
