# N61 iOS 15.8.8 experimental port

This document records the unfinished iPhone 6 (N61 / iPhone7,2) adaptation
for iOS 15.8.8 (19H422). It is not an installation guide. No successful,
stable iOS 15 boot has been confirmed on N61. The target is blocked from
device installation and boot until the port is reviewed and validated.

## Observed status

- An installation and multiple tethered boot attempts were made on the N61.
- The phone did not reach a stable usable system. Attempts showed a black
  backlight, verbose boot output, or recovery mode. Some logs showed launchd
  starting graphical services, but that did not produce a working display.
- A rapid `tccd` launch/crash loop was captured once. Disabling `locationd`
  did not fix the boot. SEP/keybag behavior and the N61 display path remain
  possible investigation areas, not confirmed root causes.
- Activation, camera, microphone, radio, battery reporting, and other hardware
  behavior have not been validated for this iOS 15 N61 port.
- The last known phone state in this work session was an SSH ramdisk. There is
  no verified current APFS inventory in this repository snapshot.
- Because the phone has since attempted iOS 15 boots and volume replacement,
  the old iOS 14 slice map below is historical only. Do not infer the current
  contents of s4 or s6 from it.

Treat every N61 patch here as experimental. The successful iOS 15 results in
[`conclusions/15.md`](conclusions/15.md) describe the N56 / iPhone 6 Plus port;
they do not establish that this N61 adaptation works.

## Earlier N61 experiments and reference symptoms

An earlier prototype predating this branch built boot artifacts and reached
verbose boot/panic output, but never produced a stable system. Its partition
map treated s6 as Preboot15 and assumed the older iOS 13 pair remained in place.
That map is stale and the prototype is intentionally omitted from this branch;
its generated artifacts were not installable evidence.

Before the iOS 15 attempt, the N61 iOS 14 installation reached SpringBoard and
activation, and vibration and the corrected icons/wallpapers worked. The user
reported that both cameras stayed black, Slow Motion crashed Camera, Dictaphone
did not start a recording, Touch ID setup failed, and battery/brightness and
shutdown behavior were temporarily unreliable. These are iOS 14 reference
symptoms, not results from this iOS 15 port.

## Historical pre-replacement volume map

The saved iOS 14 layout before iOS 15 work was:

| Slice | Historical contents |
| --- | --- |
| s1/s2 | Native iOS 12 System/Data |
| s3 | Baseband Data |
| s4 | System14 / SystemB |
| s5 | Old iOS 13 Data |
| s6 | Data14 |
| s7 | Update |

This is not a current inventory. The user later attempted to replace the iOS 14
system/data pair and then ran iOS 15 boots. A fresh ramdisk inventory is needed
before drawing any conclusion about what remains on the phone.

## Intended volume plan

The original plan was to replace the iOS 14 System/Data pair:

| Slice | Current use | Planned action |
| --- | --- | --- |
| s1/s2 | Native iOS 12 System/Data | Keep as SEP/hardware donor and fallback |
| s3 | Baseband data | Keep |
| s4 | SystemB, iOS 14.8 (18H17) | Replace with fresh System15 |
| s5 | Old iOS 13 Data | Leave untouched |
| s6 | Data14 (profile expected unencrypted; device state unverified) | Replace with fresh encrypted Data15 |
| s7 | MobileSoftwareUpdate | Leave untouched |

The iOS 14 Data volume is not copied into Data15. The replacement routine was
written to check the N61 ramdisk, exact slice names/roles/build, Data
encryption state, and boot package before touching s4 or s6. A prior attempt
was refused by the encryption-state preflight. The profile's expected state
and the phone's state were not reconciled. Do not assume the documented volume
layout or encryption state matches the phone now; a fresh inventory is required
before any future device work.

`n56patcher.py all --target n61-ios15` builds the tethered boot package before
the replacement stage. The System root comes from the J96 iOS 15 rootfs;
Data15 is freshly initialized, encrypted, and seeded from that new System's
`/private/var`. The old Data14 contents are not migrated.

## Inputs staged locally

- N61 iOS 12.5.8 native IPSW, build 16H88.
- N71 iPhone 6s 4.7-inch iOS 15.8.8 IPSW, build 19H422, for phone-specific
  resources and display drivers.
- J96 iPad mini 4 iOS 15.8.8 IPSW, build 19H422, for the A8 system base.
- Derived input builder maps those board identities into the upstream iOS 15
  patch interfaces; the N61 profile keeps a separate derived cache.

## Offline preparation status

The local `init` and `build` stages are currently constrained to offline work.
They resolve the N61 patch selection, stage the native N61 iBoot inputs without
decrypting them, and build unsigned DeviceTree and KernelCache artifacts plus
the combined iOS 15 TrustCache. The local receipt is
`build/n61-ios15-19H422/current/offline-build.json`. It records these artifacts
as unsigned and unverified; it is not an installable boot package.

The encrypted-Data helper and preserved-BAG1 MobileKeyBag framework are also
built and statically validated locally. A source preflight now runs against
every selected rootfs overlay before the replacement code deletes either old
volume. N61 model assets use N61 filenames; the N56-only thermal daemon patch is
excluded from this first N61 profile.

The remaining boot preparation needs the phone in DFU to decrypt N61 iBSS/iBEC,
then the live device's IM4M from its iOS 12 ramdisk to personalize all five boot
components. Only after validating those signatures and reviewing a fresh APFS
inventory can the replacement stage be enabled for the first installation.

## N61 port candidate

The local profile now selects the N61 DeviceTree base/platform/volume chain and
the rootless Data15 mount policy, instead of the N56 base chain. Its initial
feature selection is deliberately limited to core boot, display/touch, SEP/ANS,
rootless livefs and phone UI resources. Camera, microphone/audio, radio, battery
and other peripheral adaptations remain out of this first test profile because
their N61 behavior is not established on iOS 15. This is a candidate profile,
not a claim that those selected patches already boot on N61.

The first-test device path was exercised, but did not yield a successful boot.
The repository now blocks device installation and boot for this target. The
replacement implementation remains as research code so its checks and design
can be reviewed; it must not be used as an installation recipe.

## Still blocks an installation

- The N61 kernel, DeviceTree, camera/audio, baseband, activation and UI patch
  selections have not been validated against upstream's iOS 15 implementation.
- The native N61 DeviceTree merge and rootless fstab policy are newly adapted
  and have not yet been checked against extracted N61/J96/N71 trees or a device.
- The previous N61 iOS 15 prototype's volume map is stale and must not be run.
- The boot package and adaptation have not produced a stable N61 iOS 15 boot.
- Device installation and boot are disabled in `targets/n61_ios15.py` until a
  future maintainer reviews the current partition state and the unresolved
  kernel, SEP/keybag, launchd, and display failures.
