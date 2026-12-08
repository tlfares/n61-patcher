"""N61（iPhone 6）能装的系统：ios13 / ios14 / ios16。

状态（详见 docs/n61/README.md）：
- ios16：在真机上建出并启动（本分支主要工作），逐项状态见 docs/n61/16.md。
- ios13 / ios14：来自 fork 旧布局（n61-ios13、port/n61-ios14）的真机结果；搬到 refract 新布局后
  **尚未在新布局下重新构建或上机**，这里只是沿用 N56 同版本补丁组并套上 N61 的差异。
- ios15：只有 fork 的 port/n61-ios15 分支里的文字记录，没有稳定启动，未收进来。

N61 与 N56 同为 A8（T7000），区别：4.7" 2x 屏、Touch ID 排线、无 OIS、触摸 personality、
Chestnut 屏幕驱动沿用 8 Plus 的 Pinot、HSIC 基带固件按 n61ap 取。
"""
from copy import deepcopy

from ports.n56 import PORTS as N56

_N61_FEATURES_COMMON = ["core", "ans", "sep", "chestnut", "touch", "charging", "usb", "baseband", "wifi",
                        "audio", "vibration", "als", "motion", "gpu", "bluetooth"]


def _native_n61():
    return {"build": "16H88", "rootfs_entry": "038-87263-058.dmg",
            "ipsw": "iPhone_4.7_12.5.8_16H88_Restore.ipsw"}


# ── iOS 16 ──────────────────────────────────────────────────────────────────────────────────
_p16 = deepcopy(N56["ios16"])
_p16["source_profiles"] = {
    "n56": _native_n61(),
    "n66": {"build": "19H422", "rootfs_entry": "098-68805-067.dmg", "device_class": "n71ap",
            "ipsw": "iPhone_4.7_15.8.8_19H422_Restore.ipsw"},
    "j96": {"build": "19H422", "ipsw": "iPad_64bit_TouchID_15.8.8_19H422_Restore.ipsw"},
    "j42d": N56["ios16"]["source_profiles"]["j42d"],
    "d21": N56["ios16"]["source_profiles"]["d21"],  # TODO: D20（4.7"）
}
_p16["input_builder"] = "patches.n61.inputs"
_p16["derived"] = {**_p16["derived"], "j96_dt": "../ios15-19H422/j96/DeviceTree.jsonc"}
_p16["workdir"] = "build/n61-ios16-20H392/current"
_p16["derived_root"] = "ipsw/cache/derived/n61-ios16-20H392"
# touchid：只发布 sbio 端点，SEP 收发桥未移植（Touch ID 不可用，见 docs/n61/16.md）。
# camera / nfc：N56 的补丁尚未对 N61 验证，默认关闭。
_p16["features"] = _N61_FEATURES_COMMON + ["touchid", "palera1n", "rootless"]
# thermalmonitord 的 N56 温控模型（取自 N56 的 12.5.8 ThermalMonitor）不适用 N61。
_p16["exclude"] = ["rootfs.thermal"]
_p16["jailbreak_modes"] = ["rootless"]

# ── iOS 13 / 14（旧布局里真机验证过，新布局下未验证）──────────────────────────────────────────
_p13 = deepcopy(N56["ios13"])
_p13["source_profiles"] = {**_p13["source_profiles"], "n61": _native_n61(),
                           "n71": {"build": "17H35", "rootfs_entry": "038-69187-036.dmg",
                                   "ipsw": "iPhone_4.7_13.7_17H35_Restore.ipsw"}}
_p13["workdir"] = "build/n61-ios13-17H35/current"
_p13["derived_root"] = "ipsw/cache/derived/n61-ios13-17H35"
# 旧布局 n61-ios13 的默认功能；Touch ID 在旧布局里 SEP 传输报错，故不开。
_p13["features"] = ["pmu", "touch", "charging", "chestnut", "wifi", "vibration", "core", "ui",
                    "bluetooth", "baseband", "sep", "checkra1n"]
_p13["experimental"] = "N61 iOS 13：旧布局真机结果，新布局下未验证"

_p14 = deepcopy(N56["ios14"])
_p14["source_profiles"] = {**_p14["source_profiles"], "n61": _native_n61(),
                           "n71": {"build": "18H17", "device_class": "n71ap",
                                   "ipsw": "iPhone_4.7_14.8_18H17_Restore.ipsw"}}
_p14["workdir"] = "build/n61-ios14-18H17/current"
_p14["derived_root"] = "ipsw/cache/derived/n61-ios14-18H17"
# 旧布局还有 adaptive_wallpapers（把 N71 的 15 组自适应静态壁纸转成明暗 JPEG），refract 里没有这个 feature，未移植。
_p14["features"] = ["core", "charging", "chestnut", "touch", "wifi", "vibration", "pmu", "sep", "ans",
                    "checkra1n", "ui", "baseband"]
_p14["experimental"] = "N61 iOS 14.8：旧布局真机结果，新布局下未验证"

PORTS = {"ios13": _p13, "ios14": _p14, "ios16": _p16}
