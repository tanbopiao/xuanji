"""出口脱敏 —— 道统算子谱（fanjian）

道统出处：反鉴映照，出仓留影不留形。
工程映射：出口前把受管域明文替换为不可反推的域代号 + 截断指纹；未命中零侵入，
          不改本地真值，只改变外发表示。
生长纪律：本地生长自由，推送远端需维护者发令。
"""

import copy
import hashlib
import hmac
import json
import os
import re

# 结构敏感项：本地路径 / 会话号 / 人数件数 / 长哈希（通用模式，不含私有语义）
_STRUCT_PATTERNS = [
    (re.compile(r"(/[A-Za-z0-9_\u4e00-\u9fa5.\-]+){2,}"), "<path:redacted>"),
    (re.compile(r"SESS-[A-Za-z0-9\-]+"), "<session:redacted>"),
    (re.compile(r"\d+\s*(人|件|个文件|文件|包)"), "<count:redacted>"),
    (re.compile(r"[0-9a-f]{32,}"), "<hash:redacted>"),
]

DEFAULT_DOMAIN_CODE = "DOM-X0"


def _resolve_salt(salt):
    if salt:
        return salt.encode("utf-8") if isinstance(salt, str) else salt
    return os.urandom(32)


def fingerprint(text, salt):
    """不可逆截断指纹：外部可核对是否同一条，无法反推语义。"""
    return hmac.new(salt, text.encode("utf-8"), hashlib.sha256).hexdigest()[:16]


def _scrub_str(text, terms, code):
    low = text.lower()
    hit = any(t.lower() in low for t in terms)
    if not hit:
        return text, False
    for t in terms:
        text = re.sub(re.escape(t), code, text, flags=re.I)
    for rx, rep in _STRUCT_PATTERNS:
        text = rx.sub(rep, text)
    return text, True


def sanitize(obj, terms, code, salt, hits=None):
    """递归脱敏；返回 (脱敏对象, 命中计数)。"""
    if hits is None:
        hits = {"domain": 0}
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            nk, kh = _scrub_str(str(k), terms, code)
            if kh:
                hits["domain"] += 1
            out[nk] = sanitize(v, terms, code, salt, hits)
        return out
    if isinstance(obj, list):
        return [sanitize(x, terms, code, salt, hits) for x in obj]
    if isinstance(obj, str):
        clean, hit = _scrub_str(obj, terms, code)
        if hit:
            hits["domain"] += 1
        return clean
    return obj


def sanitize_value(value, domain_terms=None, domain_code=DEFAULT_DOMAIN_CODE, salt=None):
    """命中受管域才脱敏；未命中原样返回（零侵入）。"""
    terms = domain_terms or []
    key = _resolve_salt(salt)
    hits = {"domain": 0}
    clean = sanitize(value, terms, domain_code, key, hits)
    if hits["domain"] == 0:
        return value
    if not isinstance(clean, dict):
        clean = {"payload": clean}
    clean["_mirror"] = {
        "mode": "ORTHOGONAL",
        "fp": fingerprint(json.dumps(value, ensure_ascii=False, sort_keys=True), key),
        "redacted": hits["domain"],
        "domain_code": domain_code,
    }
    return clean


class MirrorShield:
    """出口脱敏门面：受管域词表可注入，脱敏台账只增不覆盖。"""

    def __init__(self, domain_terms=None, domain_code=DEFAULT_DOMAIN_CODE, salt=None):
        self.terms = list(domain_terms or [])
        self.code = domain_code
        self.salt = salt
        self._ledger = []
        self._seq = 0

    def sanitize(self, value):
        clean = sanitize_value(value, self.terms, self.code, self.salt)
        if isinstance(clean, dict) and "_mirror" in clean:
            self._seq += 1
            self._ledger.append({
                "seq": self._seq,
                "redacted": clean["_mirror"]["redacted"],
                "fp": clean["_mirror"]["fp"],
            })
        return clean

    def ledger(self) -> list:
        """返回台账深拷贝；外部改动不影响原账。"""
        return copy.deepcopy(self._ledger)

    def describe(self) -> dict:
        return {"name": "fanjian", "role": "出口脱敏与镜像指纹，对外只见代号不可反推",
                "stage": "m1", "terms": len(self.terms)}
