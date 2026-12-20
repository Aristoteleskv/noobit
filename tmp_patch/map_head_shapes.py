#!/usr/bin/env python3
"""Mapeia symbols/shapes de olho e boca no head_new.swf original.

Inclui o nome do placement (c_ffffff/c_fafafa/c_000000) e a matriz
cumulativa desde o symbol raiz ate o shape final.
"""

from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from extract_modern_bitstrips import (  # noqa: E402
    extract_sprite_frame,
    mat_mul,
    read_swf_tags,
)

SWF = ROOT / "cassets.bitstrips.com/art/v1/head_new.swf.pre_remaster.bak"
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def load_tags(path: Path):
    raw = path.read_bytes()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    nbits = data[8] >> 3
    pos = 8 + (5 + 4 * nbits + 7) // 8 + 4
    return list(read_swf_tags(data[pos:]))


def main() -> None:
    tags = load_tags(SWF)
    symbols: dict[str, int] = {}
    sprites: dict[int, tuple[int, list]] = {}
    shapes: set[int] = set()
    for tag, td in tags:
        if tag == 76:  # SymbolClass
            n = struct.unpack_from("<H", td, 0)[0]
            off = 2
            for _ in range(n):
                cid = struct.unpack_from("<H", td, off)[0]
                off += 2
                end = td.index(0, off)
                name = td[off:end].decode("utf-8", "replace")
                off = end + 1
                symbols[name] = cid
        elif tag == 39:  # DefineSprite
            cid = struct.unpack_from("<H", td, 0)[0]
            frames = struct.unpack_from("<H", td, 2)[0]
            sprites[cid] = (frames, read_swf_tags(td[4:]))
        elif tag in (2, 22, 32, 83):
            shapes.add(struct.unpack_from("<H", td, 0)[0])

    def leaves(cid: int, frame: int, matrix, name: str, depth: int = 0):
        if cid in shapes:
            return [{"cid": cid, "name": name, "matrix": list(matrix)}]
        if cid not in sprites:
            return []
        _, inner = sprites[cid]
        wanted = frame if depth == 0 else 1
        out = []
        for place in extract_sprite_frame(inner, wanted):
            child = place.get("cid")
            if child is None:
                continue
            child_matrix = mat_mul(matrix, place.get("matrix", IDENTITY))
            child_name = place.get("name") or name
            out.extend(leaves(child, frame, child_matrix, child_name, depth + 1))
        return out

    result = {}
    for name, cid in sorted(symbols.items()):
        if not (name.startswith("eye_art") or name.startswith("mouth_art")):
            continue
        frames, _ = sprites[cid]
        result[name] = [
            leaves(cid, frame, IDENTITY, "")
            for frame in range(1, frames + 1)
        ]

    out = ROOT / "tmp_patch" / "head_shape_map.json"
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")

    for name, frames in result.items():
        flat = sorted({item["cid"] for frame in frames for item in frame})
        names = sorted({item["name"] for frame in frames for item in frame if item["name"]})
        print(name, "frames", len(frames), "shapes", len(flat), "names", names)

    # Conflitos: mesmo shape usado com matrizes diferentes.
    by_cid: dict[int, set[tuple[float, ...]]] = {}
    for frames in result.values():
        for frame in frames:
            for item in frame:
                by_cid.setdefault(item["cid"], set()).add(tuple(round(v, 3) for v in item["matrix"]))
    conflict = {cid: len(mats) for cid, mats in by_cid.items() if len(mats) > 1}
    print("shapes com matrizes conflitantes:", len(conflict))
    if conflict:
        print("exemplos:", list(conflict.items())[:12])


if __name__ == "__main__":
    main()
