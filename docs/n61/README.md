# iPhone 6 (N61AP / iPhone7,2) — iOS 13.7, 14.8 and 16.7.16

Device `n61`, ported from the iPhone 6 Plus (`n56`) work of [CelestialSayuki/refract](https://github.com/CelestialSayuki/refract).
This is a personal, experimental port. **It is not a daily-driver system.** Everything here was tried on **one** iPhone 6;
"works" means "observed once on that phone", not "tested across devices or clean installs".

Native iOS 12.5.8 stays on `s1` and is never modified. New systems live on their own APFS volumes and boot **tethered**
(DFU + Mac every time, checkm8 via gaster).

## One branch, three systems

| System | Target in `ports/n61.py` | Where it was validated | Status in this layout |
| --- | --- | --- | --- |
| iOS 16.7.16 | `ios16` | Built and booted on the phone **in this layout** | See [16.md](16.md) |
| iOS 14.8 | `ios14` | Old `n56-patcher` layout (fork branch `port/n61-ios14`) | Declared, **not rebuilt or booted here** — see [13-14.md](13-14.md) |
| iOS 13.7 | `ios13` | Old `n56-patcher` layout (fork `master`) | Declared, **not rebuilt or booted here** — see [13-14.md](13-14.md) |
| iOS 15.8.8 | — | Old layout, fork branch `port/n61-ios15` | Never reached a stable boot. Only the written record exists; not carried over |

The old fork branches (`master`, `port/n61-ios14`, `port/n61-ios15`) are kept untouched as the source of the 13/14/15 results.

## Status matrix (one iPhone 6, tethered boot)

Legend: ✅ observed working · ⚠️ partly / with caveats · ❌ observed not working · ❔ not tested.
Columns 13/14 are results from the **old layout**; they are not re-verified after the migration.

| Feature | iOS 13.7 | iOS 14.8 | iOS 16.7.16 |
| --- | --- | --- | --- |
| Boot to SpringBoard / Home Screen | ✅ | ⚠️ reached once, later attempts returned to Recovery | ✅ |
| Display, touch | ✅ | ✅ | ✅ |
| GPU / Metal UI | ✅ | ✅ | ✅ (UI, blur, animations) |
| Wi-Fi | ✅ | ⚠️ works, slow password screen | ✅ |
| Activation / iCloud sign-in | ✅ | ✅ | ✅ (done with **no SIM** inserted) |
| App Store | ✅ | ❔ | ❔ |
| Bluetooth | ❔ | ❔ | ❔ (daemon logs "unknown platform") |
| Cellular: modem boots, IMEI readable | ❔ | ❔ | ✅ |
| Cellular: SIM, calls, data | ❔ | ❔ | ❌ (reset loop with a SIM, see 16.md) |
| Speaker audio | ✅ | ❔ | ❔ |
| Microphone / recording | ❌ | ❌ | ❔ |
| Vibration | ✅ | ✅ | ❔ |
| Touch ID | ❌ | ❔ | ❌ |
| Cameras / flash | ❔ | ❌ (black preview) | ❌ (feature not enabled) |
| Wallpapers | ⚠️ catalogue disabled (freeze); JPEG pairs generated | ✅ still adaptive pairs | ⚠️ static OK, depth-effect / default ones black |
| Sensors (accelerometer, ALS, proximity) | ❔ | ❔ | ❌/❔ (CoreMotion logs "no accelerometer") |
| Battery / charging | ❔ | ⚠️ readings reported OK after fixes | ❔ |
| Jailbreak userland / SSH | ✅ (checkra1n) | ✅ (checkra1n) | ✅ (palera1n rootless, `/var/jb`, SSH) |
| Heat / memory pressure | ❔ | ❔ | ❌ hot, 1 GB is tight, no thermal model |
| NFC, Apple Pay | ❔ | ❔ | ❔ (feature not enabled) |
| Health, Phone/Weather apps | ❔ / disabled | ❌ Phone and Weather did not open | ❔ |

## What differs from the iPhone 6 Plus (N56)

- 4.7" 2x screen: UI resources come from the iPhone 6s (N71, 4.7") instead of N66.
- Touch controller personality `multi-touch,n61`; panel/PMU (Chestnut/Pinot) transplanted from the iPhone 8 Plus on iOS 16.
- No OIS camera module; camera patches written for N56 are not validated on N61.
- HSIC modem firmware is taken from the phone's own iOS 12.5.8 (`n61ap`), not N56's.
- Wi-Fi uses the native `tempranillo` firmware (renamed to the `barbera` names the N56 patch expects).
- Thermal model (`rootfs.thermal`) is N56-specific and excluded on N61.

## Getting started (iOS 16, the part that works here)

Prerequisites: see the install guide in the [root README](../../README.md). macOS with Xcode, the IPSWs listed there, the iPhone 6 IPSW
`iPhone_4.7_12.5.8_16H88_Restore.ipsw`, and `iPhone_4.7_15.8.8_19H422_Restore.ipsw` (N71 UI resources). Put the phone in DFU.
These are the stages that were actually run, one by one, on slot `16-1` (volumes s4/s6).
**`all` was not run end to end for N61**, and the first-time slot creation (`--system new:16`) was done earlier in the project:
expect to adapt the commands.

```sh
.venv/bin/python refract.py --device n61 --system new:16 ramdisk
sudo .venv/bin/python refract.py --device n61 --system 16-1 patch-rootfs
.venv/bin/python refract.py --device n61 --system 16-1 build
.venv/bin/python refract.py --device n61 --system 16-1 boot      # DFU again for every boot
```

The installer writes APFS volumes. Back up first. Restoring from Finder/Configurator erases this installation. This project does not
bypass Activation Lock and ships no Apple firmware, tickets or account data; you supply your own.

## Credits and license

Architecture, drivers and the N56 port are by [CelestialSayuki](https://github.com/CelestialSayuki) and the upstream contributors.
The earlier N61 iOS 13/14/15 work lives in the `tlfares/n61-patcher` fork history. Code is GPL-3.0; Apple firmware is not covered.
