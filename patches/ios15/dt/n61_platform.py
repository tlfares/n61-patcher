"""Apply the shared A8 platform metadata to the native iPhone 6 tree."""
import json
from pathlib import Path

from core.patch import Patch
from core.tools import run
from patches.shared.impl.dt.dt_patch import load_jsonc, find_node_by_path
from patches.shared.impl.dt.n56_platform import configure


class N61Platform(Patch):
    id = "dt.n61_platform"
    layer = "dt"
    feature = "core"
    requires = ("dt.n61_base",)
    note = "N61 native A8 DRAM/GPIO/DART/NVRAM policy"

    def apply(self, ctx, art):
        source = Path(ctx.wk("DeviceTree.jsonc"))
        tree = load_jsonc(source)
        report = configure(tree, ctx.t["device"], watch=False)
        xart = find_node_by_path(tree["device-tree"],
                                 ["arm-io", "sep", "iop-sep-nub", "xART"])
        if xart is not None:
            raise ValueError("N61/A8 tree unexpectedly contains the N71/A9 xART node")
        report.update(xart_device_tree_present=False,
                      sep_hardware_policy="preserve native N61/A8 SEP subtree")
        ctx.patch_reports[self.id] = report
        source.write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n")
        output = ctx.wk("DeviceTree.n61.platform.raw")
        run([ctx.tool("devicetree-repack"), str(source), output])
        return output
