#!/usr/bin/env python3
"""Export native Bitstrips body (v2/bare.swf) and wardrobe SWF sprites into JSON SVG packs.

Produces:
  - raw_parts/body_native.json
  - raw_parts/wardrobe/<item>.json

Preserves exact SWF coordinate system, placement transforms, c_* zone classes,
#ffffff recolorable fills, and 2px (#2c2019) outlines.
"""
from __future__ import annotations

import json
import struct
import zlib
from pathlib import Path

from extract_modern_bitstrips import (
    extract_sprite_frame,
    mat_mul,
    parse_shape,
    read_swf_tags,
)

ROOT = Path(__file__).resolve().parent
OUT_BODY = ROOT / "raw_parts" / "body_native.json"
OUT_WARD = ROOT / "raw_parts" / "wardrobe"
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)

WARDROBE_ITEMS = [
    ("shirt01", 2), ("shirt02", 2), ("shirt03", 2), ("shirt04", 2), ("shirt05", 2),
    ("shirt06", 2), ("shirt07", 2), ("shirt08", 2), ("shirt09", 2),
    ("pants01", 2), ("pants02", 2), ("pants03", 2), ("pants04", 2), ("pants05", 2), ("pants06", 2),
    ("shoe01", 2), ("shoe02", 2), ("shoe03", 2), ("shoe04", 2), ("shoe05", 2),
    ("skirt01", 2), ("skirt02", 3), ("skirt03", 2),
    ("sweater01", 4),
    ("jacket01", 2), ("jacket02", 4),
]


def load_swf_dict(swf_path: Path):
    raw_bytes = swf_path.read_bytes()
    swf_data = raw_bytes[:8] + zlib.decompress(raw_bytes[8:]) if raw_bytes[:3] == b"CWS" else raw_bytes
    nbits = swf_data[8] >> 3
    pos = 8 + (5 + 4 * nbits + 7) // 8 + 4

    shapes: dict[int, dict] = {}
    sprites: dict[int, tuple[int, list]] = {}
    syms: dict[str, int] = {}

    for t, td in read_swf_tags(swf_data[pos:]):
        if t in (2, 22, 32, 83):
            ver = {2: 1, 22: 2, 32: 3, 83: 4}[t]
            sh = parse_shape(td, ver)
            shapes[sh["cid"]] = sh
        elif t == 39:
            cid = struct.unpack_from("<H", td, 0)[0]
            frames = struct.unpack_from("<H", td, 2)[0]
            sprites[cid] = (frames, read_swf_tags(td[4:]))
        elif t == 76:
            n = struct.unpack_from("<H", td, 0)[0]
            off = 2
            for _ in range(n):
                cid = struct.unpack_from("<H", td, off)[0]
                off += 2
                end = td.index(0, off)
                name = td[off:end].decode("utf-8", errors="replace")
                off = end + 1
                syms[name] = cid
        elif t == 56:
            n = struct.unpack_from("<H", td, 0)[0]
            off = 2
            for _ in range(n):
                cid = struct.unpack_from("<H", td, off)[0]
                off += 2
                end = td.index(0, off)
                name = td[off:end].decode("utf-8", errors="replace")
                off = end + 1
                syms[name] = cid
    return shapes, sprites, syms


def render_sprite_frame(cid: int, frame_idx: int, shapes: dict, sprites: dict) -> str:
    fills: list[str] = []
    strokes: list[str] = []

    def walk(cur_cid: int, cur_frame: int, mat, inst: str) -> None:
        if cur_cid in shapes:
            sh = shapes[cur_cid]
            m = ",".join(f"{v:.4f}" for v in mat)
            zone_attr = f' data-zone="{inst}"' if inst.lower().startswith("c_") else ""
            for col, alpha, d in sh["fills"]:
                if not d:
                    continue
                op = f' fill-opacity="{alpha:.2f}"' if alpha < 0.99 else ""
                fills.append(
                    f'<g transform="matrix({m})"{zone_attr}><path d="{d}" fill="{col}"{op} '
                    f'fill-rule="evenodd" stroke="none"/></g>'
                )
            for w, col, alpha, d in sh["lines"]:
                if not d or w <= 0:
                    continue
                ink = "#2c2019" if col.lower() in ("#000000", "#111111", "#222222", "#333333") else col
                op = f' stroke-opacity="{alpha:.2f}"' if alpha < 0.99 else ""
                strokes.append(
                    f'<g transform="matrix({m})"><path d="{d}" fill="none" stroke="{ink}" '
                    f'stroke-width="2.00"{op} stroke-linecap="round" stroke-linejoin="round"/></g>'
                )
        elif cur_cid in sprites:
            _, stags = sprites[cur_cid]
            placements = extract_sprite_frame(stags, cur_frame)
            for po in placements:
                if po["cid"] is None:
                    continue
                if po["name"].lower() in ("m_mask", "mask", "m_mask2"):
                    continue
                walk(po["cid"], 0, mat_mul(mat, po["matrix"]), po["name"] or inst)

    walk(cid, frame_idx, IDENTITY, "")
    return "".join(fills + strokes)


def target_body_frames(sym_name: str, total_frames: int) -> list[int]:
    """Return 1-based frames for front view (rot=0) across body_types and heights."""
    low = sym_name.lower()
    if low.startswith("hand"):
        # Standard front hand pose frame 11 (1-based) plus alternates 1..15
        return [f for f in (1, 11, 15, 21, 31) if f <= total_frames] or [1]
    frames: set[int] = set()
    for bt in range(0, 11):
        for bh in range(0, 5):
            f = 1 + bt * 75 + bh * 15
            if f <= total_frames:
                frames.add(f)
            if low.startswith("breasts"):
                for brt in range(0, 4):
                    fb = f + brt
                    if fb <= total_frames:
                        frames.add(fb)
    if not frames:
        frames.add(1)
    return sorted(frames)


def export_swf_sprites(swf_path: Path) -> dict:
    shapes, sprites, syms = load_swf_dict(swf_path)
    out: dict[str, dict[str, str]] = {}
    for sym_name, cid in sorted(syms.items()):
        if sym_name.startswith("__") or cid not in sprites:
            continue
        total_fr = max(1, sprites[cid][0])
        fr_map: dict[str, str] = {}
        for f1 in target_body_frames(sym_name, total_fr):
            svg = render_sprite_frame(cid, f1 - 1, shapes, sprites)
            if svg:
                fr_map[str(f1)] = svg
        if fr_map:
            out[sym_name] = fr_map
    return out


def main() -> int:
    bare_swf = ROOT / "cassets.bitstrips.com" / "art" / "v2" / "bare.swf"
    if not bare_swf.is_file():
        raise FileNotFoundError(bare_swf)

    body_data = export_swf_sprites(bare_swf)
    OUT_BODY.parent.mkdir(parents=True, exist_ok=True)
    OUT_BODY.write_text(json.dumps(body_data, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] body_native.json: {len(body_data)} symbols ({OUT_BODY.stat().st_size // 1024} KB)")

    OUT_WARD.mkdir(parents=True, exist_ok=True)
    for item, ver in WARDROBE_ITEMS:
        swf = ROOT / "cassets.bitstrips.com" / "art" / f"v{ver}" / f"{item}.swf"
        if not swf.is_file():
            continue
        wdata = export_swf_sprites(swf)
        dst = OUT_WARD / f"{item}.json"
        dst.write_text(json.dumps(wdata, separators=(",", ":")), encoding="utf-8")
        print(f"[ok] wardrobe/{item}.json: {len(wdata)} symbols ({dst.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
