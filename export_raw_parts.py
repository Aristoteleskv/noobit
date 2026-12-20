#!/usr/bin/env python3
"""Exporta as peças CRUAS do head_new.swf, sem modernização.

Diferenças em relação a extract_modern_bitstrips.py:
  - não chama classify_role (mantém a cor original do shape);
  - não chama modern_stroke_style (mantém espessura/cor de lines.dat);
  - não chama to_unified_head / fit_to_box (mantém a matrix original).

Saída: raw_parts/<categoria>.json = { art_id: { frames: ["<g>...", ...] } }
"""

from __future__ import annotations

import json
import struct
import zlib
from collections import defaultdict
from pathlib import Path

from extract_modern_bitstrips import (
    CASSETS_V1,
    ROOT,
    AMF3Reader,
    extract_sprite_frame,
    mat_mul,
    parse_shape,
    read_swf_tags,
)

OUT = ROOT / "raw_parts"
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def map_category(art_id: str) -> str | None:
    """Categorias cruas: inclui olhos/pupilas/pálpebras que o mapa moderno ignora."""
    low = art_id.lower()
    pairs = (
        ("jaw_", "jaw_raw"), ("cranium_", "cranium_raw"),
        ("hair_front_", "hair"), ("hair_back_", "hair_back"),
        ("nose_", "nose"), ("ear_", "ear"),
        ("pupil_", "pupil"), ("eye_", "eye"),
        ("eyelid_", "eyelid"), ("eyelash_", "eyelash"),
        ("glasses_", "glasses"), ("hat_", "hat"),
        ("beard_", "beard"), ("goatee_", "beard"),
        ("moustache_", "mustache"), ("brow_", "eyebrow"),
        ("mouth_", "mouth"),
        ("cheek_", "facedecoration"), ("detail_", "facedecoration"),
        ("forehead_", "facedecoration"),
    )
    for prefix, cat in pairs:
        if low.startswith(prefix):
            return cat
    return None


def role_for(art_id: str) -> str:
    low = art_id.lower()
    if low.startswith(("jaw_", "cranium_", "forehead_", "ear_", "nose_", "cheek_", "chin_")):
        return "skin"
    if low.startswith(("hair_front_", "hair_back_")):
        return "hair"
    if low.startswith(("beard_", "goatee_", "moustache_", "brow_")):
        return "hair"
    if low.startswith("mouth_"):
        return "mouth"
    if low.startswith("pupil_"):
        return "iris"
    if low.startswith("eye_"):
        return "eye"
    if low.startswith("glasses_"):
        return "glasses"
    return ""


def render(art_id: str, cid: int, frame: int, shapes: dict, sprites: dict, lines: dict) -> str:
    fills: list[str] = []
    strokes: list[str] = []

    def walk(cur_cid: int, cur_frame: int, mat, inst: str) -> None:
        if cur_cid in shapes:
            sh = shapes[cur_cid]
            m = ",".join(f"{v:.4f}" for v in mat)
            role = role_for(art_id)
            ra = f' data-role="{role}"' if role else ""
            for col, alpha, d in sh["fills"]:
                if not d:
                    continue
                op = f' fill-opacity="{alpha:.2f}"' if alpha < 0.99 else ""
                fills.append(
                    f'<g transform="matrix({m})"{ra}><path d="{d}" fill="{col}"{op} '
                    f'fill-rule="evenodd" stroke="none"/></g>'
                )
            for w, col, alpha, d in sh["lines"]:
                if not d or w <= 0:
                    continue
                op = f' stroke-opacity="{alpha:.2f}"' if alpha < 0.99 else ""
                strokes.append(
                    f'<g transform="matrix({m})"><path d="{d}" fill="none" stroke="{col}" '
                    f'stroke-width="{w:.2f}"{op} stroke-linecap="round" stroke-linejoin="round"/></g>'
                )
        elif cur_cid in sprites:
            _, stags = sprites[cur_cid]
            for po in extract_sprite_frame(stags, cur_frame):
                child = po.get("cid")
                if child is None or po.get("name", "").lower() in ("m_mask", "mask"):
                    continue
                child_mat = mat_mul(mat, po.get("matrix", IDENTITY))
                walk(child, 1, child_mat, po.get("name") or inst)

    walk(cid, frame, IDENTITY, "")

    entry = lines.get(art_id)
    if isinstance(entry, dict):
        for width_key, frames_map in entry.items():
            try:
                w = float(width_key)
            except ValueError:
                w = 1.5
            if isinstance(frames_map, dict):
                segs = frames_map.get(str(frame)) or frames_map.get(frame) or []
            elif isinstance(frames_map, list) and frame < len(frames_map):
                segs = frames_map[frame] or []
            else:
                segs = []
            d_parts = []
            for s in segs:
                if not isinstance(s, (list, tuple)) or len(s) < 6:
                    continue
                x0, y0, cx, cy, x1, y1 = [float(v) for v in s[:6]]
                d_parts.append(f"M{x0:.2f} {y0:.2f} Q{cx:.2f} {cy:.2f} {x1:.2f} {y1:.2f}")
            if d_parts:
                strokes.append(
                    f'<path d="{" ".join(d_parts)}" fill="none" stroke="#2c2019" '
                    f'stroke-width="{w:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
                )

    return "".join(fills + strokes)


def main() -> None:
    lines = AMF3Reader(zlib.decompress((CASSETS_V1 / "lines.dat").read_bytes())).read_value()
    raw = (CASSETS_V1 / "head_new.swf").read_bytes()
    data = raw[:8] + zlib.decompress(raw[8:]) if raw[:3] == b"CWS" else raw
    nbits = data[8] >> 3
    pos = 8 + (5 + 4 * nbits + 7) // 8 + 4

    shapes: dict[int, dict] = {}
    sprites: dict[int, tuple[int, list]] = {}
    syms: dict[str, int] = {}
    for tag, td in read_swf_tags(data[pos:]):
        if tag in (2, 22, 32, 83):
            sh = parse_shape(td, {2: 1, 22: 2, 32: 3, 83: 4}[tag])
            shapes[sh["cid"]] = sh
        elif tag == 39:
            cid = struct.unpack_from("<H", td, 0)[0]
            frames = struct.unpack_from("<H", td, 2)[0]
            sprites[cid] = (frames, read_swf_tags(td[4:]))
        elif tag == 76:
            n = struct.unpack_from("<H", td, 0)[0]
            off = 2
            for _ in range(n):
                cid = struct.unpack_from("<H", td, off)[0]
                off += 2
                end = td.index(0, off)
                name = td[off:end].decode("utf-8", "replace")
                off = end + 1
                syms[name] = cid

    buckets: dict[str, dict] = defaultdict(dict)
    for art_id, cid in sorted(syms.items()):
        cat = map_category(art_id)
        if not cat:
            continue
        total = sprites[cid][0] if cid in sprites else 1
        frames = []
        for frame in range(min(total, 12)):
            snippet = render(art_id, cid, frame, shapes, sprites, lines)
            if snippet:
                frames.append(snippet)
        if frames:
            buckets[cat][art_id] = {"frames": frames}

    OUT.mkdir(parents=True, exist_ok=True)
    for cat, items in sorted(buckets.items()):
        (OUT / f"{cat}.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
        print(cat, len(items))
    print("raw parts em", OUT)


if __name__ == "__main__":
    main()
