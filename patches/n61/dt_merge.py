"""Provisional N61 hardware tree with J96 iOS 15 filesystem metadata."""
import copy
import json
import re
from pathlib import Path


def _load(path):
    text = Path(path).read_text(encoding="utf-8")
    return json.loads(re.sub(r",(?=\s*[}\]])", "", text))


def _name(node):
    return next((p.get("value") for p in node
                 if isinstance(p, dict) and p.get("name") == "name"), None)


def _top(tree, name):
    return next(n for n in tree["device-tree"]
                if isinstance(n, list) and _name(n) == name)


def _walk(node):
    yield node
    for child in node:
        if isinstance(child, list):
            yield from _walk(child)


def _phandles(tree):
    values = []
    for item in tree["device-tree"]:
        if isinstance(item, list):
            for node in _walk(item):
                values.extend(p["value"] for p in node if isinstance(p, dict)
                              and p.get("name") == "AAPL,phandle")
    return values


def _prune_fstab(tree):
    """N56 同款：容器只有 System/Data(/Baseband-Data)，去掉 Preboot/Update/Hardware 条目，否则 mount -P 2 失败。"""
    fs = _top(tree, "filesystems")
    fstab = next(i for i in fs if isinstance(i, list) and _name(i) == "fstab")
    for entry in [e for e in fstab if isinstance(e, list)]:
        props = {p["name"]: p.get("value") for p in entry if isinstance(p, dict)}
        if props.get("vol.fs_name") not in {"System", "Data", "Baseband-Data"}:
            fstab.remove(entry)


def _drop_touch_power_ana(tree):
    """tvOS 内核没有 AppleChestnutDisplayPMU，function-power_ana 永远没有 provider，触摸 start 会阻塞；iBoot 已上电，删掉。"""
    for node in _walk(tree["device-tree"]):
        if _name(node) == "multi-touch":
            for item in list(node):
                if isinstance(item, dict) and item.get("name") == "function-power_ana":
                    node.remove(item)


def _wifi_module_alias(tree):
    """16 内核哈希表/驱动只认 barbera 模块名；N61 原生是 tempranillo，固件以 barbera 名落盘。"""
    for node in _walk(tree["device-tree"]):
        if _name(node) == "wlan":
            for item in node:
                if isinstance(item, dict) and item.get("name") == "module-instance" and item.get("value") == "tempranillo":
                    item["value"] = "barbera"
                    item["length"] = len("barbera") + 1


def _add_baseband_vol(tree, donor):
    """iPhone 需要 Baseband-Data(role 0x80) 挂到 /private/var/wireless/baseband_data（modem NV，IMEI 从这里来）；J96(iPad) 的 fstab 没有这一项，取 N71 的。"""
    fs = _top(tree, "filesystems")
    fstab = next(i for i in fs if isinstance(i, list) and _name(i) == "fstab")
    if any(isinstance(e, list) and _name(e) == "baseband-vol" for e in fstab):
        return
    dfs = _top(donor, "filesystems")
    dfstab = next(i for i in dfs if isinstance(i, list) and _name(i) == "fstab")
    entry = copy.deepcopy(next(e for e in dfstab if isinstance(e, list) and _name(e) == "baseband-vol"))
    used = _phandles(tree)
    for prop in entry:
        if isinstance(prop, dict) and prop.get("name") == "AAPL,phandle":
            prop["value"] = max(used, default=0) + 1
    fstab.append(entry)


def build(n61_json, j96_json, out_json, n66_json=None):
    native = _load(n61_json)
    donor = _load(j96_json)
    native_chosen, donor_chosen = _top(native, "chosen"), _top(donor, "chosen")
    keys = {p.get("name") for p in native_chosen if isinstance(p, dict)}
    for prop in donor_chosen:
        if isinstance(prop, dict) and prop.get("name") not in keys:
            native_chosen.insert(0, copy.deepcopy(prop))

    imported = [copy.deepcopy(_top(donor, key))
                for key in ("filesystems", "osenvironments")]
    old = sorted({p["value"] for node in imported for item in _walk(node)
                  for p in item if isinstance(p, dict)
                  and p.get("name") == "AAPL,phandle"})
    current = _phandles(native)
    start = max(current, default=0)
    remap = {value: start + index + 1 for index, value in enumerate(old)}
    for node in imported:
        for item in _walk(node):
            for prop in item:
                if isinstance(prop, dict) and prop.get("name") == "AAPL,phandle":
                    prop["value"] = remap[prop["value"]]
    native["device-tree"].extend(imported)
    _prune_fstab(native)
    if n66_json:
        _add_baseband_vol(native, _load(n66_json))
    _wifi_module_alias(native)
    # power_ana 保留：Chestnut kext 已移植，提供模拟供电
    values = _phandles(native)
    if len(values) != len(set(values)):
        raise ValueError("N61/J96 merged DeviceTree has duplicate phandles")
    Path(out_json).write_text(json.dumps(native, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
    return native
