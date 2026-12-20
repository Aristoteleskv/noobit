#!/usr/bin/env python3
"""Wrap the Becouse eye SVG and import into head_new.swf."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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

# Read the sample SVG (from Node generation)
svg_path = Path('tmp_patch/becouse_eyes_sample.svg')
if not svg_path.is_file():
    print("ERROR: becouse_eyes_sample.svg not found", file=sys.stderr)
    sys.exit(1)

inner = svg_path.read_text(encoding="utf-8")
# Build full SVG - use single quotes outer, double quotes inside for SVG attrs
# The xml declaration needs escaping; use chr(92) for backslash
BS = chr(92)
xml_dec = "<?xml version" + BS + "1.0" + BS + " encoding="
# Use single quotes for the encoding value to avoid escaping
xml_dec += "'UTF-8' "
xml_dec += "standalone=\"no\"?>\n"
# SVG wrapper
svg_open = '<svg xmlns="http://www.w3.org/2000/svg" width="60px" height="30px" viewBox="-40 -20 80 40">\n'
svg_close = "</svg>\n"
full_svg = xml_dec + svg_open + inner + svg_close

# Write to import dir
import_dir = Path('tmp_patch') / 'becouse_eye_import4'
import_dir.mkdir(parents=True, exist_ok=True)
for f in import_dir.glob("*.svg"):
    f.unlink()
(Path(import_dir / "1.svg")).write_text(full_svg, encoding="utf-8", newline="\n")

# Run FFDec import
out_swf = Path('tmp_patch') / 'becouse_eye_test4.swf'
swf_path = Path('cassets.bitstrips.com/art/v1/head_new.swf')
JAVA = str(_find_java())
FFDEC = str(ROOT / "tools" / "ffdec" / "ffdec.jar")

cmd = [JAVA, "-jar", FFDEC, "-importShapes", str(swf_path), str(out_swf), str(import_dir)]
proc = subprocess.run(cmd, capture_output=True, text=True)
print("Return code:", proc.returncode)
print("STDOUT:", proc.stdout[-300:] if len(proc.stdout) > 300 else proc.stdout)
print("STDERR:", proc.stderr[-300:] if len(proc.stderr) > 300 else proc.stderr)
