#!/usr/bin/env python3
"""Rebuild Builds/ComicBuilder.swf from tmp_patch/comic_bridge_patch."""

from __future__ import annotations

import shutil
from pathlib import Path

from remaster_char_assets import FFDEC, JAVA, run_ffdec
from fix_comic_fonts import patch as patch_comic_fonts

ROOT = Path(__file__).resolve().parent
COMIC_PATCH = ROOT / "tmp_patch" / "comic_bridge_patch" / "scripts"
COMIC_SWF = ROOT / "Builds" / "ComicBuilder.swf"
BACKUP = COMIC_SWF.with_suffix(COMIC_SWF.suffix + ".pre_bridge.bak")
OUTPUT = COMIC_SWF.with_name("ComicBuilder.bridge.swf")


def main() -> int:
    if not JAVA.is_file() or not FFDEC.is_file():
        raise RuntimeError("Java/FFDec ausentes")
    if not COMIC_SWF.is_file():
        raise FileNotFoundError(COMIC_SWF)

    if not BACKUP.exists():
        shutil.copy2(COMIC_SWF, BACKUP)
    if OUTPUT.exists():
        OUTPUT.unlink()

    run_ffdec("-importScript", str(COMIC_SWF), str(OUTPUT), str(COMIC_PATCH))
    payload = OUTPUT.read_bytes()
    # Garante que referencias de fonte ausentes permaneçam corrigidas caso existam no bytecode.
    try:
        payload = patch_comic_fonts(payload)
    except RuntimeError:
        pass
    OUTPUT.write_bytes(payload)
    OUTPUT.replace(COMIC_SWF)
    print(f"[ok] {COMIC_SWF.relative_to(ROOT)}: ponte local atualizada")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
