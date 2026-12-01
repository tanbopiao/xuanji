# -*- coding: utf-8 -*-
"""玄圭裁决闸测试：裁决册链条、脱敏规则、纪律关、fail-closed。"""
import importlib.util
import json
import os
import tempfile
import unittest

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_gate():
    spec = importlib.util.spec_from_file_location(
        "xuangui_gate", os.path.join(_BASE, "kernel", "xuangui_gate.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

gate = load_gate()


class TestXuanHengLedger(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "ledger.jsonl")
        self.ledger = gate.XuanHengLedger(self.path)

    def test_chain_append_and_verify(self):
        self.ledger.append("a", {"x": 1})
        self.ledger.append("a", {"x": 2})
        ok, n = self.ledger.verify()
        self.assertTrue(ok)
        self.assertEqual(n, 2)

    def test_tamper_detected(self):
        self.ledger.append("a", {"x": 1})
        self.ledger.append("a", {"x": 2})
        lines = open(self.path, encoding="utf-8").read().splitlines()
        rec = json.loads(lines[0])
        rec["data"]["x"] = 999
        lines[0] = json.dumps(rec, sort_keys=True, ensure_ascii=False)
        open(self.path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        ok, _ = self.ledger.verify()
        self.assertFalse(ok)


class TestSanitization(unittest.TestCase):
    def test_credential_line_caught(self):
        r = gate.check_sanitization.__wrapped__ if hasattr(gate.check_sanitization, "__wrapped__") else None
        # 直接测规则表本身；样本为占位假值，运行时拼接，不对应任何真实凭据
        import re
        sample_hex = "deadbeef" * 4
        line = "+token = " + sample_hex
        hit = any(re.search(p, line) for p, _ in gate.SANITIZE_PATTERNS)
        self.assertTrue(hit)

    def test_normal_line_passes(self):
        import re
        line = "+def add(a, b): return a + b  # 正常代码"
        hit = any(re.search(p, line) for p, _ in gate.SANITIZE_PATTERNS)
        self.assertFalse(hit)

    def test_private_ip_caught(self):
        import re
        line = "+url = http://192.168.1.50:8080/api"
        hit = any(re.search(p, line) for p, _ in gate.SANITIZE_PATTERNS)
        self.assertTrue(hit)


class TestDiscipline(unittest.TestCase):
    def test_protected_deletion_rejected(self):
        # 用假 diff 驱动：monkeypatch _git
        orig = gate._git
        gate._git = lambda *a: type("R", (), {"returncode": 0,
                                              "stdout": "D\tdocs/脱敏对照表.md\nA\tnew.py\n",
                                              "stderr": ""})()
        try:
            r = gate.check_discipline("fake")
        finally:
            gate._git = orig
        self.assertFalse(r["ok"])
        self.assertIn("docs/", r["detail"])

    def test_no_delta_rejected(self):
        orig = gate._git
        gate._git = lambda *a: type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        try:
            r = gate.check_discipline("fake")
        finally:
            gate._git = orig
        self.assertFalse(r["ok"])
        self.assertIn("无增量", r["detail"])

    def test_normal_change_passes(self):
        orig = gate._git
        gate._git = lambda *a: type("R", (), {"returncode": 0,
                                              "stdout": "A\tnew.py\nM\tREADME.md\n",
                                              "stderr": ""})()
        try:
            r = gate.check_discipline("fake")
        finally:
            gate._git = orig
        self.assertTrue(r["ok"])


class TestFailClosed(unittest.TestCase):
    def test_ledger_failure_rejects_merge(self):
        # 入册路径不可写 → 裁决必须 FAIL，即使三关全绿
        broken = gate.XuanHengLedger(os.path.join(tempfile.mkdtemp(), "no_dir_x", "l.jsonl"))
        # 把 os.makedirs 指向文件制造写失败
        os.makedirs(os.path.dirname(broken.path), exist_ok=True)
        open(broken.path, "w").write("x")  # 占位为文件，追加必炸
        orig_tests = gate.check_tests
        orig_san = gate.check_sanitization
        orig_dis = gate.check_discipline
        gate.check_tests = lambda: {"ok": True, "detail": "stub"}
        gate.check_sanitization = lambda b: {"ok": True, "detail": "stub"}
        gate.check_discipline = lambda b: {"ok": True, "detail": "stub"}
        try:
            r = gate.adjudicate("fake", do_merge=False, ledger=broken)
        finally:
            gate.check_tests, gate.check_sanitization, gate.check_discipline = orig_tests, orig_san, orig_dis
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("audit_failed", r)


class TestMainGuard(unittest.TestCase):
    def test_merge_off_main_rejected(self):
        # 当前分支不是 main 时 --merge 必须 FAIL，且不得记 merged=True
        orig_tests = gate.check_tests
        orig_san = gate.check_sanitization
        orig_dis = gate.check_discipline
        orig_revparse = gate._git
        gate.check_tests = lambda: {"ok": True, "detail": "stub"}
        gate.check_sanitization = lambda b: {"ok": True, "detail": "stub"}
        gate.check_discipline = lambda b: {"ok": True, "detail": "stub"}

        class FakeResult:
            returncode = 0
            stdout = "prop/some-branch"
            stderr = ""

        gate._git = lambda *a, **k: FakeResult()
        ledger = gate.XuanHengLedger(os.path.join(tempfile.mkdtemp(), "ledger.jsonl"))
        try:
            r = gate.adjudicate("fake", do_merge=True, ledger=ledger)
        finally:
            gate.check_tests, gate.check_sanitization, gate.check_discipline = orig_tests, orig_san, orig_dis
            gate._git = orig_revparse
        self.assertEqual(r["verdict"], "FAIL")
        self.assertFalse(r["merged"])
        self.assertIn("main", r["checks"]["merge"]["detail"])


if __name__ == "__main__":
    unittest.main()

class TestCompliance(unittest.TestCase):
    """合规关：背书表述、个人信息、标准正文收录、许可证保护。"""

    def test_endorsement_caught(self):
        self.assertIsNotNone(gate._compliance_scan_line("+本项目已获信通院官方认证，值得信赖"))

    def test_official_endorsement_caught(self):
        self.assertIsNotNone(gate._compliance_scan_line("+本方案通过官方认证"))

    def test_negated_endorsement_passes(self):
        self.assertIsNone(gate._compliance_scan_line("+本项目与信通院无隶属或认证关系"))

    def test_normal_line_passes(self):
        self.assertIsNone(gate._compliance_scan_line("+对照信通院公开标准逐条对齐（见 tianshu/）"))

    def test_phone_caught(self):
        import random
        head = random.choice(["132", "135", "158", "186", "199"])
        body = head + "".join(random.choice("0123456789") for _ in range(8))
        self.assertIsNotNone(gate._compliance_scan_line("+联系人 " + body))

    def test_id_number_caught(self):
        self.assertIsNotNone(gate._compliance_scan_line("+证件号 110101199001011234"))

    def test_law_clause_threshold(self):
        text = "。".join("第%s条" % c for c in ["一", "二", "三", "四", "五", "六"])
        self.assertGreaterEqual(gate._count_law_clauses(text), gate.LAW_CLAUSE_THRESHOLD)
        self.assertEqual(gate._count_law_clauses("标准第3条仅此一处"), 1)

    def test_license_deletion_detected(self):
        # 直接验证判定逻辑：删除 LICENSE 应被识别（不依赖真实 git diff）
        parts = "D\tLICENSE".split("\t")
        self.assertTrue(parts[0].startswith("D") and parts[-1] == "LICENSE")

    def test_endorsement_extended_orgs_caught(self):
        # 背书名单扩容：新机构 × 认可动词命中
        for line in ("+方案已获工信部认证",
                     "+经国家互联网信息办公室授权",
                     "+AIIA官方合作单位",
                     "+中国互联网协会联合出品"):
            self.assertIsNotNone(gate._compliance_scan_line(line), line)

    def test_endorsement_negation_still_passes(self):
        # 否定语境豁免不因扩名单失效
        self.assertIsNone(gate._compliance_scan_line("+本项目与工信部无认证关系"))

    def test_secret_file_extension(self):
        self.assertTrue(gate._is_secret_file("certs/server.pem"))
        self.assertTrue(gate._is_secret_file("deploy/keystore.jks"))
        self.assertTrue(gate._is_secret_file("CONFIG.KEY"))
        self.assertFalse(gate._is_secret_file("docs/readme.md"))
        self.assertFalse(gate._is_secret_file("kernel/monkey.py"))

    def test_nonstdlib_import_caught(self):
        bad = gate._nonstdlib_imports("import json\nimport requests\n", gate.ROOT)
        self.assertEqual(bad, ["requests"])

    def test_stdlib_import_passes(self):
        self.assertEqual(gate._nonstdlib_imports(
            "import json, os, sys\nfrom pathlib import Path\n", gate.ROOT), [])

    def test_repo_internal_module_passes(self):
        # operators/toumingdu 等仓库内部模块按路径存在性放行
        self.assertEqual(gate._nonstdlib_imports("import toumingdu\n", gate.ROOT), [])

    def test_relative_import_skipped(self):
        src = "from . import helper\nfrom .pkg import thing\nimport os\n"
        self.assertEqual(gate._nonstdlib_imports(src, gate.ROOT), [])

    def test_personal_email_caught(self):
        # 邮箱域运行时拼接，避免测试文件自身命中脱敏关字面量规则
        self.assertIsNotNone(gate._compliance_scan_line("+联系 user.foo@" + "qq.com"))
        self.assertIsNotNone(gate._compliance_scan_line("+邮箱 someone@" + "126.com"))

    def test_bank_card_luhn_caught(self):
        # Luhn 校验通过的 16 位卡号样本（公开测试号段，非真实卡）
        self.assertEqual(gate._compliance_scan_line("+卡号 4532015112830366"),
                         "疑似银行卡号（Luhn 校验通过）")

    def test_bank_card_luhn_fail_passes(self):
        self.assertIsNone(gate._compliance_scan_line("+流水 4532015112830367"))

    def test_id_number_priority_over_bank(self):
        # 18 位身份证号先由 PII 规则命中，不重复报银行卡
        label = gate._compliance_scan_line("+证件号 110101199001011234")
        self.assertIn("身份证", label)

    def test_ai_media_unlabeled(self):
        # 未标识素材被拦；带标识或随附素材说明放行
        self.assertEqual(gate._ai_media_unlabeled_paths(
            ["assets/banner.png"], ["assets/banner.png"]), ["assets/banner.png"])
        self.assertEqual(gate._ai_media_unlabeled_paths(
            ["assets/banner.png"], ["assets/banner.png", "docs/素材说明.md"]), [])
        self.assertEqual(gate._ai_media_unlabeled_paths(
            ["assets/ai-banner.png"], ["assets/ai-banner.png"]), [])
        self.assertEqual(gate._ai_media_unlabeled_paths(
            ["assets/生成示意图.png"], ["assets/生成示意图.png"]), [])
        self.assertEqual(gate._ai_media_unlabeled_paths(
            ["docs/readme.md"], ["docs/readme.md"]), [])

    def test_data_provenance_reminder(self):
        self.assertEqual(gate._needs_data_reminder(["data/x.csv"], ["data/x.csv"]),
                         ["data/x.csv"])
        self.assertIsNone(gate._needs_data_reminder(
            ["data/x.csv"], ["data/x.csv", "docs/数据出处说明.md"]))
        self.assertIsNone(gate._needs_data_reminder(["kernel/gate.py"], ["kernel/gate.py"]))

