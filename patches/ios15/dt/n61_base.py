"""Build the N61 hardware DeviceTree and merge iOS 15 mount metadata."""
from pathlib import Path

from core.patch import Patch
from core.tools import run
from patches.ios15.impl.dt.n61_merge import build


class N61Base(Patch):
    id = "dt.n61_base"
    layer = "dt"
    role = "base"
    feature = "core"
    scope = "version"
    note = "Native N61 hardware with J96 iOS 15 filesystem nodes"

    def apply(self, ctx, art=None):
        ctx.ensure_derived()
        source = Path(ctx.derived_root)
        json_path = Path(ctx.wk("DeviceTree.jsonc"))
        raw_path = Path(ctx.wk("DeviceTree.n61.ios15.raw"))
        build(source / "n56/DeviceTree.jsonc", source / "j96/DeviceTree.jsonc", json_path)
        run([ctx.tool("devicetree-repack"), str(json_path), str(raw_path)])
        return str(raw_path)
