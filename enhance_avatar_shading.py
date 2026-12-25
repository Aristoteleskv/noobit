#!/usr/bin/env python3
"""Apply reproducible local shading pass to avatar art SWFs.

For each shape SVG:
  - add a darker offset silhouette (bottom-right contact shadow),
  - add a lighter offset silhouette (top-left light rim),
  - slightly vary stroke width by region luminance.
All CIDs stay unchanged: FFDec imports by filename=<cid>.
Backups are written as *.pre_shading.bak.
"""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys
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
TMP = ROOT / "tmp_patch" / "shading_work"

ASSETS = [
    ROOT / "cassets.bitstrips.com/art/v1/head_new.swf",
    ROOT / "cassets.bitstrips.com/art/v1/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/pants05.swf",
    ROOT / "cassets.bitstrips.com/art/v2/shirt02.swf",
]

PATH_RE = re.compile(r'<path\s+([^>]*?)/>')
ATTR_RE = re.compile(r'(\w[\w:-]*)="([^"]*)"')
FILL_RE = re.compile(r'^#([0-9a-fA-F]{6})$')
STROKE_W_RE = re.compile(r'stroke-width="([0-9.]+)"')


def fmt(v):
    s = f"{v:.2f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def shade(hex_color, factor):
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    if factor >= 0:
        r = int(r + (255 - r) * factor)
        g = int(g + (255 - g) * factor)
        b = int(b + (255 - b) * factor)
    else:
        k = 1.0 + factor
        r = int(r * k)
        g = int(g * k)
        b = int(b * k)
    return f"{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def luminance(hex_color):
    r = int(hex_color[0:2], 16) / 255
    g = int(hex_color[2:4], 16) / 255
    b = int(hex_color[4:6], 16) / 255
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def run_ffdec(*args):
    proc = subprocess.run([str(JAVA), "-jar", str(FFDEC), *args], cwd=ROOT, text=True, capture_output=True)
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-25:])
        raise RuntimeError(f"FFDec failed: {' '.join(args)}\n{tail}")


def enhance_svg(text: str, cid: str) -> str | None:
    if 'id="bs-clip-' in text:
        return None
    matches = list(PATH_RE.finditer(text))
    if not matches:
        return None

    ops: list[tuple[int, int, str]] = []
    used = 0
    for m in matches:
        if used >= 2:
            break
        attrs_blob = m.group(1)
        attrs = dict(ATTR_RE.findall(attrs_blob))
        fill = attrs.get('fill', '')
        fm = FILL_RE.match(fill)
        d = attrs.get('d')
        if not fm or not d:
            continue
        base = fm.group(1).lower()
        lum = luminance(base)
        dark = shade(base, -0.14)
        light = shade(base, 0.12)
        sm = STROKE_W_RE.search(attrs_blob)
        stroke_col = attrs.get('stroke', 'none')
        if sm:
            old_w = float(sm.group(1))
            factor = 1.08 if lum > 0.62 else (0.88 if lum < 0.25 else 1.0)
            new_w = max(0.25, min(old_w * factor, old_w + 1.0))
            new_attrs = attrs_blob.replace(sm.group(0), f'stroke-width="{fmt(new_w)}"', 1)
        else:
            new_attrs = attrs_blob

        fill_only_attrs = re.sub(r'\s*stroke="[^"]*"', '', new_attrs)
        fill_only_attrs = re.sub(r'\s*stroke-width="[^"]*"', '', fill_only_attrs)
        stroke_only_attrs = re.sub(r'fill="[^"]*"', 'fill="none"', new_attrs)

        clip_id = f"bs-clip-{cid}-{used}"
        # Clipped inner bottom-right crescent shadow, then outline drawn on top
        shaded = (
            f'<path {fill_only_attrs} stroke="none"/>\n'
            f'    <clipPath id="{clip_id}"><path d="{d}"/></clipPath>\n'
            f'    <g clip-path="url(#{clip_id})">\n'
            f'      <path d="{d}" fill="#{dark}" stroke="none"/>\n'
            f'      <g transform="matrix(1,0,0,1,-0.85,-1.1)"><path d="{d}" fill="#{base}" stroke="none"/></g>\n'
            f'    </g>'
        )
        if stroke_col and stroke_col != 'none':
            shaded += f'\n    <path {stroke_only_attrs}/>'
        ops.append((m.start(), m.end(), shaded))
        used += 1

    if not ops:
        return None
    out = text
    for start, end, replacement in reversed(ops):
        out = out[:start] + replacement + out[end:]
    return out


def excluded_cids():
    map_path = ROOT / "tmp_patch" / "head_shape_map.json"
    if not map_path.exists():
        return set()
    data = json.loads(map_path.read_text(encoding='utf-8'))
    cids = set()
    for art, frames in data.items():
        if not (art.startswith('eye_art') or art.startswith('mouth_art')):
            continue
        for items in frames:
            for item in items:
                cids.add(int(item['cid']))
    return cids


def process(swf: Path, skip_cids: set[int]):
    tag = swf.stem
    work = TMP / tag
    if work.exists():
        shutil.rmtree(work)
    exp = work / 'exported'
    imp = work / 'imported'
    exp.mkdir(parents=True)
    imp.mkdir(parents=True)
    run_ffdec('-export', 'shape', str(exp), str(swf))
    changed = 0
    for svg in sorted(exp.glob('*.svg')):
        try:
            cid = int(svg.stem)
        except ValueError:
            continue
        if cid in skip_cids:
            continue
        text = svg.read_text(encoding='utf-8', errors='replace')
        new = enhance_svg(text, str(cid))
        if new and new != text:
            (imp / svg.name).write_text(new, encoding='utf-8', newline='\n')
            changed += 1
    if changed == 0:
        print(f'[--] {swf.name}: no shapes enhanced')
        return
    backup = swf.with_suffix(swf.suffix + '.pre_shading.bak')
    if not backup.exists():
        shutil.copy2(swf, backup)
    out_tmp = swf.with_name(swf.stem + '.shaded.swf')
    run_ffdec('-importShapes', str(swf), str(out_tmp), str(imp))
    out_tmp.replace(swf)
    print(f'[ok] {swf.name}: {changed} shapes shaded')


def main():
    if not JAVA.is_file() or not FFDEC.is_file():
        print('Missing Java/FFDec', file=sys.stderr)
        return 1
    TMP.mkdir(parents=True, exist_ok=True)
    skip = excluded_cids()
    print(f'Skipping {len(skip)} Becouse eye/mouth CIDs in head_new.swf')
    for swf in ASSETS:
        process(swf, skip if swf.name == 'head_new.swf' else set())
    print('Shading pass complete. Backups *.pre_shading.bak preserved.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
