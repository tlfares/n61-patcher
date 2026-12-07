"""Bind the N61 iOS 15 System/Data fstab entries to the replacement slices."""
import json
import os
from pathlib import Path

from core.patch import Patch
from core.tools import run
from patches.shared.impl.dt.boot_volumes import bind_tree
from patches.shared.impl.dt.dt_patch import load_jsonc, find_node_by_path


class N61BootVolumes(Patch):
    id = "dt.n61_boot_volumes"
    layer = "dt"
    feature = "core"
    scope = "version"
    requires = ("dt.n61_platform", "kc.boot_volumes")
    note = "Bind System15/Data15 to N61 slices s4/s6"

    def apply(self, ctx, art):
        source = Path(ctx.wk("DeviceTree.jsonc"))
        tree = load_jsonc(source)
        mounts = ctx.t["mounts"]
        ctx.patch_reports[self.id] = bind_tree(tree, mounts["system_b"], mounts["data_b"])
        if os.environ.get("N61_DIAG_NO_PREBOOT") == "1":
            fstab = find_node_by_path(tree["device-tree"], ["filesystems", "fstab"])
            entries = [entry for entry in fstab if isinstance(entry, list) and any(
                isinstance(p, dict) and p.get("name") == "vol.fs_name" and p.get("value") == "Preboot"
                for p in entry)]
            if len(entries) != 1:
                raise ValueError("expected exactly one Preboot entry")
            fstab.remove(entries[0])
            ctx.patch_reports[self.id]["diagnostic_removed_preboot"] = True
        source.write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n")
        output = ctx.wk("DeviceTree.n61.volumes.raw")
        run([ctx.tool("devicetree-repack"), str(source), output])
        return output
