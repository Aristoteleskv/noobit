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
        'colours["ffcc99"] = ["f3e1de","ffcc99","dcc29f","cc9667","895b3d"];',
        'colours["ffcc99"] = ["ffe1c4","f6c9a4","e4a77d","c68356","8d5524"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["926715"] = ["dfd1d0","ece7a2","926715","b6523a","3b302a"];',
        'colours["926715"] = ["d6a856","b97b3e","6d442a","3d271b","1c1c1c"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["4f453e"] = ["666666","84621a","5a3425","803928","4f453e"];',
        'colours["4f453e"] = ["d6a856","b97b3e","6d442a","3d271b","1c1c1c"];',
        1,
    ),
    (
        "com/bitstrips/ui/ColourBoxes.as",
        'colours["36a7e9"] = ["0099cc","339966","b07700","6c3f20","999999"];',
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
        "colours = [15983070,16764057,14467743,13407847,9001789];",
        "colours = [16769476,16173476,14985085,13009750,9262372];",
        1,
    ),
    (
        "com/bitstrips/builder/BodyBuilderWizard.as",
        'var _loc3_:uint = uint(int("0x" + "926715"));',
        'var _loc3_:uint = uint(int("0x6d442a"));',
        1,
    ),
    (
        "com/bitstrips/character/Head.as",
        'cld.set_colour("ffcc99",16764057);',
        'cld.set_colour("ffcc99",16173476);',
        2,
    ),
    (
        "com/bitstrips/character/Head.as",
        'cld.set_colour("926715",9594645);',
        'cld.set_colour("926715",7160874);',
        2,
    ),
    (
        "com/bitstrips/character/Body.as",
        'cld.set_colour("ffcc99",16764057);',
        'cld.set_colour("ffcc99",16173476);',
        1,
    ),
    (
        "com/bitstrips/character/BodyBuilder.as",
        'body.cld.set_colour("ffcc99",int("0xffcc99"));',
        'body.cld.set_colour("ffcc99",int("0xf6c9a4"));',
        1,
    ),
]

ASSET_SWFS = [
    ROOT / "cassets.bitstrips.com/art/v1/head_new.swf",
    ROOT / "cassets.bitstrips.com/art/v1/bare.swf",
    ROOT / "cassets.bitstrips.com/art/v2/pants05.swf",
    ROOT / "cassets.bitstrips.com/art/v2/shirt02.swf",
]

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


def remaster_asset(swf: Path) -> None:
    tag = swf.stem
    work = TMP / tag
    export_dir = work / "exported"
    import_dir = work / "imported"
    if work.exists():
        shutil.rmtree(work)
    export_dir.mkdir(parents=True)
    import_dir.mkdir(parents=True)

    run_ffdec("-export", "shape", str(export_dir), str(swf))
    changed = 0
    for svg in export_dir.glob("*.svg"):
        text = svg.read_text(encoding="utf-8", errors="replace")
        new = modernize_svg(text)
        if new is not None:
            (import_dir / svg.name).write_text(new, encoding="utf-8", newline="\n")
            changed += 1
    if changed == 0:
        print(f"[--] {swf.relative_to(ROOT)} sem traços pretos para remasterizar")
        return

    backup = swf.with_suffix(swf.suffix + ".pre_remaster.bak")
    if not backup.exists():
        shutil.copy2(swf, backup)
    out_tmp = swf.with_name(swf.stem + ".remaster.swf")
    run_ffdec("-importShapes", str(swf), str(out_tmp), str(import_dir))
    out_tmp.replace(swf)
    print(f"[ok] {swf.relative_to(ROOT)}: {changed} shapes com traço {INK}")


def main() -> int:
    if not JAVA.is_file() or not FFDEC.is_file():
        print("Ferramentas ausentes: Java/FFDec", file=sys.stderr)
        return 1
    patch_scripts()
    for swf in ASSET_SWFS:
        remaster_asset(swf)
    print("Remaster concluído. Backups *.pre_remaster.bak preservados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
