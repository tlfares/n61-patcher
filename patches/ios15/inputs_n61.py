"""Build iOS 15 inputs with N61 native and N71 phone donor identities.

The derived directory names n56/n66 are retained for the current iOS 15
patch implementations; their contents are extracted from N61 and N71 IPSWs.
"""
from pathlib import Path
import zipfile

from patches.shared.impl.inputs import extract

OUTPUTS = (
    "j96/KernelCache", "j96/kernel.raw", "j96/StaticTrustCache",
    "n66/kernel.raw", "n66/DeviceTree.jsonc", "n56/kernel.raw",
    "n56/DeviceTree.jsonc",
)


def generate(n56, n66, j96, out):
    source = Path(out)
    source.mkdir(parents=True, exist_ok=True)
    for name, board, archive_path in (
        ("j96", "j96ap", j96),
        ("n66", "n71ap", n66),
    ):
        print(f"Extract {board} 19H422", flush=True)
        with zipfile.ZipFile(archive_path) as archive:
            extract(archive, board, "19H422", source / name)

    print("Extract N61 native iOS 12.5.8 hardware inputs", flush=True)
    with zipfile.ZipFile(n56) as archive:
        extract(archive, "n61ap", "16H88", source / "n56")
    return source
