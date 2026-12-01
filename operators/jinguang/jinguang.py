"""输入净化防护 —— 道统算子谱（jinguang）
道统出处：护体金光
工程映射：入口处的净化与防护层
生长纪律：本地生长自由，推送远端需维护者发令。
# 生长记录 2026-11-02：内核 M1 落地，用例 6 条全绿
"""

import re

# 控制字符（保留 \t \n \r 这类常规空白）与零宽/隐写字符段
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_ZW_RE = re.compile(r"[\u200b-\u200f\u2060\u2028\u2029\u202a-\u202e\ufeff]")

_DEFAULT_MAX_LEN = 4096


def purify(text: str, max_len: int = _DEFAULT_MAX_LEN):
    """净化一段文本：去控制/零宽字符、HTML 角括号转义、超长截断。

    返回 (clean_text, findings)。findings 每项为 (类型, 位置或数量, 说明)，
    只描述当次输入，不改写历史。
    """
    findings = []
    if not isinstance(text, str):
        text = str(text)
        findings.append(("type", 0, "非字符串输入已转字符串"))

    removed = _ZW_RE.findall(text)
    if removed:
        text = _ZW_RE.sub("", text)
        findings.append(("zero_width", len(removed), f"剔除零宽/隐写字符 {len(removed)} 个"))

    removed_ctrl = _CTRL_RE.findall(text)
    if removed_ctrl:
        text = _CTRL_RE.sub("", text)
        findings.append(("control_char", len(removed_ctrl), f"剔除控制字符 {len(removed_ctrl)} 个"))

    if "<" in text or ">" in text:
        count = text.count("<") + text.count(">")
        text = text.replace("<", "&lt;").replace(">", "&gt;")
        findings.append(("html_escape", count, f"角括号转义 {count} 处"))

    if len(text) > max_len:
        kept = len(text)
        text = text[:max_len]
        findings.append(("truncated", kept - max_len, f"超长截断，保留前 {max_len} 字符"))

    return text, findings


class Shield:
    """金光门面：统一入口净化，保留净化台账（只增不覆盖）。"""

    def __init__(self, max_len: int = _DEFAULT_MAX_LEN):
        self.max_len = max_len
        self._ledger = []          # 只增不覆盖的净化台账
        self._seq = 0

    def purify(self, text: str):
        clean, findings = purify(text, self.max_len)
        if findings:
            self._seq += 1
            self._ledger.append({"seq": self._seq, "findings": findings,
                                 "input_len": len(text), "output_len": len(clean)})
        return clean, findings

    def ledger(self) -> list:
        """返回台账副本；外部改动不影响原账。"""
        import copy
        return copy.deepcopy(self._ledger)

    def describe(self) -> dict:
        return {"name": "jinguang", "role": "入口处的净化与防护层", "stage": "m1"}
