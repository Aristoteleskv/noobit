#!/usr/bin/env python3
"""Rebuild CharBuilder.swf with the rede-social-dev avatar bridge.

Combines:
  * tmp_patch/avatar_bridge_patch/scripts  (login/load/save avatar, auto-Advanced)
  * modern palettes from remaster_char_assets.AS3_CHANGES
  * local save fix: notify JS instead of navigating to a nonexistent page

The original SWF is preserved as Builds/CharBuilder.swf.pre_bridge.bak.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from remaster_char_assets import AS3_CHANGES, FFDEC, JAVA, run_ffdec

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "tmp_patch" / "avatar_bridge_patch" / "scripts"
ASSETS = ROOT / "tmp_patch" / "char_assets_patch" / "scripts"
WORK = ROOT / "tmp_patch" / "char_bridge_work" / "scripts"
CHAR_SWF = ROOT / "Builds" / "CharBuilder.swf"
BACKUP = CHAR_SWF.with_suffix(CHAR_SWF.suffix + ".pre_bridge.bak")
RELEASE_BACKUP = CHAR_SWF.with_suffix(CHAR_SWF.suffix + ".pre_release.bak")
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


def strip_trace_calls(text: str) -> str:
    """Remove chamadas trace(...) sem tocar em strings/comentarios nem na logica.

    Mantem a semantica do SWF (trace so escreve no log de depuracao) e reduz
    o constant pool do DoABC. Preserva linhas com codigo util na mesma linha.
    """
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c in ('"', "'"):
            quote = c
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == quote:
                    j += 1
                    break
                j += 1
            out.append(text[i:j])
            i = j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            j = n if j == -1 else j
            out.append(text[i:j])
            i = j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            j = n if j == -1 else j + 2
            out.append(text[i:j])
            i = j
            continue
        if (
            text.startswith("trace", i)
            and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] in "_.$"))
        ):
            k = i + 5
            while k < n and text[k] in " \t":
                k += 1
            if k < n and text[k] == "(":
                depth = 0
                p = k
                while p < n:
                    ch = text[p]
                    if ch in ('"', "'"):
                        quote = ch
                        p += 1
                        while p < n:
                            if text[p] == "\\":
                                p += 2
                                continue
                            if text[p] == quote:
                                p += 1
                                break
                            p += 1
                        continue
                    if ch == "/" and p + 1 < n and text[p + 1] == "/":
                        e = text.find("\n", p)
                        p = n if e == -1 else e
                        continue
                    if ch == "/" and p + 1 < n and text[p + 1] == "*":
                        e = text.find("*/", p + 2)
                        p = n if e == -1 else e + 2
                        continue
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                        if depth == 0:
                            p += 1
                            break
                    p += 1
                end = p
                while end < n and text[end] in " \t":
                    end += 1
                if end < n and text[end] == ";":
                    end += 1
                line_end = text.find("\n", end)
                line_end = n if line_end == -1 else line_end
                line_start = text.rfind("\n", 0, i) + 1
                if not text[end:line_end].strip():
                    end = line_end  # linha inteira era so o trace
                i = end
                continue
        out.append(c)
        i += 1
    return "".join(out)


DEBUG_CONSOLE_RE = re.compile(
    r'[ \t]*try\s*\{\s*ExternalInterface\.call\(\s*"console\.log".*?\);\s*\}\s*catch\(_dbgC:\*\)\s*\{\s*\}',
    re.DOTALL,
)


def strip_debug_console_calls(text: str) -> str:
    """Remover o bloco de diagnostico ExternalInterface.call("console.log", ...)."""
    return DEBUG_CONSOLE_RE.sub("", text)


def strip_dead_log_error_post(text: str) -> str:
    """Cortar o corpo morto apos `return;` em Remote.log_error_post."""
    marker = "public static function log_error_post("
    at = text.find(marker)
    if at == -1:
        return text
    brace = text.find("{", at)
    if brace == -1:
        return text
    ret = text.find("return;", brace)
    if ret == -1 or ret > text.find("public function get_image_signature", brace):
        return text
    depth = 0
    p = brace
    while p < len(text):
        if text[p] == "{":
            depth += 1
        elif text[p] == "}":
            depth -= 1
            if depth == 0:
                end_fn = p + 1
                break
        p += 1
    else:
        return text
    return text[: ret + len("return;")] + "\n       }" + text[end_fn:]


def build_scripts(strip_traces: bool = False) -> int:
    removed = 0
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

    if strip_traces:
        for src in sorted(WORK.rglob("*.as")):
            original = src.read_text(encoding="utf-8", errors="replace")
            cleaned = strip_trace_calls(original)
            cleaned = strip_debug_console_calls(cleaned)
            if src.name == "Remote.as":
                cleaned = strip_dead_log_error_post(cleaned)
            if cleaned != original:
                removed += original.count("trace(") - cleaned.count("trace(")
                src.write_text(cleaned, encoding="utf-8", newline="\n")
    return removed


def verify(payload: bytes, release: bool = False) -> None:
    import zlib

    raw = zlib.decompress(payload[8:]) if payload[:3] == b"CWS" else payload
    text = raw.decode("latin-1", errors="ignore")
    needles = [
        "bitstrips_avatar_saved",
        "bitstrips_avatar.php",
        "brothers_loaded",
        "get_my_char",
        "save_char_v2",
    ]
    if not release:
        needles += [
            "LOCAL get_my_char",
            "LOCAL save_char_v2",
            "RS Easy: sex locked from profile",
        ]
    for needle in needles:
        if needle not in text:
            raise RuntimeError(f"compiled SWF is missing {needle!r}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    release = "--release" in args
    if args and args != ["--release"]:
        print("Uso: build_char_bridge.py [--release]", file="stderr")
        return 2
    if not JAVA.is_file() or not FFDEC.is_file():
        print("Ferramentas ausentes: Java/FFDec", file="stderr")
        return 1
    if not CHAR_SWF.is_file():
        raise FileNotFoundError(CHAR_SWF)

    removed = build_scripts(strip_traces=release)
    if release:
        if not RELEASE_BACKUP.exists():
            shutil.copy2(CHAR_SWF, RELEASE_BACKUP)
    elif not BACKUP.exists():
        shutil.copy2(CHAR_SWF, BACKUP)
    for tmp in (OUTPUT, OUTPUT.with_name("CharBuilder.clean.swf"), OUTPUT.with_name("CharBuilder.lzma.swf")):
        if tmp.exists():
            tmp.unlink()
    run_ffdec("-importScript", str(CHAR_SWF), str(OUTPUT), str(WORK))
    if release:
        clean = OUTPUT.with_name("CharBuilder.clean.swf")
        lzma_swf = OUTPUT.with_name("CharBuilder.lzma.swf")
        # -abcclean remove o constant pool orfao (strings de trace, metodos mortos)
        # e -compress lzma (ZWS, SWF v9) e suportado pelo Ruffle.
        run_ffdec("-abcclean", str(OUTPUT), str(clean))
        verify(clean.read_bytes(), release=True)
        run_ffdec("-compress", "lzma", str(clean), str(lzma_swf))
        payload = lzma_swf.read_bytes()
        if payload[:3] != b"ZWS":
            raise RuntimeError("compressao LZMA nao produziu um SWF ZWS")
        lzma_swf.replace(CHAR_SWF)
        clean.unlink(missing_ok=True)
        OUTPUT.unlink(missing_ok=True)
        print(f"[ok] {CHAR_SWF.relative_to(ROOT)}: build release ({removed} traces, ZWS/LZMA, {len(payload)} B)")
        print(f"[ok] backup preservado: {RELEASE_BACKUP.relative_to(ROOT)}")
    else:
        payload = OUTPUT.read_bytes()
        verify(payload, release=False)
        OUTPUT.replace(CHAR_SWF)
        print(f"[ok] {CHAR_SWF.relative_to(ROOT)}: ponte de avatar + paletas + save local")
        print(f"[ok] backup preservado: {BACKUP.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
