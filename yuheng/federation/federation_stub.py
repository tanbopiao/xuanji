"""L5 联邦记忆同步接口桩（op_012 联邦拉取 / op_013 联邦合并 / op_014 联邦推送）。

道统出处：联邦同步（多节点协同，拉基线、合并、回推，互不覆盖）。
提炼纪律：记忆网关内网端口与节点拓扑属体系内档案，一道不带出；
本模块只给接口约定与形状校验，真实实现候令后专项提炼。

fail-closed：桩上一切真实同步调用一律 NotImplementedError；
节点端点只允许登记引用名，不允许登记实值地址。
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Tuple

_STUB_MSG = (
    "L5 联邦同步为接口桩：真实拉取/合并/推送依赖记忆网关内网端口与节点拓扑，"
    "属体系内档案，按提炼纪律不随桩下发，候令后专项提炼。"
)


@dataclass(frozen=True)
class FederatedNode:
    """联邦节点的协议形状（只描述结构，不含端点实值）。

    字段约定：
    - node_id:      节点标识，非空字符串；
    - endpoint_ref: 端点引用名（如配置键名、环境变量名），非空字符串；
                    不得填实值地址、端口或内网特征——校验器按此把关；
    - role:         节点角色描述（如 provider/subscriber），非空字符串。
    """

    node_id: str
    endpoint_ref: str
    role: str = "peer"


@dataclass(frozen=True)
class SyncManifest:
    """同步清单的协议形状（只描述结构，不含数据实值）。

    字段约定：
    - node:        目标节点（FederatedNode）；
    - baseline_seq: 基线序号，非负整数——桩只校验类型，
                    真实基线口径属体系内档案；
    - items:       待同步条目标识元组（引用名，非数据实值）；
    - mode:        同步模式，只能为 pull / merge / push。
    """

    node: FederatedNode
    baseline_seq: int = 0
    items: Tuple[str, ...] = ()
    mode: str = "pull"


def validate_node_ref(node: FederatedNode) -> Tuple[bool, Tuple[str, ...]]:
    """校验节点登记形状。返回 (是否合法, 问题列表)。

    只查协议形状：标识与引用名非空；端点必须是引用名，
    出现实值地址特征（含端口冒号、协议头、内网段样式的字符串）即拒。
    """
    problems = []
    if not isinstance(node, FederatedNode):
        return False, ("非 FederatedNode 类型",)
    if not isinstance(node.node_id, str) or not node.node_id.strip():
        problems.append("node_id 须为非空字符串")
    if not isinstance(node.endpoint_ref, str) or not node.endpoint_ref.strip():
        problems.append("endpoint_ref 须为非空引用名")
    elif any(mark in node.endpoint_ref for mark in ("://", ":", " ", "/")):
        problems.append("endpoint_ref 只能是引用名，不得含实值地址特征")
    if not isinstance(node.role, str) or not node.role.strip():
        problems.append("role 须为非空字符串")
    return (len(problems) == 0, tuple(problems))


def validate_manifest(manifest: SyncManifest) -> Tuple[bool, Tuple[str, ...]]:
    """校验同步清单形状。返回 (是否合法, 问题列表)。

    只查协议形状：节点登记合法、基线序号非负、条目为引用名元组、模式合法。
    """
    problems = []
    if not isinstance(manifest, SyncManifest):
        return False, ("非 SyncManifest 类型",)
    node_ok, node_problems = validate_node_ref(manifest.node)
    if not node_ok:
        problems.extend(node_problems)
    if not isinstance(manifest.baseline_seq, int) or manifest.baseline_seq < 0:
        problems.append("baseline_seq 须为非负整数")
    if not isinstance(manifest.items, tuple) or not all(
        isinstance(v, str) and v.strip() for v in manifest.items
    ):
        problems.append("items 须为非空引用名元组")
    if manifest.mode not in ("pull", "merge", "push"):
        problems.append("mode 只能为 pull/merge/push")
    return (len(problems) == 0, tuple(problems))


class FederationStub:
    """联邦同步桩：只定接口，真实拉取/合并/推送一律 NotImplementedError。

    用法约定：调用方先以 validate_* 校验登记与清单形状，再以本桩占位对接；
    合并纪律为只增不覆盖——真实实现落地后，合并不得改写既有条目，
    冲突按体系内档案口径处置（桩上不判定）。
    """

    def pull(self, manifest: SyncManifest) -> Dict[str, Any]:
        """op_012 联邦拉取：从节点拉基线——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def merge(self, local: Dict[str, Any], remote: Dict[str, Any]) -> Dict[str, Any]:
        """op_013 联邦合并：两方条目互不覆盖——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)

    def push(self, manifest: SyncManifest) -> Dict[str, Any]:
        """op_014 联邦推送：回推本方增量——桩上不可得，恒拒。"""
        raise NotImplementedError(_STUB_MSG)
