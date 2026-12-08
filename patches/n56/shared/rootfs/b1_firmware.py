import os

from core.overlay import SourceItem, SourceOverlay

B1_FILES = (
    "barbera.trx",
    "barbera.clmb",
    "barbera.txcb",
    "P-barbera_M-CORO_V-m__m-3.7.txt",
    "P-barbera_M-CORO_V-m__m-5.1.txt",
    "P-barbera_M-CORO_V-t__m-3.7.txt",
    "P-barbera_M-CORO_V-u__m-3.7.txt",
)


N61_TEMPRANILLO = (
    "tempranillo.trx", "tempranillo.clmb", "tempranillo.txcb",
    "P-tempranillo_M-CORO_V-m__m-3.10.txt", "P-tempranillo_M-CORO_V-m__m-3.11.txt",
    "P-tempranillo_M-CORO_V-m__m-3.7.txt", "P-tempranillo_M-CORO_V-m__m-3.8.txt",
    "P-tempranillo_M-CORO_V-m__m-3.9.txt", "P-tempranillo_M-CORO_V-m__m-4.0.txt",
    "P-tempranillo_M-CORO_V-m__m-4.1.txt", "P-tempranillo_M-CORO_V-m__m-5.0.txt",
    "P-tempranillo_M-CORO_V-m__m-5.1.txt", "P-tempranillo_M-CORO_V-t__m-3.7.txt",
    "P-tempranillo_M-CORO_V-u__m-3.7.txt",
)


def _is_n61():
    from core import target
    return str(target.current()).lower().startswith("n61")


def _n61_items():
    # N61 原生固件模块名是 tempranillo；16 内核的哈希表和驱动只认 barbera，设备树 module-instance 也改成 barbera，
    # 所以原生 tempranillo 文件以 barbera 名字落盘（内核里换成对应摘要，见 wlan_4345）。
    base = "usr/share/firmware/wifi/C-4345__s-B1/"
    return tuple(SourceItem(source="device_s1:" + base + n, dest=base + n.replace("tempranillo", "barbera"),
                            op="copy", depends_on_signing=True) for n in N61_TEMPRANILLO)


class B1Firmware(SourceOverlay):
    id = "rootfs.b1_firmware"
    feature = "wifi"
    scope = "device"
    note = "从本机 SystemA 复制完整 B1 Wi-Fi/蓝牙固件目录"
    items = (
        SourceItem(
            source="device_s1:usr/share/firmware/wifi/C-4345__s-B1",
            dest="usr/share/firmware/wifi/C-4345__s-B1",
            op="copy",
            depends_on_signing=True,
        ),
    )
    if _is_n61():
        items = _n61_items()

    def apply(self, ctx, art=None):
        ctx.verify_device_system(ctx.ssh)
        if ctx.donor_dir:
            # 快照模式：B1 固件从本地快照复制，这里只检查快照中的文件非空。
            base = os.path.join(ctx.donor_dir, "usr/share/firmware/wifi/C-4345__s-B1")
            for name in (N61_TEMPRANILLO[:3] if _is_n61() else B1_FILES):
                if not os.path.getsize(os.path.join(base, name)) > 0:
                    raise SystemExit(f"donor 快照中的 B1 固件为空: {name}")
        else:
            base = "/mnt1/usr/share/firmware/wifi/C-4345__s-B1"
            names = N61_TEMPRANILLO[:3] if _is_n61() else B1_FILES
            ctx.ssh.sh(" && ".join(f'test -s "{base}/{name}"' for name in names))
        super().apply(ctx, art)
