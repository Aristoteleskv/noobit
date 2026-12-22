#!/usr/bin/env python3
"""Corrige referencias a classes de fonte inexistentes no ComicBuilder.swf.

O ComicBuilder compilado localmente tem em BitStrips.as:
    public var fonti:Class  = BitStrips_fonti;
    public var fontbi:Class = BitStrips_fontbi;
mas o SWF nao define essas classes (so BitStrips_font, _fontb, _fontvb, _BS_fr).
No arranque, o AVM2 lanca `ReferenceError: Error #1065: Variable
BitStrips_fonti is not defined` e o builder fica em branco, sem pedir assets.

As variaveis nao sao usadas em nenhum script, por isso basta apontar cada
referencia para uma classe existente de mesmo tamanho (o pool de strings ABC
nao muda de tamanho):
    BitStrips_fonti  (15) -> BitStrips_fontb  (15)
    BitStrips_fontbi (16) -> BitStrips_fontvb (16)

Uso:
    python fix_comic_fonts.py            # gera Builds/ComicBuilder.fontfix.swf
    python fix_comic_fonts.py --apply    # aplica em Builds/ComicBuilder.swf (.bak)
"""

from __future__ import annotations

import argparse
import shutil
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SWF = ROOT / "Builds" / "ComicBuilder.swf"
OUTPUT = SWF.with_name("ComicBuilder.fontfix.swf")
BACKUP = SWF.with_suffix(SWF.suffix + ".pre_fontfix.bak")

# (referencia quebrada, classe existente com o mesmo comprimento)
FIXES = (
    (b"BitStrips_fonti", b"BitStrips_fontb"),
    (b"BitStrips_fontbi", b"BitStrips_fontvb"),
)


def patch(payload: bytes) -> bytes:
    if payload[:3] not in (b"CWS", b"FWS"):
        raise RuntimeError("cabecalho SWF invalido")
    compressed = payload[:3] == b"CWS"
    raw = zlib.decompress(payload[8:]) if compressed else payload

    for old, new in FIXES:
        count = raw.count(old)
        if count != 1:
            raise RuntimeError(f"{old.decode()}: esperava 1 ocorrencia, encontrei {count}")
        if len(old) != len(new):
            raise RuntimeError(f"{old.decode()} -> {new.decode()}: tamanhos diferentes")
        raw = raw.replace(old, new)

    if compressed:
        # CWS: assinatura + versao + tamanho nao comprimido + corpo zlib.
        return payload[:8] + zlib.compress(raw, 9)
    return raw


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="substitui o SWF original")
    args = ap.parse_args()

    source = SWF.read_bytes()
    fixed = patch(source)

    if not args.apply:
        OUTPUT.write_bytes(fixed)
        print(f"[ok] candidato escrito: {OUTPUT.relative_to(ROOT)}")
        return 0

    if not BACKUP.exists():
        shutil.copy2(SWF, BACKUP)
    OUTPUT.write_bytes(fixed)
    OUTPUT.replace(SWF)
    print(f"[ok] {SWF.relative_to(ROOT)} corrigido")
    print(f"[ok] backup: {BACKUP.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
