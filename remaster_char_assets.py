#!/usr/bin/env python3
"""Remaster local CharBuilder assets without changing the SWF workflow.

Two things are changed:
  1) CharBuilder.swf script palettes/defaults -> modern Bitstrips palette
     (based on exported_modern/modern-studio.js).
  2) External art SWFs (head_new/bare/pants05/shirt02) -> softer outlines:
     pure black strokes become dark warm ink (#2c2019).

Everything is local and reversible: originals are copied to *.pre_remaster.bak.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _find_java():
    exe = "java.exe" if os.name == "nt" else "java"
    for cand in (os.environ.get("JAVA_HOME"), shutil.which("java"), r"C:\Tools\jdk-17\bin\java.exe"):
        if not cand:
            continue
        p = Path(cand)
        if p.is_dir():
            p = p / "bin" / exe
        if p.is_file():
            return p
    return Path("java")


JAVA = _find_java()
FFDEC = ROOT / "tools" / "ffdec" / "ffdec.jar"
SCRIPTS = ROOT / "tmp_patch" / "char_scripts" / "scripts"
PATCH_SCRIPTS = ROOT / "tmp_patch" / "char_assets_patch" / "scripts"
CHAR_SWF = ROOT / "Builds" / "CharBuilder.swf"
TMP = ROOT / "tmp_patch" / "remaster_work"

INK = "2c2019"
BLACKS = {"000000", "080808", "111111", "1a1a1a", "222222", "333333", "3f3f3f"}

# (relative script, old, new, expected_count)
AS3_CHANGES = [
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["ffcc99"] = ["ffe1c4","f6c9a4","e4a77d","c68356","8d5524"];',
        'colours["ffcc99"] = ["5c3419","8d5524","c68356","e4a77d","ffe1c4"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["926715"] = ["d6a856","b97b3e","6d442a","3d271b","1c1c1c"];',
        'colours["926715"] = ["1c1c1c","3d271b","6d442a","b97b3e","d6a856"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["4f453e"] = ["d6a856","b97b3e","6d442a","3d271b","1c1c1c"];',
        'colours["4f453e"] = ["1c1c1c","3d271b","6d442a","b97b3e","d6a856"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["36a7e9"] = ["4f311c","8c4c24","2e6f9e","3a7d56","5e6b78"];',
        'colours["36a7e9"] = ["4f311c","8c4c24","2e6f9e","3a7d56","5e6b78"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["fffffe"] = ["fffffe","99ccff","e1e100","cc0033","ff9999"];',
        'colours["fffffe"] = ["e2e8f0","94a3b8","4f8df7","2f8564","c94545"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["f5f5f5"] = ["f5f5f5","3399cc","006699","828200","66380f"];',
        'colours["f5f5f5"] = ["e2e8f0","7f8ea3","4d5c73","2f3e56","1e2430"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["838383"] = ["f3f3f3","cccccc","999999","990000","292929"];',
        'colours["838383"] = ["e2e8f0","94a3b8","64748b","7c4da3","1e293b"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["422828"] = ["f3f3f3","99ccff","cc0033","91553d","292929"];',
        'colours["422828"] = ["e2e8f0","5a4031","b93838","3b6cb7","22262e"];',
        1,
    ),
    (
        "com/bitstrips/builder/BodyBuilderWizard.as",
        "colours = [6042649,9262372,13009750,14985085,16769476];",
        "colours = [6042649,9262372,13009750,14985085,16769476];",
        1,
    ),
    (
        "com/bitstrips/builder/BodyBuilderWizard.as",
        'var _loc3_:uint = uint(int("0x1c1c1c"));',
        'var _loc3_:uint = uint(int("0x1c1c1c"));',
        1,
    ),
    (
        "com/bitstrips/character/Head.as",
        'cld.set_colour("ffcc99",9262372);',
        'cld.set_colour("ffcc99",9262372);',
        2,
    ),
    (
        "com/bitstrips/character/Head.as",
        'cld.set_colour("926715",1842204);',
        'cld.set_colour("926715",1842204);',
        2,
    ),
    (
        "com/bitstrips/character/Body.as",
        'cld.set_colour("ffcc99",9262372);',
        'cld.set_colour("ffcc99",9262372);',
        1,
    ),
    (
        "com/bitstrips/character/BodyBuilder.as",
        'body.cld.set_colour("ffcc99",int("0x8d5524"));',
        'body.cld.set_colour("ffcc99",int("0x8d5524"));',
        1,
    ),
]

ASSET_SWFS = [
    ROOT / "cassets.bitstrips.com/art/v1/head_new.swf",
    ROOT / "cassets.bitstrips.com/art/v1/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/pants05.swf",
    ROOT / "cassets.bitstrips.com/art/v2/shirt02.swf",
]

# Active art SWFs referenced by ArtLoader.swf_urls in CharBuilder.swf
ACTIVE_ART_ENTRIES = [
    ("bare", 2),
    ("glove01", 3), ("glove02", 2),
    ("jacket01", 2), ("jacket02", 4),
    ("necklace00", 2), ("necklace01", 2),
    ("pants01", 2), ("pants02", 2), ("pants03", 2), ("pants04", 2), ("pants05", 2), ("pants06", 2),
    ("scarf01", 2),
    ("shirt01", 2), ("shirt02", 2), ("shirt03", 2), ("shirt04", 2), ("shirt05", 2),
    ("shirt06", 2), ("shirt07", 2), ("shirt08", 2), ("shirt09", 2),
    ("shoe01", 2), ("shoe02", 2), ("shoe03", 2), ("shoe04", 2), ("shoe05", 2),
    ("skirt01", 2), ("skirt02", 3), ("skirt03", 2),
    ("sock01", 2), ("sock02", 2),
    ("strap01", 5),
    ("sweater01", 4),
    ("tie01", 2),
    ("waist01", 3),
]

INK = "2c2019"
INK_RGB = (0x2C, 0x20, 0x19)
BLACKS_RGB = {(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)) for h in BLACKS}
STROKE_RE = re.compile(r'stroke="#([0-9a-fA-F]{6})"')


def run_ffdec(*args: str) -> None:
    cmd = [str(JAVA), "-jar", str(FFDEC), *args]
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-20:])
        raise RuntimeError(f"FFDec failed: {' '.join(args)}\n{tail}")


def patch_scripts() -> None:
    if PATCH_SCRIPTS.exists():
        shutil.rmtree(PATCH_SCRIPTS)
    for rel, old, new, expected in AS3_CHANGES:
        src = SCRIPTS / rel
        if not src.is_file():
            raise FileNotFoundError(src)
        dst = PATCH_SCRIPTS / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copy2(src, dst)
        text = dst.read_text(encoding="utf-8")
        found = text.count(old)
        if found != expected:
            raise RuntimeError(f"{rel}: expected {expected} occurrence(s), got {found}: {old}")
        dst.write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    backup = CHAR_SWF.with_suffix(CHAR_SWF.suffix + ".pre_remaster.bak")
    if not backup.exists():
        shutil.copy2(CHAR_SWF, backup)
    out_tmp = CHAR_SWF.with_name(CHAR_SWF.stem + ".remaster.swf")
    run_ffdec("-importScript", str(CHAR_SWF), str(out_tmp), str(PATCH_SCRIPTS))
    out_tmp.replace(CHAR_SWF)
    print(f"[ok] {CHAR_SWF.relative_to(ROOT)} palettes modernizadas")


def modernize_svg(text: str) -> str | None:
    def repl(match: re.Match[str]) -> str:
        color = match.group(1).lower()
        if color in BLACKS:
            return f'stroke="#{INK}"'
        return match.group(0)

    new = STROKE_RE.sub(repl, text)
    return new if new != text else None


class _BitReader:
    def __init__(self, data: bytearray, byte_pos: int):
        self.data = data
        self.byte_pos = byte_pos
        self.bit_pos = 0

    def align(self) -> int:
        if self.bit_pos:
            self.byte_pos += 1
            self.bit_pos = 0
        return self.byte_pos

    def read_bits(self, n: int) -> int:
        val = 0
        while n > 0:
            if self.byte_pos >= len(self.data):
                raise EOFError("Unexpected EOF in SWF bitstream")
            avail = 8 - self.bit_pos
            take = n if n < avail else avail
            shift = avail - take
            mask = (1 << take) - 1
            val = (val << take) | ((self.data[self.byte_pos] >> shift) & mask)
            self.bit_pos += take
            if self.bit_pos == 8:
                self.byte_pos += 1
                self.bit_pos = 0
            n -= take
        return val

    def read_sb(self, n: int) -> int:
        if n == 0:
            return 0
        v = self.read_bits(n)
        if v & (1 << (n - 1)):
            v -= 1 << n
        return v


def _skip_rect(buf: bytearray, pos: int) -> int:
    br = _BitReader(buf, pos)
    nbits = br.read_bits(5)
    br.read_bits(4 * nbits)
    return br.align()


def _skip_matrix(buf: bytearray, pos: int) -> int:
    br = _BitReader(buf, pos)
    if br.read_bits(1):
        br.read_bits(2 * br.read_bits(5))
    if br.read_bits(1):
        br.read_bits(2 * br.read_bits(5))
    nbits = br.read_bits(5)
    br.read_bits(2 * nbits)
    return br.align()


def _skip_fill_style(buf: bytearray, pos: int, shape_ver: int) -> int:
    ftype = buf[pos]
    pos += 1
    rgba = 4 if shape_ver >= 3 else 3
    if ftype == 0x00:
        return pos + rgba
    if ftype in (0x10, 0x12, 0x13):
        pos = _skip_matrix(buf, pos)
        n_stops = buf[pos] & 0x0F
        pos += 1
        pos += n_stops * (1 + rgba)
        if ftype == 0x13:
            pos += 2
        return pos
    if ftype in (0x40, 0x41, 0x42, 0x43):
        pos += 2
        return _skip_matrix(buf, pos)
    raise ValueError(f"Unsupported SWF fill type 0x{ftype:02x}")


def _read_style_count(buf: bytearray, pos: int, shape_ver: int) -> tuple[int, int]:
    cnt = buf[pos]
    pos += 1
    if cnt == 0xFF and shape_ver >= 2:
        cnt = int.from_bytes(buf[pos:pos + 2], "little")
        pos += 2
    return cnt, pos


def _patch_styles(buf: bytearray, pos: int, shape_ver: int, stroke_scale: float) -> tuple[int, int]:
    changes = 0
    f_cnt, pos = _read_style_count(buf, pos, shape_ver)
    for _ in range(f_cnt):
        pos = _skip_fill_style(buf, pos, shape_ver)

    l_cnt, pos = _read_style_count(buf, pos, shape_ver)
    for _ in range(l_cnt):
        w_pos = pos
        width = int.from_bytes(buf[w_pos:w_pos + 2], "little")
        pos += 2
        if shape_ver < 4:
            rgb_pos = pos
            rgb = (buf[rgb_pos], buf[rgb_pos + 1], buf[rgb_pos + 2])
            if rgb in BLACKS_RGB:
                buf[rgb_pos:rgb_pos + 3] = bytes(INK_RGB)
                changes += 1
            if stroke_scale != 1.0 and width > 24 and width != 40:
                new_w = 40
                buf[w_pos:w_pos + 2] = new_w.to_bytes(2, "little")
                changes += 1
            pos += 4 if shape_ver == 3 else 3
        else:
            b0 = buf[pos]
            pos += 2
            join_style = (b0 >> 4) & 3
            has_fill = (b0 >> 3) & 1
            if join_style == 2:
                pos += 2
            if has_fill == 0:
                rgb_pos = pos
                rgb = (buf[rgb_pos], buf[rgb_pos + 1], buf[rgb_pos + 2])
                if rgb in BLACKS_RGB:
                    buf[rgb_pos:rgb_pos + 3] = bytes(INK_RGB)
                    changes += 1
                if stroke_scale != 1.0 and width > 24 and width != 40:
                    new_w = 40
                    buf[w_pos:w_pos + 2] = new_w.to_bytes(2, "little")
                    changes += 1
                pos += 4
            else:
                pos = _skip_fill_style(buf, pos, 4)
    return pos, changes


def _patch_shape_tag(buf: bytearray, start: int, end: int, shape_ver: int, stroke_scale: float) -> int:
    pos = start + 2  # ShapeId
    pos = _skip_rect(buf, pos)  # ShapeBounds
    if shape_ver == 4:
        pos = _skip_rect(buf, pos)  # EdgeBounds
        pos += 1  # flags

    changes = 0
    pos, c = _patch_styles(buf, pos, shape_ver, stroke_scale)
    changes += c

    br = _BitReader(buf, pos)
    n_fill_bits = br.read_bits(4)
    n_line_bits = br.read_bits(4)
    while br.byte_pos < end:
        type_flag = br.read_bits(1)
        if type_flag == 0:
            flags = br.read_bits(5)
            if flags == 0:  # EndShapeRecord
                break
            if flags & 0x01:  # StateMoveTo
                n_bits = br.read_bits(5)
                br.read_bits(2 * n_bits)
            if flags & 0x02:  # StateFillStyle0
                br.read_bits(n_fill_bits)
            if flags & 0x04:  # StateFillStyle1
                br.read_bits(n_fill_bits)
            if flags & 0x08:  # StateLineStyle
                br.read_bits(n_line_bits)
            if (flags & 0x10) and shape_ver >= 2:  # StateNewStyles
                pos = br.align()
                pos, c = _patch_styles(buf, pos, shape_ver, stroke_scale)
                changes += c
                br = _BitReader(buf, pos)
                n_fill_bits = br.read_bits(4)
                n_line_bits = br.read_bits(4)
        else:
            straight = br.read_bits(1)
            n_bits = br.read_bits(4) + 2
            if straight:
                general = br.read_bits(1)
                if general:
                    br.read_bits(2 * n_bits)
                else:
                    br.read_bits(1)
                    br.read_bits(n_bits)
            else:
                br.read_bits(4 * n_bits)
    return changes


def remaster_swf_binary(swf: Path, stroke_scale: float = 0.85) -> int:
    """Patch DefineShape1-4 black strokes (#000..#3f3f3f -> #2c2019) in-place."""
    import struct
    import zlib

    data = swf.read_bytes()
    sig = data[:3]
    if sig not in (b"FWS", b"CWS"):
        return 0
    header8 = bytearray(data[:8])
    raw = bytearray(zlib.decompress(data[8:]) if sig == b"CWS" else data[8:])

    pos = _skip_rect(raw, 0) + 4  # RECT + FrameRate(2) + FrameCount(2)
    shape_ver_map = {2: 1, 22: 2, 32: 3, 83: 4}
    total_changes = 0
    while pos + 2 <= len(raw):
        tc = struct.unpack_from("<H", raw, pos)[0]
        tag_type = tc >> 6
        tag_len = tc & 0x3F
        pos += 2
        if tag_len == 0x3F:
            tag_len = struct.unpack_from("<I", raw, pos)[0]
            pos += 4
        tag_end = pos + tag_len
        if tag_type in shape_ver_map:
            total_changes += _patch_shape_tag(raw, pos, tag_end, shape_ver_map[tag_type], stroke_scale)
        pos = tag_end
        if tag_type == 0:
            break

    if total_changes == 0:
        return 0

    backup = swf.with_suffix(swf.suffix + ".pre_remaster.bak")
    if not backup.exists():
        shutil.copy2(swf, backup)
    body = zlib.compress(bytes(raw), 9) if sig == b"CWS" else bytes(raw)
    out = bytes(header8[:4]) + struct.pack("<I", 8 + len(raw)) + body
    tmp = swf.with_name(swf.stem + ".remaster.tmp")
    tmp.write_bytes(out)
    tmp.replace(swf)
    return total_changes


def collect_target_swfs(all_art: bool = False) -> list[Path]:
    seen: set[Path] = set()
    targets: list[Path] = []
    for p in ASSET_SWFS:
        if p.is_file() and p not in seen:
            seen.add(p)
            targets.append(p)
    for name, ver in ACTIVE_ART_ENTRIES:
        p = ROOT / "cassets.bitstrips.com" / "art" / f"v{ver}" / f"{name}.swf"
        if p.is_file() and p not in seen:
            seen.add(p)
            targets.append(p)
    if all_art:
        art_root = ROOT / "cassets.bitstrips.com" / "art"
        if art_root.is_dir():
            for p in sorted(art_root.rglob("*.swf")):
                if p.is_file() and p not in seen and ".pre_remaster." not in p.name:
                    seen.add(p)
                    targets.append(p)
    return targets


def main(argv: list[str] | None = None) -> int:
    args = set(argv or sys.argv[1:])
    if "--assets-only" not in args:
        if not JAVA.is_file() or not FFDEC.is_file():
            print("Ferramentas ausentes: Java/FFDec", file=sys.stderr)
            return 1
        patch_scripts()

    all_art = "--all-art" in args
    for swf in collect_target_swfs(all_art=all_art):
        changes = remaster_swf_binary(swf, stroke_scale=0.85)
        if changes:
            print(f"[ok] {swf.relative_to(ROOT)}: {changes} ajustes de traço ({INK})")
        elif not all_art:
            print(f"[--] {swf.relative_to(ROOT)}: já remasterizado / sem traços pretos")
    print("Remaster concluído. Backups *.pre_remaster.bak preservados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
