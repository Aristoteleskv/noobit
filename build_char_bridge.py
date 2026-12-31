#!/usr/bin/env python3
"""Rebuild CharBuilder.swf with the rede-social-dev avatar bridge.

Combines:
  * tmp_patch/avatar_bridge_patch/scripts  (login/load/save avatar, auto-Advanced)
  * modern palettes from remaster_char_assets.AS3_CHANGES
  * local save fix: notify JS instead of navigating to a nonexistent page

The original SWF is preserved as Builds/CharBuilder.swf.pre_bridge.bak.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from remaster_char_assets import AS3_CHANGES, FFDEC, JAVA, run_ffdec

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "tmp_patch" / "avatar_bridge_patch" / "scripts"
ASSETS = ROOT / "tmp_patch" / "char_assets_patch" / "scripts"
WORK = ROOT / "tmp_patch" / "char_bridge_work" / "scripts"
CHAR_SWF = ROOT / "Builds" / "CharBuilder.swf"
BACKUP = CHAR_SWF.with_suffix(CHAR_SWF.suffix + ".pre_bridge.bak")
OUTPUT = CHAR_SWF.with_name("CharBuilder.bridge.swf")

SAVE_OLD = """         this.saved_id = param1;
         if(bb_type == 4)
"""
SAVE_NEW = """         this.saved_id = param1;
         // Local builder: report the save to JS instead of navigating to a page
         // that does not exist in this server (/user/, /character/<id>/).
         try { ExternalInterface.call("bitstrips_avatar_saved",param1); } catch(_saveNotify:*) { trace("avatar saved notify: " + _saveNotify); }
         if(bb_type == 4)
"""
SAVE_LOCAL = """            dispatchEvent(new Event("CLOSE_BUILDER"));
            return;
         }
         if(BSConstants.EDU)
"""
SAVE_LOCAL_NEW = """            dispatchEvent(new Event("CLOSE_BUILDER"));
            return;
         }
         if(remote.local)
         {
            return;
         }
         if(BSConstants.EDU)
"""


def build_scripts() -> None:
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(BRIDGE, WORK)

    # Bring over palette-only scripts that the bridge patch does not contain.
    for rel, old, new, _expected in AS3_CHANGES:
        bridge_override = BRIDGE / rel
        if bridge_override.is_file() and rel.endswith("ColourBoxes.as"):
            continue
        src = WORK / rel
        if not src.exists():
            candidate = ASSETS / rel
            if not candidate.is_file():
                raise FileNotFoundError(candidate)
            src.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(candidate, src)
        text = src.read_text(encoding="utf-8", errors="replace")
        if old in text:
            src.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
        elif new not in text:
            raise RuntimeError(f"{rel}: palette patch not found and target missing")

    body_builder = WORK / "com" / "bitstrips" / "character" / "BodyBuilder.as"
    text = body_builder.read_text(encoding="utf-8", errors="replace")
    if SAVE_OLD not in text:
        raise RuntimeError("BodyBuilder.as: save callback anchor not found")
    text = text.replace(SAVE_OLD, SAVE_NEW, 1)
    if SAVE_LOCAL not in text:
        raise RuntimeError("BodyBuilder.as: local redirect anchor not found")
    text = text.replace(SAVE_LOCAL, SAVE_LOCAL_NEW, 1)
    body_builder.write_text(text, encoding="utf-8", newline="\n")


def verify(payload: bytes) -> None:
    import zlib

    raw = zlib.decompress(payload[8:]) if payload[:3] == b"CWS" else payload
    text = raw.decode("latin-1", errors="ignore")
    for needle in (
        "LOCAL get_my_char",
        "LOCAL save_char_v2",
        "bitstrips_avatar_saved",
        "bitstrips_avatar.php",
        "brothers_loaded",
        "RS Easy: sex locked from profile",
    ):
        if needle not in text:
            raise RuntimeError(f"compiled SWF is missing {needle!r}")


def main() -> int:
    if not JAVA.is_file() or not FFDEC.is_file():
        print("Ferramentas ausentes: Java/FFDec", file="stderr")
        return 1
    if not CHAR_SWF.is_file():
        raise FileNotFoundError(CHAR_SWF)

    build_scripts()
    if not BACKUP.exists():
        shutil.copy2(CHAR_SWF, BACKUP)
    if OUTPUT.exists():
        OUTPUT.unlink()
    run_ffdec("-importScript", str(CHAR_SWF), str(OUTPUT), str(WORK))
    payload = OUTPUT.read_bytes()
    verify(payload)
    OUTPUT.replace(CHAR_SWF)
    print(f"[ok] {CHAR_SWF.relative_to(ROOT)}: ponte de avatar + paletas + save local")
    print(f"[ok] backup preservado: {BACKUP.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
