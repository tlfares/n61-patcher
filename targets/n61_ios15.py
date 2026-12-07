"""Local, blocked N61 iOS 15.8.8 replacement profile.

The iPhone 6 N61 profile uses the iOS 12 N61 hardware donor, the iPhone 6s
N71 phone-resource donor, and the J96 iOS 15 system donor. It is kept local
until the N61 kernel/rootfs adaptations and on-device boot are validated.
"""
from copy import deepcopy

from targets.n56_ios15 import TARGET as N56

TARGET = deepcopy(N56)
TARGET.update(
    name="n61-ios15",
    device_actions_blocked=(
        "experimental N61 iOS 15 port has not achieved a stable device boot; "
        "installation and tethered boot remain disabled"
    ),
    workdir="build/n61-ios15-19H422/current",
    derived_root="ipsw/cache/derived/n61-ios15-19H422",
    input_builder="patches.ios15.inputs_n61",
    iboot_profile="n61",
    device={**N56["device"], "model": "n61ap", "product": "iPhone7,2",
            "touch": "multi-touch,n61"},
    mounts={"system12": 1, "system_b": 4, "data_b": 6},
    volumes={
        "mode": "independent",
        "names": {"system": "System15", "data": "Data15"},
        "min_slice": 3,
        "allow_duplicate_roles": True,
    },
    source_profiles={
        "n56": {"build": "16H88", "rootfs_entry": "038-87263-058.dmg",
                "ipsw": "iPhone_4.7_12.5.8_16H88_Restore.ipsw"},
        "n66": {"build": "19H422", "rootfs_entry": "098-68805-067.dmg",
                "device_class": "n71ap",
                "ipsw": "iPhone_4.7_15.8.8_19H422_Restore.ipsw"},
        "j96": {"build": "19H422", "rootfs_entry": "098-68727-067.dmg",
                "ipsw": "iPad_64bit_TouchID_15.8.8_19H422_Restore.ipsw"},
    },
    derived={
        "ibss_src": "extracted/n61ap_ios12/iBSS.n61.patched",
        "ibec_dec": "extracted/n61ap_ios12/iBEC.n61.dec",
        "j96_kernel": "j96/KernelCache",
        "trustcache": "j96/StaticTrustCache",
    },
    bases={"dt": "dt.n61_base", "kc": "kc.j96_clean"},
    patches=["dt.n61_boot_volumes"],
    exclude=["dt.base", "dt.platform", "dt.boot_volumes", "dt.rootless_data",
             "dt.rootful_data", "rootfs.wallpaper", "rootfs.thermal_platform"],
    # Start with only the boot, display/touch, SEP and UI path. The iPhone 6
    # camera/audio/radio/PMU add-ons need separate N61 evidence before opt-in.
    features=["core", "chestnut", "touch", "pmu", "sep", "ans", "ui",
              "rootless", "palera1n", "ssv"],
    jailbreak_modes=["rootless"],
    implemented_jailbreak_modes=["rootless"],
    jailbreak_layout_features={"rootless": ["rootless"]},
    ui_resource_profile="n66",
    # N61 / iPhone 6 is a 4.7-inch 2x display; N56 Plus remains 3x.
    ui_resource_scale=2,
    native_profile="n56",
    data_protection="encrypted",
    dt_platform_patch="dt.n61_platform",
    dt_boot_volumes_patch="dt.n61_boot_volumes",
    dt_rootless_data_patch="dt.n61_rootless_data",
    # Existing iOS 14 volumes s4/s6 are intentionally the replacement pair.
    # First-test replacement target: an exact s4/s6 preflight and signed boot
    # package are required before either old iOS14 volume can be removed.
    replacement_pair={
        "system": {"slice": 4, "name": "SystemB", "build": "18H17", "role": 1},
        "data": {"slice": 6, "name": "Data14", "build": "18H17", "role": 64,
                 "encrypted": False},
    },
)

# Preserve the upstream livefs/rootless policy, but keep the phone's native
# SystemA on s1 as the SEP and factory-data donor. No Data14 contents are reused.
TARGET["root_part"] = 4
TARGET["bootargs"] = "rd=disk0s1s4 -v amfi_get_out_of_my_way=1 " \
                      "cs_enforcement_disable=1 wdt=-1 serial=3"
