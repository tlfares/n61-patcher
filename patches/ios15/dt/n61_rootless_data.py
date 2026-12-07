"""Bind rootless Data15 mount flags after the N61 System/Data paths are set."""
import json
from pathlib import Path

from core.patch import Patch
from core.tools import run
from patches.shared.impl.dt.dt_patch import load_jsonc
from patches.ios15.impl.dt.rootless_data import configure


class N61RootlessData(Patch):
    id = "dt.n61_rootless_data"
    layer = "dt"
    feature = "rootless"
    requires = ("dt.n61_boot_volumes", "kc.ssv_livefs")
    after = ("dt.n61_boot_volumes",)
    note = "N61 rootless System15/Data15 mount policy"

    def apply(self, ctx, art):
        if ctx.t["system_policy"].get("bootstrap_storage") != "data":
            raise ValueError("N61 rootless DT requires Data15 bootstrap storage")
        source = Path(ctx.wk("DeviceTree.jsonc"))
        tree = load_jsonc(source)
        ctx.patch_reports[self.id] = configure(
            tree, ctx.t["mounts"]["system_b"], ctx.t["mounts"]["data_b"])
        source.write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n")
        output = ctx.wk("DeviceTree.n61.rootless.raw")
        run([ctx.tool("devicetree-repack"), str(source), output])
        return output
