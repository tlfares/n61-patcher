"""N61 iOS 16 的构建输入。

沿用 n56 ios16 的目录约定（derived 里 n56/n66 名字保留给现有补丁实现），
内容换成 N61（iOS 12.5.8 原生）与 N71（iPhone 6s 4.7" 15.8.8）。
"""
import shutil
import subprocess
import zipfile
from pathlib import Path

from patches.n56.shared.impl.inputs import extract
from patches.n56.ios16.inputs import OUTPUTS as _N56_OUTPUTS

OUTPUTS = _N56_OUTPUTS
IOS15_OUTPUTS = ("j96/KernelCache", "j96/kernel.raw", "j96/StaticTrustCache",
                 "n66/kernel.raw", "n66/DeviceTree.jsonc", "n56/kernel.raw", "n56/DeviceTree.jsonc")


def _ios15_inputs(ctx, out):
    out.mkdir(parents=True, exist_ok=True)
    for name, board, key in (("j96", "j96ap", "j96"), ("n66", "n71ap", "n66")):
        print(f"提取 {board} 19H422", flush=True)
        with zipfile.ZipFile(ctx.ipsw_input(key)) as z:
            extract(z, board, "19H422", out / name)
    print("提取 N61 原生 iOS 12.5.8 输入", flush=True)
    with zipfile.ZipFile(ctx.ipsw_input("n56")) as z:
        extract(z, "n61ap", "16H88", out / "n56")


def generate_for(ctx):
    root = Path(ctx.derived_root)
    ios15 = (root / "../ios15-19H422").resolve()
    if not all((ios15 / n).is_file() for n in IOS15_OUTPUTS):
        _ios15_inputs(ctx, ios15)
    j42d = (root / "../ios16-20M73/j42d").resolve()
    kc, raw = j42d / "KernelCache", j42d / "kernel.raw"
    if not (kc.is_file() and raw.is_file()):
        j42d.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ctx.ipsw_input("j42d")) as z, z.open("kernelcache.release.j42d") as s, \
                kc.open("wb") as d:
            shutil.copyfileobj(s, d)
        subprocess.run([ctx.tool("img4"), "-i", str(kc), "-o", str(raw)], check=True, capture_output=True)
    from patches.n56.ios16.impl.kc.transplant.apply import donor_8plus
    donor_8plus()   # D21 内核（sandbox_platform / transplant 都要读）
