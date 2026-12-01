#!/usr/bin/env python3
#
# Copyright 2026 元极恒一
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# -*- coding: utf-8 -*-
"""dependency_admission.py — 外部依赖准入裁决（规则包，2026-12-01 提炼自准入评审表）

来源：开源 Agent 依赖准入评审表（2026-11-28 定版，官网公开页
whitepaper/dependency-admission-checklist-20261128.html）。把「先过硬门槛、
再答五问、按档定去留」的评审口径固化为机器可复算的裁决器。

流程（fail-closed）：
1. 五道硬门槛（任一非 pass 即暂缓，不进五问）：
   license 许可证兼容 / maintenance 维护活跃 / concentration 贡献集中度 /
   maintainer_route 维护方商业路线可控 / protocol_support 协议支持度；
2. 五问逐问答档：real_problem 真问题吗 / verifiable 证据可验证吗 /
   alignment 对位自身主线吗 / architectural 架构级还是表层 /
   cost_aware 成本与人力可承受吗；
3. 判定：
   - 架构级且对位主线 → admit_proposal（提案候选，报决策者拍板）；
   - 表层但有用 → admit_light（轻量吸收）；
   - 其余 → reject（沉底）；
   - 门槛缺失或未过 → hold（暂缓，缺什么补什么）。

零依赖，纯标准库。本模块只做口径裁决，不替人判断事实——
门槛与五问的答档由评审者依据证据填写，本裁决器保证口径一致、不跳步。
"""

import json
from typing import Any, Dict, List

__version__ = "0.1"

HARD_GATES = (
    "license",
    "maintenance",
    "concentration",
    "maintainer_route",
    "protocol_support",
)

FIVE_QUESTIONS = (
    "real_problem",
    "verifiable",
    "alignment",
    "architectural",
    "cost_aware",
)

VERDICTS = ("admit_proposal", "admit_light", "hold", "reject")


def evaluate(record: Dict[str, Any]) -> Dict[str, Any]:
    """对一份准入评审记录做裁决。

    record 形如：
        {
          "name": "some-dependency",
          "gates": {"license": "pass", "maintenance": "pass", ...},
          "questions": {"real_problem": true, "verifiable": true,
                         "alignment": true, "architectural": true,
                         "cost_aware": true}
        }
    返回 {"verdict": ..., "reasons": [...]}；verdict 取值见 VERDICTS。
    """
    reasons: List[str] = []
    gates = record.get("gates")
    if not isinstance(gates, dict):
        return {"verdict": "hold", "reasons": ["门槛记录缺失，fail-closed 暂缓"]}

    missing = [g for g in HARD_GATES if g not in gates]
    if missing:
        reasons.append(f"硬门槛未答：{','.join(missing)}，暂缓")
    failed = [g for g in HARD_GATES if gates.get(g) not in (None,) and gates[g] != "pass"]
    if failed:
        reasons.append(f"硬门槛未过：{','.join(failed)}，暂缓")
    if reasons:
        return {"verdict": "hold", "reasons": reasons}

    questions = record.get("questions")
    if not isinstance(questions, dict):
        return {"verdict": "hold", "reasons": ["五问记录缺失，fail-closed 暂缓"]}
    unanswered = [q for q in FIVE_QUESTIONS if q not in questions]
    if unanswered:
        return {"verdict": "hold",
                "reasons": [f"五问未答：{','.join(unanswered)}，暂缓"]}

    if questions.get("architectural") and questions.get("alignment"):
        reasons.append("架构级且对位主线，提案候选，报决策者拍板")
        return {"verdict": "admit_proposal", "reasons": reasons}
    if questions.get("alignment") or questions.get("real_problem"):
        reasons.append("表层有用，轻量吸收")
        return {"verdict": "admit_light", "reasons": reasons}
    reasons.append("五问不过关，沉底")
    return {"verdict": "reject", "reasons": reasons}


def load_records(path: str) -> List[Dict[str, Any]]:
    """从 JSON 文件载入评审记录（单对象或数组）。"""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]
