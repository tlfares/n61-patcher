"""iPhone 6（N61AP, iPhone7,2）：与 N56 同为 A8/T7000，屏幕 4.7"、2x。

N61 版本由 fork 的 n61-ios13/14/15 档案整理而来；尚未在真机验证 16。
卷布局：s1 = System(12.5.8)，s2 = Data，s3 = Baseband；新系统用 s4 起（min_slice 3）。
"""
from copy import deepcopy

from devices.n56 import DEVICE as N56

DEVICE = deepcopy(N56)
DEVICE.update(
    id="n61",
    name="iPhone 6",
    model="n61ap",
    product="iPhone7,2",
    touch="multi-touch,n61",
)
DEVICE["native"] = {
    "version": "12",
    "profile": "n61",
    "build": "16H88",
    "ipsw": "iPhone_4.7_12.5.8_16H88_Restore.ipsw",
    "rootfs_entry": "038-87263-058.dmg",
    "ibss": "extracted/n61ap_ios12/iBSS.n61.patched",
    "ibec": "extracted/n61ap_ios12/iBEC.n61.dec",
}
DEVICE["ramdisk"] = {**N56["ramdisk"], "port": 2222}
