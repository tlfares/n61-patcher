"""Replace only the existing N61 iOS 14 System/Data volumes with fresh iOS 15 volumes."""
import plistlib
import os
import shlex
import struct
from pathlib import Path

from core import log
from core.apfs import Apfs, NAME_OFF, ROLE_OFF
from core.overlay import SourceOverlay, parse_source
from core.patch import select
from core.slots_device import delete_slice
from patches.ios15.impl.rootfs.system_policy import require_selection, verify_boot_package


def _name(sb):
    return sb[NAME_OFF:NAME_OFF + 256].split(b"\0")[0].decode(errors="replace")


def _slice(volumes, number):
    return next((volume for volume in volumes if volume[0] == number), None)


def _read_system_build(rd, index):
    rd.mount(index, "/mnt5", ro=True)
    try:
        raw = rd.sh("cat /mnt5/System/Library/CoreServices/SystemVersion.plist 2>/dev/null",
                    check=False)
        if not raw:
            return None
        try:
            return plistlib.loads(raw).get("ProductBuildVersion")
        except Exception:
            return None
    finally:
        rd.umount("/mnt5")


def _preflight_rootfs_sources(ctx, rd):
    """Resolve every selected overlay source before removing the iOS14 pair."""
    checked = []
    try:
        for patch in select(ctx.t)["rootfs"]:
            if patch.id == "rootfs.n56_model_files":
                patch.model, patch.items = patch._items_for_target(ctx)
            if not isinstance(patch, SourceOverlay):
                continue
            for item in patch.items:
                if item.op in ("delete", "bytes-patch"):
                    continue
                kind, profile, relative = parse_source(item.source)
                if kind == "device_s1":
                    source = "/mnt1/" + relative
                    rd.sh("test -e " + shlex.quote(source))
                    expected = item.check.get("sha256")
                    if expected:
                        actual = rd.sh("/usr/bin/shasum -a 256 " + shlex.quote(source)).decode().split()[0]
                        if actual != expected:
                            raise ValueError(f"N61 native source hash mismatch: {source}")
                elif kind == "ipsw":
                    source = Path(ctx.mount_rootfs(profile)) / relative
                    if not source.exists():
                        raise ValueError(f"iOS15 rootfs source is missing: {source}")
                    expected = item.check.get("sha256")
                    if expected and _sha(source) != expected:
                        raise ValueError(f"iOS15 rootfs source hash mismatch: {source}")
                elif kind == "derive":
                    source = Path(patch.derive(ctx, profile, item))
                    if not source.exists():
                        raise ValueError(f"derived rootfs source is missing: {source}")
                elif kind == "patch":
                    source = Path(patch.patch(ctx, profile, item))
                    if not source.exists():
                        raise ValueError(f"generated rootfs source is missing: {source}")
                else:
                    raise ValueError(f"unsupported N61 rootfs source kind: {kind}")
                checked.append(f"{patch.id}:{item.dest}")
        log.log(f"Rootfs source preflight passed ({len(checked)} overlay files); no System/Data volume has been removed.")
    finally:
        ctx.close_source_mounts()


def _sha(path):
    import hashlib
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def replace_pair(ctx, rd, policy):
    """Delete s4/s6 only after verifying the offline boot package and exact iOS14 pair.

    A second invocation is allowed only if both freshly created target volumes
    already exist at the configured slices. Partial or unexpected layouts stop.
    """
    if os.geteuid() != 0:
        log.die("N61 replacement needs root for the following rootfs stream; run the install command with sudo before any volume is removed.")
    require_selection(ctx)
    verify_boot_package(ctx)
    rd.verify_ramdisk()
    rd.mount_install_volume(ctx.t["mounts"]["system12"], "/mnt1", ro=True)
    ctx.verify_device_system(rd)
    rd.require_sep()
    _preflight_rootfs_sources(ctx, rd)

    apfs = Apfs(ctx)
    volumes = apfs.volumes()
    names = {_name(volume[2]): volume for volume in volumes}
    desired = ctx.t["volumes"]["names"]
    expected = policy
    target_system = names.get(desired["system"])
    target_data = names.get(desired["data"])
    if target_system or target_data:
        if (target_system is None or target_data is None
                or target_system[0] != expected["system"]["slice"]
                or target_data[0] != expected["data"]["slice"]
                or (apfs.enc_state(target_data[2]) == "encrypted")
                   != (ctx.t.get("data_protection", "none") == "encrypted")):
            log.die("Found a partial or misplaced iOS 15 pair; refusing to erase any volume.")
        return

    old = {}
    for kind in ("system", "data"):
        rule = expected[kind]
        volume = _slice(volumes, rule["slice"])
        if volume is None or _name(volume[2]) != rule["name"]:
            log.die(f"Refusing replacement: s{rule['slice']} is not the expected {rule['name']} volume.")
        role = struct.unpack_from("<H", volume[2], ROLE_OFF)[0]
        if role != rule["role"]:
            log.die(f"Refusing replacement: s{rule['slice']} has APFS role 0x{role:x}.")
        old[kind] = volume

    system_rule, data_rule = expected["system"], expected["data"]
    if _read_system_build(rd, system_rule["slice"]) != system_rule["build"]:
        log.die("Refusing replacement: s4 is not the expected iOS 14.8 System volume.")
    if (apfs.enc_state(old["data"][2]) == "encrypted") != bool(data_rule.get("encrypted")):
        expected_state = "encrypted" if data_rule.get("encrypted") else "unencrypted"
        log.die(f"Refusing replacement: s{data_rule['slice']} Data14 is not the expected {expected_state} volume.")
    if old["system"][2][0xF0:0x100] == old["data"][2][0xF0:0x100]:
        log.die("Refusing replacement: the iOS 14 System/Data UUIDs unexpectedly match.")
    if any(_name(v[2]) in desired.values() for v in volumes):
        log.die("System15/Data15 names already exist outside the expected replacement slices.")

    data_state = "encrypted" if data_rule.get("encrypted") else "unencrypted"
    log.log(f"Verified: N61 SystemB s4 is iOS 14.8 and Data14 s6 is {data_state}.")
    log.log("The next step removes only those two volumes; SystemA/DataA and other slices stay untouched.")
    # Remove encrypted Data first only after every check above has passed.
    delete_slice(ctx, rd, data_rule["slice"])
    delete_slice(ctx, rd, system_rule["slice"])
