#!/usr/bin/env python3
"""Import a Becouse eye SVG into head_new.swf and verify naming."""

import os
import shutil
import subprocess
import sys
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # go up from tmp_patch to Bitstrips-Assets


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

svg_path = ROOT / "tmp_patch" / "becouse_eyes_sample.svg"
if not svg_path.is_file():
    print("ERROR: becouse_eyes_sample.svg not found", file=sys.stderr)
    sys.exit(1)

inner = svg_path.read_text(encoding="utf-8")
# Wrap the Becouse SVG in the proper container
full_svg = "<?xml version='1.0' encoding='UTF-8' standalone='no'?>\n"
full_svg += "<svg xmlns='http://www.w3.org/2000/svg' width='60px' height='30px' viewBox='-40 -20 80 40'>\n"
full_svg += inner
full_svg += "</svg>\n"

import_dir = ROOT / "tmp_patch" / "becouse_eyes_import3"
import_dir.mkdir(parents=True, exist_ok=True)
for f in import_dir.glob("*.svg"):
    f.unlink()
(Path(import_dir / "1.svg")).write_text(full_svg, encoding="utf-8", newline="\n")

out_swf = ROOT / "tmp_patch" / "becouse_test_out3.swf"
cmd = [str(JAVA), "-jar", str(FFDEC), "-importShapes",
       str(ROOT / "cassets.bitstrips.com/art/v1/head_new.swf"),
       str(out_swf), str(import_dir)]
proc = subprocess.run(cmd, capture_output=True, text=True)
print("Return code:", proc.returncode)
print("STDOUT:", proc.stdout[-500:] if len(proc.stdout) > 500 else proc.stdout)
print("STDERR:", proc.stderr[-500:] if len(proc.stderr) > 500 else proc.stderr)
