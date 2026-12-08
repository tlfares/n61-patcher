# n61-patcher — iOS 13, 14 and 16 on the iPhone 6

Run newer iOS on an **iPhone 6** (N61AP / iPhone7,2, Apple A8, 1 GB RAM) next to its native iOS 12.5.8.
The new system is installed on its own APFS volumes and booted **tethered**: DFU + a Mac every single boot.

> **Experimental, personal project. Not a daily-driver system.** Everything was observed on **one** iPhone 6.
> iOS 16.7.16 is the main target and the only one built and booted in this repository's layout.
> iOS 13 and 14 are declared but **untested here** (they worked in an older layout).

## What works (summary)

✅ works · ⚠️ partial · ❌ not working · ❔ not tested

| | iOS 13.7 | iOS 14.8 | iOS 16.7.16 |
| --- | --- | --- | --- |
| Boot to Home Screen | ✅ | ⚠️ once, later back to Recovery | ✅ |
| Display, touch, GPU UI | ✅ | ✅ | ✅ |
| Wi-Fi | ✅ | ⚠️ slow | ✅ |
| Activation / Apple ID | ✅ | ✅ | ✅ (with **no SIM** inserted) |
| Cellular (SIM, calls, data) | ❔ | ❔ | ❌ SIM causes a modem reset loop |
| Touch ID | ❌ | ❔ | ❌ |
| Cameras / flash | ❔ | ❌ | ❌ |
| Bluetooth, sensors, NFC | ❔ | ❔ | ❔ / ❌ |
| Wallpapers | ⚠️ | ✅ | ⚠️ still wallpapers only; depth-effect ones are black |
| Jailbreak + SSH | ✅ | ✅ | ✅ |
| Heat / memory | ❔ | ❔ | ❌ runs hot, 1 GB is tight |

Details and what was not tested: [docs/n61/README.md](docs/n61/README.md), [docs/n61/16.md](docs/n61/16.md), [docs/n61/13-14.md](docs/n61/13-14.md).

## Install

### What you need

- A Mac with **Xcode** (full install, for the iPhone SDK) and Python 3.10+. A USB cable; the iPhone 6 needs to enter **DFU** (checkm8).
- An iPhone 6 **currently on iOS 12.5.8 (16H88)**. Make sure it has plenty of free space and back it up first: the tool writes APFS volumes and a
  mistake can erase the device. Native iOS 12 on volume `s1` is never modified.
- The IPSWs below, downloaded from Apple (for example via [ipsw.me](https://ipsw.me)). Keep the file names and put them in `ipsw/`.
- Your own Apple ID for activation. Nothing here bypasses Activation Lock, and no Apple firmware is shipped.

### 1. Get the code and set up

```sh
git clone --recursive https://github.com/tlfares/n61-patcher.git
cd n61-patcher
tools/bootstrap.sh
source .venv/bin/activate
```

Use `.venv/bin/python` explicitly whenever you use `sudo`. Command output and the web UI log are partly in Chinese (inherited from upstream).

Build the SSH ramdisk once, with the phone in DFU and internet on:

```sh
cd tools/SSHRD_Script && ./sshrd.sh 12.5.8 && cd ../..
```

### 2. Put the IPSWs in `ipsw/`

Always required (the phone's own system):

```text
iPhone_4.7_12.5.8_16H88_Restore.ipsw
```

Then, for the system you want:

**iOS 16.7.16** (recommended, the one that was actually booted here)

```text
iPhone_4.7_15.8.8_19H422_Restore.ipsw          # iPhone 6s (N71) resources
iPad_64bit_TouchID_15.8.8_19H422_Restore.ipsw  # iPad mini 4 (J96) donor drivers
AppleTV5,3_16.6_20M73_Restore.ipsw             # Apple TV HD kernel (A8)
iPhone_5.5_P3_16.7.16_20H392_Restore.ipsw      # iPhone 8 Plus userland
```

**iOS 14.8** (untested in this layout)

```text
iPhone_4.7_14.8_18H17_Restore.ipsw
iPad_64bit_TouchID_14.8_18H17_Restore.ipsw
```

**iOS 13.7** (untested in this layout)

```text
iPhone_4.7_13.7_17H35_Restore.ipsw
iPad_64bit_TouchID_13.7_17H35_Restore.ipsw
```

### 3. iOS 16 only: fetch the jailbreak package once

```sh
.venv/bin/python -m patches.n56.ios15.impl.rootfs.rootless_bootstrap
```

### 4. Install

Put the phone in DFU, then run **one** of these (`--device n61` is needed because the repo has more than one device):

```sh
.venv/bin/python refract.py --device n61 slots identify          # check what is on the phone

sudo .venv/bin/python refract.py --device n61 all --system new:16   # iOS 16.7.16
sudo .venv/bin/python refract.py --device n61 all --system new:14   # iOS 14.8
sudo .venv/bin/python refract.py --device n61 all --system new:13   # iOS 13.7
```

This decrypts the boot loaders, enters the ramdisk, creates the volumes, writes and patches the system, builds the boot images and boots.
If a step fails, you can re-run stages one by one (this is the order that was actually used for iOS 16; `all` itself was never run
end to end on the iPhone 6, so expect to adapt):

```sh
.venv/bin/python refract.py --device n61 --system new:16 ramdisk
sudo .venv/bin/python refract.py --device n61 --system 16-1 patch-rootfs
.venv/bin/python refract.py --device n61 --system 16-1 build
.venv/bin/python refract.py --device n61 --system 16-1 boot
```

### 5. First boot and activation

- **Remove the SIM before the first boot.** With a SIM the modem restarts in a loop on iOS 16.
- Set up the phone, connect Wi-Fi and sign in with your Apple ID to activate. If activation fails, reboot once without the SIM.
- iOS 16: SSH over USB (user `root`, password `alpine`): `iproxy 2223 22`, then `ssh -p 2223 root@127.0.0.1`.
  iOS 13/14: `iproxy 2244 44`, then `ssh -p 2244 root@127.0.0.1`. Jailbreak: palera1n rootless on 16 (files under `/var/jb`),
  checkra1n on 13/14.

### Booting again later

Every boot needs DFU and the Mac. Put the phone in DFU, then:

```sh
.venv/bin/python refract.py --device n61 slots list                 # find your slot id (for example 16-1)
.venv/bin/python refract.py --device n61 boot --system 16-1
```

To get back to iOS 12.5.8, reboot normally (hold power). It was never touched.

### Troubleshooting

- **Stuck on the Apple logo / returns to Recovery:** boot again from DFU. If it repeats, rebuild with `build`.
- **After restoring the phone from Finder:** old state is invalid. Re-run `refract.py --device n61 extract-im4m`, then `build`.
- **`CERTIFICATE_VERIFY_FAILED` while downloading:** run `Install Certificates.command` from your Python folder.
- **`--dry-run`** prints the plan without touching the phone.
- **Volumes:** `s1` System (iOS 12), `s2` Data, `s3` Baseband-Data, then the new system's System/Data volumes (iOS 16: `s4`/`s6`, update volume `s7`).
  Do not delete or restore the first three.

## What is in this repository

This is a fork-style port of [refract](https://github.com/CelestialSayuki/refract). On top of it:
[`devices/n61.py`](devices/n61.py), [`ports/n61.py`](ports/n61.py) (the `ios13`/`ios14`/`ios16` targets), [`patches/n61/`](patches/n61)
(device-tree merge, input files), a few N61-specific patches under `patches/n56/` (touch personality, Wi-Fi/baseband firmware mapping,
`sbio_publish`, jetsam limits), and the notes in [`docs/n61/`](docs/n61).
The code and its comments are mostly inherited from upstream, some in Chinese.

## Credits

- **[CelestialSayuki](https://github.com/CelestialSayuki) and the contributors of [refract](https://github.com/CelestialSayuki/refract)**
  (formerly `n56-patcher`): the framework, build pipeline, kernel/driver/rootfs patches and the iPhone 6 Plus (N56) port this is derived from.
  If this saves you time, please support the original author through the upstream repository.
- axi0mX and contributors (**checkm8**), the **checkra1n** and **palera1n** teams, **gaster**, **SSHRD_Script**, **libimobiledevice**.

## Disclaimer and license

Provided as is, at your own risk; it can erase or brick the device. Not affiliated with Apple. GPL-3.0 ([LICENSE](LICENSE)),
same as upstream. Apple firmware and IPSWs are not included and not covered by the license.
