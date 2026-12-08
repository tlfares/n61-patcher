"""让 legacy_sep 的端点发布器多发布第 6 条记录 sbio（endpoint 8），AppleMesaSEPDriver 才有 provider。

legacy_sep 的服务表里已经带着保留的 sbio 描述符（sep_endpoint.S），只是计数 SERVICE_COUNT=5 不发布它。
照 15（ios15/impl/kc/sep_biometric.publish）只改一条指令：add x21, x20, #60 → #72。
本步骤在 legacy_sep 之后跑，按 "cmp w8,#0; csel x20,x20,x9,eq; add x21,x20,#60" 三连在整份内核里找唯一匹配。
"""
import hashlib
import json
import struct
from pathlib import Path

CMP, CSEL, ADD5, ADD6 = 0x7100011f, 0x9a890294, 0x9100f295, 0x91012295


def build(input_path, output_dir):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    data = bytearray(Path(input_path).read_bytes())
    needle = struct.pack("<III", CMP, CSEL, ADD5)
    hits, at = [], data.find(needle)
    while at >= 0:
        hits.append(at)
        at = data.find(needle, at + 4)
    if len(hits) != 1:
        raise ValueError(f"sbio_publish: 找到 {len(hits)} 处发布器计数指令（应为 1）")
    pos = hits[0] + 8
    struct.pack_into("<I", data, pos, ADD6)
    path = out / "kc.sbio.raw"
    path.write_bytes(data)
    report = dict(stage="sbio-publish", file_offset=hex(pos), before=hex(ADD5), after=hex(ADD6),
                  published_count=6, output_sha256=hashlib.sha256(data).hexdigest(),
                  output_kernel=str(path))
    (out / "sbio-publish.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
