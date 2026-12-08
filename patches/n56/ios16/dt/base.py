"""原生设备树 + 15.8.8 文件系统节点（N56：N66 节点；N61：J96 节点，原生 N61 树）。"""
from pathlib import Path

from core.patch import Patch
from core.tools import run
from patches.n56.shared.impl.dt.dt_patch import patch_native


class DeviceTree(Patch):
    id = "dt.base"
    layer = "dt"
    role = "base"
    note = "原生设备树 + 15.8.8 文件系统节点"

    def apply(self, ctx, art=None):
        output = Path(ctx.wk("DeviceTree.raw"))
        if ctx.t["device"]["id"] == "n61":
            from patches.n61.dt_merge import build
            json_path = Path(ctx.wk("DeviceTree.jsonc"))
            build(Path(ctx.donor("n56_dt")), Path(ctx.donor("j96_dt")), json_path, Path(ctx.donor("n66_dt")))
            run([ctx.tool("devicetree-repack"), str(json_path), str(output)])
            return str(output)
        patch_native(Path(ctx.donor("n56_dt")), Path(ctx.donor("n66_dt")),
                     Path(ctx.wk("DeviceTree.jsonc")), output, ctx.tool("devicetree-repack"))
        return str(output)
