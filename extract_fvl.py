#!/usr/bin/env python3
"""Extrai os valores fvl (frame/level/visible) de PieceData.as para rotacao 0."""
import re
from pathlib import Path

p = Path(__file__).parent / "Character Builder" / "scripts" / "com" / "bitstrips" / "character" / "PieceData.as"
s = p.read_text(encoding="utf-8", errors="replace")

# fvl vem depois de "public static const fvl"
idx = s.find("public static const fvl")
if idx < 0:
    raise SystemExit("fvl nao encontrado")
s = s[idx:]

# Cada peca: "nome":[{ ... },{...},...]
pat = re.compile(r'"([A-Za-z0-9_]+)"\s*:\s*\[\s*\{([^{}]*)\}', re.S)
out = {}
for m in pat.finditer(s):
    name, body = m.group(1), m.group(2)
    l = re.search(r'"l"\s*:\s*(-?\d+)', body)
    f = re.search(r'"f"\s*:\s*(-?\d+)', body)
    v = re.search(r'"v"\s*:\s*(-?\d+)', body)
    if l and name not in out:
        out[name] = (int(l.group(1)), int(f.group(1)) if f else 1, int(v.group(1)) if v else 1)

for name, (l, f, v) in sorted(out.items(), key=lambda x: x[1][0]):
    print(f"{l:3d} {name:18s} f={f} v={v}")
