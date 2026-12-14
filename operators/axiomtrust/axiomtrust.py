"""玄圭英文别名桥 —— 道统算子谱（axiomtrust）
道统出处：信任公理化
工程映射：对外英文语境的信任语义桥（内层回执原样经玄圭，外层加语境信封）
生长纪律：本地生长自由，推送远端需维护者发令。
"""
import importlib.util
import os
import sys

# 定位玄圭核心层：优先 sys.path，其次按文件路径加载（只读不改）
_XUANGUI_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "xuangui")

def _load_trustgate():
    try:
        if _XUANGUI_DIR not in sys.path:
            sys.path.insert(0, _XUANGUI_DIR)
        import trustgate_core
        return trustgate_core
    except ImportError:
        spec = importlib.util.spec_from_file_location(
            "trustgate_core", os.path.join(_XUANGUI_DIR, "trustgate_core.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

TRUSTGATE = _load_trustgate()

# 术语映射表：中文道统词 → 英文语境词（双向完整，≥6 条）
GLOSSARY = {
    "玄圭": "Dark Jade Tablet",
    "验签": "verify receipt",
    "锚点": "anchor",
    "回执": "receipt",
    "拒判": "rejected",
    "红队探针": "red-team probe",
    "新鲜度": "freshness",
}

class TrustBridge:
    """玄圭英文桥：签发与验签全走玄圭原函数，外层信封只加英文语境标签。"""

    def describe(self) -> dict:
        return {"name": "axiomtrust", "role": "对外英文语境的信任语义桥",
                "stage": "m1", "glossary": len(GLOSSARY)}

    def make_receipt_en(self, payload, key, anchor=None):
        """签发回执：直接调玄圭原函数，外层信封标注英文语境，不碰内层回执。"""
        receipt = TRUSTGATE.make_receipt(payload, key, anchor=anchor)
        envelope = {
            "lexicon": "axiomtrust",
            "operator": "Dark Jade Tablet (xuangui)",
            "action": "make receipt",
            "context": "english-facing bridge; inner receipt untouched",
            "receipt": receipt,
        }
        return envelope

    def verify_receipt_en(self, envelope, key, expected_anchor=None,
                          freshness_seconds=None):
        """验签：取信封内层回执交玄圭原判，拒判译为英文语义（'rejected' 系词）。

        信封形或缺失内层回执一律 rejected（非玄圭原验对象，入口即拒）。
        """
        if not isinstance(envelope, dict) or "receipt" not in envelope:
            return {"verdict_en": "rejected", "reason_en": "malformed envelope",
                    "verdict": None, "reasons": ["信封形或内层回执缺失"]}
        receipt = envelope["receipt"]
        r = TRUSTGATE.verify_receipt(receipt, key, expected_anchor=expected_anchor,
                                     freshness_seconds=freshness_seconds)
        verdict_en = "accepted" if r["verdict"] == "ACCEPTED" else "rejected"
        reason_en = ("signature verified; receipt intact"
                     if verdict_en == "accepted"
                     else "verification failed: " + "; ".join(r["reasons"]))
        return {"verdict_en": verdict_en, "reason_en": reason_en,
                "verdict": r["verdict"], "reasons": r["reasons"],
                "evidence": r["evidence"]}

    @staticmethod
    def glossary():
        """返回固定术语映射表（双向可逆）。"""
        return dict(GLOSSARY)

    @staticmethod
    def glossary_reverse():
        """英文 → 中文反向映射。"""
        return {v: k for k, v in GLOSSARY.items()}
