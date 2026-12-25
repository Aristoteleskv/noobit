#!/usr/bin/env python3
"""Export native Bitstrips head sprites from cassets.bitstrips.com/art/v1/head_new.swf.

Produces:
  - raw_parts/head_native.json  (dict[art_id][frame_1based] = svg markup)

Preserves all original SWF shapes, fills, nested placement transforms, c_* zone tags,
and 2.00px (#2c2019) outlines.
"""
from __future__ import annotations

import json
from pathlib import Path

from export_body_wardrobe import load_swf_dict, render_sprite_frame

ROOT = Path(__file__).resolve().parent
OUT_HEAD = ROOT / "raw_parts" / "head_native.json"


def main() -> int:
    head_swf = ROOT / "cassets.bitstrips.com" / "art" / "v1" / "head_new.swf"
    if not head_swf.is_file():
        raise FileNotFoundError(head_swf)

    shapes, sprites, syms = load_swf_dict(head_swf)
    out: dict[str, dict[str, str]] = {}
    for sym_name, cid in sorted(syms.items()):
        if sym_name.startswith("__") or sym_name == "_blank" or cid not in sprites:
            continue
        total_fr = max(1, sprites[cid][0])
        fr_map: dict[str, str] = {}
        for f1 in range(1, total_fr + 1):
            svg = render_sprite_frame(cid, f1 - 1, shapes, sprites)
            if svg:
                fr_map[str(f1)] = svg
        if fr_map:
            out[sym_name] = fr_map

    OUT_HEAD.parent.mkdir(parents=True, exist_ok=True)
    OUT_HEAD.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] head_native.json: {len(out)} symbols ({OUT_HEAD.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
