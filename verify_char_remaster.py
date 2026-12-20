#!/usr/bin/env python3
"""Verifica se o remaster do CharBuilder está presente nos SWFs finais."""

from __future__ import annotations

import os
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
TMP = ROOT / "tmp_patch" / "verify_remaster"
CHAR_SWF = ROOT / "Builds" / "CharBuilder.swf"

ASSETS = [
    ROOT / "cassets.bitstrips.com/art/v1/head_new.swf",
    ROOT / "cassets.bitstrips.com/art/v1/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/pants05.swf",
    ROOT / "cassets.bitstrips.com/art/v2/shirt02.swf",
]

SCRIPT_CHECKS = {
    "com/bitstrips/ui/ColourBoxes.as": [
        'colours["ffcc99"] = ["ffe1c4","f6c9a4","e4a77d","c68356","8d5524"];',
        'colours["926715"] = ["d6a856","b97b3e","6d442a","3d271b","1c1c1c"];',
    ],
    "com/bitstrips/builder/BodyBuilderWizard.as": [
        "colours = [16769476,16173476,14985085,13009750,9262372];",
    ],
    "com/bitstrips/character/Head.as": [
        'cld.set_colour("ffcc99",16173476);',
        'cld.set_colour("926715",7160874);',
    ],
    "com/bitstrips/character/Body.as": [
        'cld.set_colour("ffcc99",16173476);',
    ],
    "com/bitstrips/character/BodyBuilder.as": [
        'body.cld.set_colour("ffcc99",int("0xf6c9a4"));',
    ],
    "com/bitstrips/builder/BodyBuilderUI.as": [
        'trace("LOCAL PATCH bs_error: " + param1.text);',
    ],
    "com/bitstrips/core/Remote.as": [
        'trace("LOCAL PATCH log_error_post skipped: " + param1);',
    ],
}


def run_ffdec(*args: str) -> None:
    proc = subprocess.run([str(JAVA), "-jar", str(FFDEC), *args], cwd=ROOT, text=True, capture_output=True)
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-15:])
        raise RuntimeError(f"FFDec failed: {' '.join(args)}\n{tail}")


def main() -> int:
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)

    script_dir = TMP / "dump"
    run_ffdec("-export", "script", str(script_dir), str(CHAR_SWF))
    ok = True
    for rel, needles in SCRIPT_CHECKS.items():
        path = script_dir / "scripts" / rel
        text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
        for needle in needles:
            hit = needle in text
            print(("  OK  " if hit else " FAIL ") + f"{rel}: {needle[:72]}")
            ok = ok and hit

    for swf in ASSETS:
        out = TMP / ("shapes_" + swf.stem)
        run_ffdec("-export", "shape", str(out), str(swf))
        count = 0
        for svg in out.glob("*.svg"):
            if 'stroke="#2c2019"' in svg.read_text(encoding="utf-8", errors="replace"):
                count += 1
        hit = count > 0
        print(("  OK  " if hit else " FAIL ") + f"{swf.relative_to(ROOT)}: {count} shapes com #2c2019")
        ok = ok and hit

    print("VERIFY OK" if ok else "VERIFY FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
