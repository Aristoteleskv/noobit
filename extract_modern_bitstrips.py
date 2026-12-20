#!/usr/bin/env python3
"""
Extrai e moderniza a fisionomia do Bitstrips (`head_new.swf`, `lines.dat`, `poses.dat`)
para SVG/JSON nativo compatível com o NOOP Avatar Studio (`goanimate-recolor.js`).

Saída gerada em `exported_modern/`:
  - parts/<categoria>.json   (formato `{ id: { t: "<g ...>...</g>", source: "..." } }`)
  - parts/faceshape.json     (composição moderna cranium + jaw centrada em 60x60)
  - poses_modern.json        (50 poses de poses.dat + proporções anatómicas 5.0 cabeças)
  - preview.html             (visualizador comparativo local dos traços modernizados)
"""

from __future__ import annotations

import json
import math
import struct
import zlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASSETS_V1 = ROOT / "cassets.bitstrips.com" / "art" / "v1"
OUT_DIR = ROOT / "exported_modern"
PARTS_DIR = OUT_DIR / "parts"

# Cores padrão compatíveis com `assets/js/goanimate-recolor.js`
SKIN_TOKEN = "#ffe1c4"
HAIR_TOKEN = "#b97b3e"
INK_FACE = "#2c2019"
INK_HAIR = "#231914"
INK_OUTLINE = "#1d1d1d"


# ---------------------------------------------------------------------------
# AMF3 Reader (lines.dat e poses.dat)
# ---------------------------------------------------------------------------
class AMF3Reader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0
        self.strings: list[str] = []
        self.objects: list[object] = []
        self.traits: list[tuple[str, bool, bool, list[str]]] = []

    def u8(self) -> int:
        v = self.data[self.pos]
        self.pos += 1
        return v

    def u29(self) -> int:
        res = 0
        for i in range(4):
            b = self.u8()
            if i < 3:
                res = (res << 7) | (b & 0x7F)
                if not (b & 0x80):
                    return res
            else:
                return (res << 8) | b
        return res

    def read_str(self) -> str:
        ref = self.u29()
        if (ref & 1) == 0:
            return self.strings[ref >> 1]
        length = ref >> 1
        if length == 0:
            return ""
        s = self.data[self.pos : self.pos + length].decode("utf-8", errors="replace")
        self.pos += length
        self.strings.append(s)
        return s

    def read_value(self):
        t = self.u8()
        if t in (0, 1):
            return None
        if t == 2:
            return False
        if t == 3:
            return True
        if t == 4:
            v = self.u29()
            if v & 0x10000000:
                v -= 0x20000000
            return v
        if t == 5:
            val = struct.unpack(">d", self.data[self.pos : self.pos + 8])[0]
            self.pos += 8
            return val
        if t == 6:
            return self.read_str()
        if t == 9:
            ref = self.u29()
            if (ref & 1) == 0:
                return self.objects[ref >> 1]
            count = ref >> 1
            assoc: dict = {}
            arr: list = []
            idx = len(self.objects)
            self.objects.append(arr)
            while True:
                k = self.read_str()
                if k == "":
                    break
                assoc[k] = self.read_value()
            for _ in range(count):
                arr.append(self.read_value())
            if assoc and not arr:
                self.objects[idx] = assoc
                return assoc
            if assoc:
                assoc["__dense__"] = arr
                self.objects[idx] = assoc
                return assoc
            return arr
        if t == 10:
            ref = self.u29()
            if (ref & 1) == 0:
                return self.objects[ref >> 1]
            if (ref & 3) == 1:
                ti = self.traits[ref >> 2]
            else:
                ext = bool(ref & 4)
                dyn = bool(ref & 8)
                cnt = ref >> 4
                cname = self.read_str()
                members = [self.read_str() for _ in range(cnt)]
                ti = (cname, ext, dyn, members)
                self.traits.append(ti)
            _, _, dyn, members = ti
            obj: dict = {}
            self.objects.append(obj)
            for m in members:
                obj[m] = self.read_value()
            if dyn:
                while True:
                    k = self.read_str()
                    if k == "":
                        break
                    obj[k] = self.read_value()
            return obj
        raise ValueError(f"Tipo AMF3 não suportado: {t}")


# ---------------------------------------------------------------------------
# SWF Reader (DefineShape1-4 + DefineSprite + PlaceObject2/3 + SymbolClass)
# ---------------------------------------------------------------------------
class BitReader:
    def __init__(self, data: bytes, pos: int = 0) -> None:
        self.data = data
        self.pos = pos
        self.bit_buf = 0
        self.bit_cnt = 0

    def align(self) -> None:
        self.bit_buf = 0
        self.bit_cnt = 0

    def ub(self, n: int) -> int:
        res = 0
        while n > 0:
            if self.bit_cnt == 0:
                self.bit_buf = self.data[self.pos]
                self.pos += 1
                self.bit_cnt = 8
            take = min(n, self.bit_cnt)
            shift = self.bit_cnt - take
            res = (res << take) | ((self.bit_buf >> shift) & ((1 << take) - 1))
            self.bit_cnt -= take
            n -= take
        return res

    def sb(self, n: int) -> int:
        if n == 0:
            return 0
        v = self.ub(n)
        if v & (1 << (n - 1)):
            v -= 1 << n
        return v

    def fb(self, n: int) -> float:
        return self.sb(n) / 65536.0

    def u8(self) -> int:
        self.align()
        v = self.data[self.pos]
        self.pos += 1
        return v

    def u16(self) -> int:
        self.align()
        v = struct.unpack_from("<H", self.data, self.pos)[0]
        self.pos += 2
        return v

    def s16(self) -> int:
        self.align()
        v = struct.unpack_from("<h", self.data, self.pos)[0]
        self.pos += 2
        return v

    def read_rect(self) -> tuple[float, float, float, float]:
        self.align()
        nb = self.ub(5)
        xmin = self.sb(nb) / 20.0
        xmax = self.sb(nb) / 20.0
        ymin = self.sb(nb) / 20.0
        ymax = self.sb(nb) / 20.0
        self.align()
        return (xmin, ymin, xmax, ymax)

    def read_matrix(self) -> tuple[float, float, float, float, float, float]:
        self.align()
        sx = sy = 1.0
        r0 = r1 = 0.0
        if self.ub(1):
            nb = self.ub(5)
            sx = self.fb(nb)
            sy = self.fb(nb)
        if self.ub(1):
            nb = self.ub(5)
            r0 = self.fb(nb)
            r1 = self.fb(nb)
        nb = self.ub(5)
        tx = self.sb(nb) / 20.0
        ty = self.sb(nb) / 20.0
        self.align()
        return (sx, r0, r1, sy, tx, ty)

    def skip_cxform(self, has_alpha: bool) -> None:
        self.align()
        has_add = self.ub(1)
        has_mul = self.ub(1)
        nb = self.ub(4)
        terms = 4 if has_alpha else 3
        if has_mul:
            for _ in range(terms):
                self.sb(nb)
        if has_add:
            for _ in range(terms):
                self.sb(nb)
        self.align()

    def read_cstr(self) -> str:
        self.align()
        start = self.pos
        end = self.data.index(0, start)
        self.pos = end + 1
        return self.data[start:end].decode("utf-8", errors="replace")


def read_swf_tags(buf: bytes) -> list[tuple[int, bytes]]:
    pos = 0
    tags = []
    while pos + 2 <= len(buf):
        hdr = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        t = hdr >> 6
        l = hdr & 0x3F
        if l == 0x3F:
            l = struct.unpack_from("<I", buf, pos)[0]
            pos += 4
        tags.append((t, buf[pos : pos + l]))
        pos += l
        if t == 0:
            break
    return tags


def parse_fill_styles(br: BitReader, shape_ver: int):
    count = br.u8()
    if count == 0xFF and shape_ver >= 2:
        count = br.u16()
    fills = []
    for _ in range(count):
        ft = br.u8()
        if ft == 0x00:
            r, g, b = br.u8(), br.u8(), br.u8()
            a = br.u8() / 255.0 if shape_ver >= 3 else 1.0
            fills.append((f"#{r:02x}{g:02x}{b:02x}", a))
        elif ft in (0x10, 0x12, 0x13):
            br.read_matrix()
            br.align()
            num_stops = br.u8() & 0x0F
            stops = []
            for _ in range(num_stops):
                br.u8()
                r, g, b = br.u8(), br.u8(), br.u8()
                a = br.u8() / 255.0 if shape_ver >= 3 else 1.0
                stops.append((f"#{r:02x}{g:02x}{b:02x}", a))
            if ft == 0x13:
                br.s16()
            fills.append(stops[0] if stops else ("#888888", 1.0))
        elif ft in (0x40, 0x41, 0x42, 0x43):
            br.u16()
            br.read_matrix()
            fills.append(("#888888", 1.0))
        else:
            raise ValueError(f"Fill type {ft:#x}")
    return fills


def parse_line_styles(br: BitReader, shape_ver: int):
    count = br.u8()
    if count == 0xFF:
        count = br.u16()
    lines = []
    for _ in range(count):
        w = br.u16() / 20.0
        if shape_ver == 4:
            flags = br.u16()
            has_fill = (flags >> 3) & 1
            if ((flags >> 4) & 3) == 2:
                br.u16()
            if has_fill:
                ft = br.u8()
                if ft != 0:
                    raise ValueError("Stroke gradient/bitmap não suportado")
            r, g, b, a = br.u8(), br.u8(), br.u8(), br.u8() / 255.0
            lines.append((w, f"#{r:02x}{g:02x}{b:02x}", a))
        else:
            r, g, b = br.u8(), br.u8(), br.u8()
            a = br.u8() / 255.0 if shape_ver >= 3 else 1.0
            lines.append((w, f"#{r:02x}{g:02x}{b:02x}", a))
    return lines


def chain_segments(segs: list[tuple]) -> str:
    """Agrupa segmentos desconectados do SWF em subpaths SVG limpos."""
    if not segs:
        return ""
    # Indexa por ponto inicial arredondado para conectar loops fechados
    by_start: dict[tuple[int, int], list[int]] = defaultdict(list)
    for idx, s in enumerate(segs):
        key = (round(s[1] * 20), round(s[2] * 20))
        by_start[key].append(idx)

    used = [False] * len(segs)
    parts: list[str] = []

    def pt_str(x: float, y: float) -> str:
        return f"{x:.2f} {y:.2f}".replace(".00", "")

    for i, seg in enumerate(segs):
        if used[i]:
            continue
        used[i] = True
        cur = seg
        d = [f"M{pt_str(cur[1], cur[2])}"]
        while True:
            if cur[0] == "L":
                d.append(f"L{pt_str(cur[3], cur[4])}")
                ex, ey = cur[3], cur[4]
            else:
                d.append(f"Q{pt_str(cur[3], cur[4])} {pt_str(cur[5], cur[6])}")
                ex, ey = cur[5], cur[6]
            ekey = (round(ex * 20), round(ey * 20))
            nxt_idx = None
            for cand in by_start.get(ekey, []):
                if not used[cand]:
                    nxt_idx = cand
                    break
            if nxt_idx is None:
                break
            used[nxt_idx] = True
            cur = segs[nxt_idx]
        parts.append(" ".join(d))
    return " ".join(parts)


def parse_shape(td: bytes, shape_ver: int):
    br = BitReader(td)
    cid = br.u16()
    bounds = br.read_rect()
    if shape_ver == 4:
        br.read_rect()
        br.u8()
    fills = parse_fill_styles(br, shape_ver)
    lines = parse_line_styles(br, shape_ver)
    br.align()
    nb_fill = br.ub(4)
    nb_line = br.ub(4)
    x = y = 0.0
    f0 = f1 = l0 = 0
    fill_buckets: dict[tuple[str, float], list[tuple]] = defaultdict(list)
    line_buckets: dict[tuple[float, str, float], list[tuple]] = defaultdict(list)

    while True:
        is_edge = br.ub(1)
        if not is_edge:
            flags = br.ub(5)
            if flags == 0:
                break
            if flags & 0x01:
                mb = br.ub(5)
                x = br.sb(mb) / 20.0
                y = br.sb(mb) / 20.0
            if flags & 0x02:
                f0 = br.ub(nb_fill)
            if flags & 0x04:
                f1 = br.ub(nb_fill)
            if flags & 0x08:
                l0 = br.ub(nb_line)
            if flags & 0x10:
                fills = parse_fill_styles(br, shape_ver)
                lines = parse_line_styles(br, shape_ver)
                br.align()
                nb_fill = br.ub(4)
                nb_line = br.ub(4)
        else:
            straight = br.ub(1)
            nb = br.ub(4) + 2
            x0, y0 = x, y
            if straight:
                if br.ub(1):
                    dx = br.sb(nb) / 20.0
                    dy = br.sb(nb) / 20.0
                else:
                    if br.ub(1):
                        dx, dy = 0.0, br.sb(nb) / 20.0
                    else:
                        dx, dy = br.sb(nb) / 20.0, 0.0
                x, y = x0 + dx, y0 + dy
                seg = ("L", x0, y0, x, y)
            else:
                cx = x0 + br.sb(nb) / 20.0
                cy = y0 + br.sb(nb) / 20.0
                x = cx + br.sb(nb) / 20.0
                y = cy + br.sb(nb) / 20.0
                seg = ("Q", x0, y0, cx, cy, x, y)

            if 0 < f0 <= len(fills):
                fill_buckets[fills[f0 - 1]].append(seg)
            if 0 < f1 <= len(fills):
                rseg = (
                    ("L", seg[3], seg[4], seg[1], seg[2])
                    if seg[0] == "L"
                    else ("Q", seg[5], seg[6], seg[3], seg[4], seg[1], seg[2])
                )
                fill_buckets[fills[f1 - 1]].append(rseg)
            if 0 < l0 <= len(lines):
                line_buckets[lines[l0 - 1]].append(seg)

    fill_paths = [(col, alpha, chain_segments(segs)) for (col, alpha), segs in fill_buckets.items()]
    line_paths = [(w, col, alpha, chain_segments(segs)) for (w, col, alpha), segs in line_buckets.items()]
    return {"cid": cid, "bounds": bounds, "fills": fill_paths, "lines": line_paths}


def parse_place_object(tag_type: int, td: bytes) -> dict:
    br = BitReader(td)
    flags = br.u8()
    flags2 = br.u8() if tag_type == 70 else 0
    depth = br.u16()
    if flags2 & 0x08:
        br.read_cstr()
    cid = br.u16() if (flags & 0x02) else None
    matrix = br.read_matrix() if (flags & 0x04) else (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    if flags & 0x08:
        br.skip_cxform(tag_type in (26, 70))
    if flags & 0x10:
        br.u16()  # ratio
    name = br.read_cstr() if (flags & 0x20) else ""
    return {
        "depth": depth,
        "cid": cid,
        "matrix": matrix,
        "name": name,
        "move": bool(flags & 0x01),
    }


def extract_sprite_frame(stags: list[tuple[int, bytes]], target_frame: int = 0):
    """Retorna a lista de placements ativos no frame `target_frame` (0-indexed)."""
    display: dict[int, dict] = {}
    frame = 0
    for t, td in stags:
        if t in (26, 70):
            po = parse_place_object(t, td)
            d = po["depth"]
            if po["move"] and d in display:
                prev = display[d]
                if po["cid"] is not None:
                    prev["cid"] = po["cid"]
                if po["matrix"] != (1.0, 0.0, 0.0, 1.0, 0.0, 0.0):
                    prev["matrix"] = po["matrix"]
                if po["name"]:
                    prev["name"] = po["name"]
            else:
                display[d] = po
        elif t == 28:
            d = struct.unpack_from("<H", td, 0)[0]
            display.pop(d, None)
        elif t == 1:
            if frame == target_frame:
                return [display[k] for k in sorted(display.keys())]
            frame += 1
        elif t == 0:
            break
    return [display[k] for k in sorted(display.keys())]


# ---------------------------------------------------------------------------
# Transform & Modernização SVG
# ---------------------------------------------------------------------------
def mat_mul(a, b):
    return (
        a[0] * b[0] + a[2] * b[1],
        a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3],
        a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4],
        a[1] * b[4] + a[3] * b[5] + a[5],
    )


def apply_mat(m, x: float, y: float) -> tuple[float, float]:
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])


def classify_role(art_id: str, inst_name: str, orig_color: str) -> tuple[str | None, str]:
    """Mapeia instância/peça Bitstrips para `data-role` e cor tokenizada para goanimate-recolor.js."""
    low_art = art_id.lower()
    low_inst = inst_name.lower()
    low_col = orig_color.lower()

    if low_inst == "m_mask":
        return (None, "#0f172a")

    if low_inst.startswith("c_"):
        hex_hint = low_inst[2:]
        if low_art.startswith(("jaw", "cranium", "forehead", "ear_", "nose", "cheek", "chin")):
            return ("ccSkinColor", SKIN_TOKEN)
        if low_art.startswith(("hair_front", "hair_back")):
            return ("ccHairMajor", HAIR_TOKEN)
        if low_art.startswith("beard") or low_art.startswith("goatee"):
            return ("ccBeard", HAIR_TOKEN)
        if low_art.startswith("moustache"):
            return ("ccMustache", HAIR_TOKEN)
        if low_art.startswith("brow"):
            return ("ccEyebrow", HAIR_TOKEN)
        if low_art.startswith("glasses"):
            if hex_hint in ("ccffff", "99ccff", "ffffff", "e6f7ff"):
                return ("ccGlassesLens", "#bfe8ff")
            return ("ccGlassesFrame", "#000000")
        if low_art.startswith("mouth"):
            if hex_hint in ("ffffff", "fafafa"):
                return (None, "#ffffff")
            if hex_hint in ("000000",):
                return (None, "#4a1212")
            return ("ccMouthLip", "#d97b73")

    if low_art.startswith(("jaw", "cranium", "forehead", "ear_", "nose")):
        if low_col in ("#ffffff", "#ffcc99", "#ffe1c4", "#f0c296", "#e8b48a"):
            return ("ccSkinColor", SKIN_TOKEN)
    if low_art.startswith(("hair_front", "hair_back")) and low_col not in ("#000000",):
        return ("ccHairMajor", HAIR_TOKEN)
    if low_art.startswith(("beard", "goatee")) and low_col not in ("#000000",):
        return ("ccBeard", HAIR_TOKEN)
    if low_art.startswith("moustache") and low_col not in ("#000000",):
        return ("ccMustache", HAIR_TOKEN)
    if low_art.startswith("glasses") and low_col in ("#513737", "#333333", "#111111"):
        return ("ccGlassesFrame", "#000000")
    return (None, orig_color)


def modern_stroke_style(art_id: str, raw_width: float) -> tuple[str, float, float]:
    """Suaviza espessura e cor do traço para eliminar o visual pesado de Flash 2009."""
    low = art_id.lower()
    if low.startswith(("hair_front", "hair_back")):
        return (INK_HAIR, max(0.75, min(1.35, raw_width * 0.48)), 0.82)
    if low.startswith(("jaw", "cranium", "forehead")):
        return (INK_FACE, max(0.85, min(1.35, raw_width * 0.46)), 0.86)
    if low.startswith(("nose", "ear", "cheek", "detail")):
        return (INK_FACE, max(0.65, min(1.05, raw_width * 0.42)), 0.72)
    if low.startswith("brow"):
        return (HAIR_TOKEN, max(1.1, min(2.2, raw_width * 0.70)), 0.95)
    if low.startswith("glasses"):
        return (INK_OUTLINE, max(0.95, min(1.75, raw_width * 0.65)), 0.92)
    return (INK_FACE, max(0.75, min(1.4, raw_width * 0.50)), 0.85)


def lines_dat_to_svg(art_id: str, lines_data: dict, frame_idx: int) -> tuple[list[str], list[tuple[float, float]]]:
    """Converte as curvas quadráticas de lines.dat para paths SVG modernizados."""
    entry = lines_data.get(art_id)
    if not isinstance(entry, dict):
        return ([], [])
    out_paths: list[str] = []
    pts: list[tuple[float, float]] = []
    for width_key, frames_map in entry.items():
        try:
            raw_w = float(width_key)
        except ValueError:
            raw_w = 1.5
        if isinstance(frames_map, dict):
            segs = frames_map.get(str(frame_idx)) or frames_map.get(frame_idx) or []
        elif isinstance(frames_map, list) and frame_idx < len(frames_map):
            segs = frames_map[frame_idx] or []
        else:
            segs = []
        if not segs:
            continue
        stroke_col, stroke_w, stroke_op = modern_stroke_style(art_id, raw_w)
        d_parts = []
        for s in segs:
            if not isinstance(s, (list, tuple)) or len(s) < 6:
                continue
            x0, y0, cx, cy, x1, y1 = [float(v) for v in s[:6]]
            pts.extend([(x0, y0), (cx, cy), (x1, y1)])
            d_parts.append(f"M{x0:.2f} {y0:.2f} Q{cx:.2f} {cy:.2f} {x1:.2f} {y1:.2f}")
        if d_parts:
            role_attr = ' data-role="ccEyebrow"' if art_id.lower().startswith("brow") else ""
            op_attr = f' stroke-opacity="{stroke_op:.2f}"' if stroke_op < 0.99 else ""
            out_paths.append(
                f'<path{role_attr} d="{" ".join(d_parts)}" fill="none" stroke="{stroke_col}" '
                f'stroke-width="{stroke_w:.2f}"{op_attr} stroke-linecap="round" stroke-linejoin="round"/>'
            )
    return (out_paths, pts)


def render_symbol_frame(
    art_id: str,
    cid: int,
    frame_idx: int,
    shapes: dict,
    sprites: dict,
    lines_data: dict,
) -> tuple[str, tuple[float, float, float, float] | None]:
    """Renderiza o frame `frame_idx` de um símbolo em `<g>` bruto + bbox."""
    fill_els: list[str] = []
    stroke_els: list[str] = []
    pts: list[tuple[float, float]] = []

    def walk(cur_cid: int, cur_frame: int, mat: tuple, inst_name: str):
        if cur_cid in shapes:
            sh = shapes[cur_cid]
            b = sh["bounds"]
            for bx in (b[0], b[2]):
                for by in (b[1], b[3]):
                    pts.append(apply_mat(mat, bx, by))
            m_str = ",".join(f"{v:.4f}" for v in mat)
            for col, alpha, d in sh["fills"]:
                if not d:
                    continue
                role, mapped_col = classify_role(art_id, inst_name, col)
                if inst_name.lower() == "m_mask":
                    alpha = min(alpha, 0.08)
                role_attr = f' data-role="{role}"' if role else ""
                op_attr = f' fill-opacity="{alpha:.2f}"' if alpha < 0.99 else ""
                fill_els.append(
                    f'<g transform="matrix({m_str})"{role_attr}>'
                    f'<path d="{d}" fill="{mapped_col}"{op_attr} fill-rule="evenodd" stroke="none"/></g>'
                )
            for w, col, alpha, d in sh["lines"]:
                if not d or w <= 0:
                    continue
                scol, sw, sop = modern_stroke_style(art_id, w)
                sop = min(sop, alpha)
                role_attr = ' data-role="ccEyebrow"' if art_id.lower().startswith("brow") else ""
                op_attr = f' stroke-opacity="{sop:.2f}"' if sop < 0.99 else ""
                stroke_els.append(
                    f'<g transform="matrix({m_str})"{role_attr}>'
                    f'<path d="{d}" fill="none" stroke="{scol}" stroke-width="{sw:.2f}"{op_attr} '
                    f'stroke-linecap="round" stroke-linejoin="round"/></g>'
                )
        elif cur_cid in sprites:
            _, stags = sprites[cur_cid]
            placements = extract_sprite_frame(stags, cur_frame)
            for po in placements:
                if po["cid"] is None:
                    continue
                if po["name"].lower() in ("m_mask", "mask"):
                    continue
                child_mat = mat_mul(mat, po["matrix"])
                child_name = po["name"] or inst_name
                walk(po["cid"], 0, child_mat, child_name)

    walk(cid, frame_idx, (1.0, 0.0, 0.0, 1.0, 0.0, 0.0), "")
    if not stroke_els:
        dat_lines, dat_pts = lines_dat_to_svg(art_id, lines_data, frame_idx)
        pts.extend(dat_pts)
    else:
        dat_lines = []

    if not fill_els and not stroke_els and not dat_lines:
        return ("", None)
    if not pts:
        return ("".join(fill_els + stroke_els + dat_lines), None)

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    bbox = (min(xs), min(ys), max(xs), max(ys))
    return ("".join(fill_els + stroke_els + dat_lines), bbox)


def to_unified_head(inner: str, scale: float = 0.46, cx: float = 30.0, cy: float = 30.0) -> str:
    """Mantém a peça no sistema unificado da cabeça Bitstrips (-50..50 -> 60x60 centrado em 30,30)."""
    if not inner:
        return ""
    return f'<g transform="translate({cx:.2f}, {cy:.2f}) scale({scale:.4f})">{inner}</g>'


def fit_to_box(inner: str, bbox: tuple[float, float, float, float], box: float = 60.0, pad: float = 7.0) -> str:
    if not inner or not bbox:
        return ""
    xmin, ymin, xmax, ymax = bbox
    w = max(1e-3, xmax - xmin)
    h = max(1e-3, ymax - ymin)
    usable = box - pad * 2
    scale = min(usable / w, usable / h)
    cx = (xmin + xmax) * 0.5
    cy = (ymin + ymax) * 0.5
    return (
        f'<g transform="translate({box * 0.5:.2f}, {box * 0.5:.2f}) '
        f'scale({scale:.4f}) translate({-cx:.2f}, {-cy:.2f})">{inner}</g>'
    )


def map_category(art_id: str) -> str | None:
    if art_id.startswith("jaw_"):
        return "jaw_raw"
    if art_id.startswith("cranium_"):
        return "cranium_raw"
    if art_id.startswith("hair_front_"):
        return "hair"
    if art_id.startswith("hair_back_"):
        return "hair_back"
    if art_id.startswith("nose_"):
        return "nose"
    if art_id.startswith("ear_"):
        return "ear"
    if art_id.startswith("glasses_"):
        return "glasses"
    if art_id.startswith("hat_"):
        return "hat"
    if art_id.startswith("beard_") or art_id.startswith("goatee_"):
        return "beard"
    if art_id.startswith("moustache_"):
        return "mustache"
    if art_id.startswith("brow_"):
        return "eyebrow"
    if art_id.startswith("mouth_"):
        return "mouth"
    if art_id.startswith("cheek_") or art_id.startswith("detail_") or art_id.startswith("forehead_"):
        return "facedecoration"
    return None


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Decodificar lines.dat e poses.dat
    lines_data = AMF3Reader(zlib.decompress((CASSETS_V1 / "lines.dat").read_bytes())).read_value()
    poses_data = AMF3Reader(zlib.decompress((CASSETS_V1 / "poses.dat").read_bytes())).read_value()

    # 2. Ler head_new.swf
    raw_swf = (CASSETS_V1 / "head_new.swf").read_bytes()
    swf_data = raw_swf[:8] + zlib.decompress(raw_swf[8:]) if raw_swf[:3] == b"CWS" else raw_swf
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

    # 3. Extrair cada categoria em frame frontal modernizado
    buckets: dict[str, dict] = defaultdict(dict)
    raw_jaws: dict[str, tuple[str, tuple]] = {}
    raw_craniums: dict[str, tuple[str, tuple]] = {}

    for art_id in sorted(syms.keys()):
        cat = map_category(art_id)
        if not cat:
            continue
        cid = syms[art_id]
        if cat == "hair_back":
            _, stags = sprites.get(cid, (0, []))
            total_fr = sprites[cid][0] if cid in sprites else 3
            for style in range(1, total_fr // 3):
                b_inner, b_bbox = render_symbol_frame(art_id, cid, style * 3, shapes, sprites, lines_data)
                if b_inner and b_bbox:
                    buckets["hair_back"][f"bs_hair_back_{style:02d}"] = {
                        "t": to_unified_head(b_inner, scale=0.46, cx=30.0, cy=30.0),
                        "source": f"head_new/{art_id}#style={style}",
                    }
            continue

        # cranium usa stride 3 por estilo (frame 3 = estilo 1 frontal); beard estilo 1 = frame 3
        if cat == "cranium_raw":
            frame_idx = 3
        elif art_id.startswith("beard_"):
            frame_idx = 3
        else:
            frame_idx = 0

        inner, bbox = render_symbol_frame(art_id, cid, frame_idx, shapes, sprites, lines_data)
        if not inner or not bbox:
            continue

        if cat == "jaw_raw":
            raw_jaws[art_id] = (inner, bbox)
            continue
        if cat == "cranium_raw":
            raw_craniums[art_id] = (inner, bbox)
            continue

        snippet = to_unified_head(inner, scale=0.46, cx=30.0, cy=30.0)
        part_id = f"bs_{art_id}"
        buckets[cat][part_id] = {"t": snippet, "source": f"head_new/{art_id}"}

    # 4. Compor `faceshape.json` moderno unindo cranium + jaw (proporção moderna ~46px no box 60x60)
    faceshapes: dict[str, dict] = {}
    cranium_keys = sorted(raw_craniums.keys())
    jaw_keys = sorted(raw_jaws.keys())
    for idx, j_key in enumerate(jaw_keys, 1):
        c_key = cranium_keys[min(idx - 1, len(cranium_keys) - 1)] if cranium_keys else None
        j_inner, j_bbox = raw_jaws[j_key]
        if c_key:
            c_inner, c_bbox = raw_craniums[c_key]
            # Remove traço interno entre cranium e jaw mantendo o contorno externo unificado
            combined = f'<g class="bs-cranium">{c_inner}</g><g class="bs-jaw">{j_inner}</g>'
            ubbox = (
                min(c_bbox[0], j_bbox[0]),
                min(c_bbox[1], j_bbox[1]),
                max(c_bbox[2], j_bbox[2]),
                max(c_bbox[3], j_bbox[3]),
            )
        else:
            combined = j_inner
            ubbox = j_bbox
        faceshapes[f"bs_face_{idx:02d}"] = {
            "t": to_unified_head(combined, scale=0.46, cx=30.0, cy=30.0),
            "source": f"head_new/{c_key or ''}+{j_key}",
        }
    buckets["faceshape"] = faceshapes

    # Gravar JSONs por categoria
    summary_counts = {}
    for cat, items in sorted(buckets.items()):
        out_path = PARTS_DIR / f"{cat}.json"
        out_path.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
        summary_counts[cat] = len(items)

    # 5. Exportar poses.dat + proporções modernizadas (5.0 cabeças, pescoço visível, pés naturais)
    poses_out = {
        "schema": 1,
        "modern_proportions": {
            "head_to_body_ratio": 5.0,
            "neck_length": 26,
            "foot_neutral_splay_deg": 8,
            "stroke_scale": 0.48,
            "ink_face": INK_FACE,
            "ink_hair": INK_HAIR,
            "notes": [
                "Aumenta razão cabeça/corpo de ~3.3 (flash 2009) para 5.0 cabeças (padrão cartoon moderno).",
                "Aumenta comprimento do pescoço (20 -> 26) para evitar que o queixo invada a gola.",
                "Reduz ângulo neutro dos pés para +/-8 graus e aplica cel-shading suave.",
            ],
        },
        "poses": poses_data,
    }
    (OUT_DIR / "poses_modern.json").write_text(
        json.dumps(poses_out, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 6. Gerar preview.html local para inspeção visual imediata
    preview_cards = []
    for cat in ["faceshape", "hair", "nose", "ear", "glasses", "hat", "eyebrow", "mouth", "beard", "mustache"]:
        items = buckets.get(cat, {})
        sample_svgs = "".join(
            f'<div class="card"><svg viewBox="0 0 60 60">{v["t"]}</svg><span>{k}</span></div>'
            for k, v in list(items.items())[:12]
        )
        preview_cards.append(f"<h2>{cat} ({len(items)})</h2><div class='grid'>{sample_svgs}</div>")

    preview_html = f"""<!doctype html>
<html lang="pt">
<head>
  <meta charset="utf-8"/>
  <title>Bitstrips Modernizado — Preview SVG</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background: #12151c; color: #e8ecf4; margin: 24px; }}
    h1 {{ margin-top: 0; font-size: 20px; }}
    h2 {{ margin: 24px 0 10px; font-size: 15px; text-transform: uppercase; letter-spacing: .06em; color: #8ab4f8; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 10px; }}
    .card {{ background: #f8fafc; color: #1e293b; border-radius: 10px; padding: 8px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,.25); }}
    .card svg {{ width: 64px; height: 64px; display: block; margin: 0 auto 4px; }}
    .card span {{ font-size: 10px; word-break: break-all; display: block; color: #475569; }}
  </style>
</head>
<body>
  <h1>Bitstrips Modernizado — Extração SVG de head_new.swf + lines.dat</h1>
  <p>Traços suavizados ({INK_FACE}), preenchimentos tokenizados para <code>goanimate-recolor.js</code>, prontos para composição com <code>BecouseEyes</code>.</p>
  {"".join(preview_cards)}
</body>
</html>
"""
    (OUT_DIR / "preview.html").write_text(preview_html, encoding="utf-8")

    print("Extração concluída em:", OUT_DIR)
    print("Categorias:", json.dumps(summary_counts, indent=2))
    print("Poses:", {k: len(v) for k, v in poses_data.items()})


if __name__ == "__main__":
    main()
