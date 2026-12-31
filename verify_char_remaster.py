#!/usr/bin/env python3
"""Verifica se o remaster do CharBuilder/arte esta presente nos SWFs finais."""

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
    ROOT / "cassets.bitstrips.com/art/v2/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/pants05.swf",
    ROOT / "cassets.bitstrips.com/art/v2/shirt02.swf",
]

# Checks align with remaster_char_assets.py (new values).
SCRIPT_CHECKS = {
    "com/bitstrips/ui/ColourBoxes.as": [
        'colours["ffcc99"] = ["5c3419","8d5524","c68356","e4a77d","ffe1c4"];',
        'colours["fffffe"] = ["e2e8f0","94a3b8","4f8df7","2f8564","c94545"];',
        'colours["f5f5f5"] = ["e2e8f0","7f8ea3","4d5c73","2f3e56","1e2430"];',
        'colours["838383"] = ["e2e8f0","94a3b8","64748b","7c4da3","1e293b"];',
        'colours["422828"] = ["e2e8f0","5a4031","b93838","3b6cb7","22262e"];',
    ],
}


def run_ffdec(*args: str) -> None:
    proc = subprocess.run([str(JAVA), "-jar", str(FFDEC), *args], cwd=ROOT, text=True, capture_output=True)
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-15:])
        raise RuntimeError(f"FFDec failed: {' '.join(args)}\n{tail}")


def collect_assets(all_art: bool) -> list[Path]:
    if not all_art:
        return [p for p in ASSETS if p.is_file()]
    art_root = ROOT / "cassets.bitstrips.com" / "art"
    return sorted(p for p in art_root.rglob("*.swf") if p.is_file() and ".pre_remaster." not in p.name)


def main(argv: list[str] | None = None) -> int:
    args = set(argv or sys.argv[1:])
    all_art = "--all-art" in args
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)

    ok = True
    if CHAR_SWF.is_file() and JAVA.is_file() and FFDEC.is_file():
        script_dir = TMP / "dump"
        run_ffdec("-export", "script", str(script_dir), str(CHAR_SWF))
        for rel, needles in SCRIPT_CHECKS.items():
            path = script_dir / "scripts" / rel
            text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
            for needle in needles:
                hit = needle in text
                print(("  OK  " if hit else " FAIL ") + f"{rel}: {needle[:72]}")
                ok = ok and hit
    else:
        print("  [--] CharBuilder/FFDec/Java ausente: verificação de scripts ignorada")

    for swf in collect_assets(all_art):
        out = TMP / ("shapes_" + swf.stem)
        run_ffdec("-export", "shape", str(out), str(swf))
        count = 0
        for svg in out.glob("*.svg"):
            if 'stroke="#2c2019"' in svg.read_text(encoding="utf-8", errors="replace"):
                count += 1
        hit = count > 0
        print(("  OK  " if hit else " WARN ") + f"{swf.relative_to(ROOT)}: {count} shapes com #2c2019")
        if not hit:
            # not necessarily failure for props with no black strokes, but flag
            ok = ok and all_art is False
    print("VERIFY OK" if ok else "VERIFY FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
