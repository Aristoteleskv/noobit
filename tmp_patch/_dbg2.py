from pathlib import Path
p = Path('tmp_patch/avatar_bridge_patch/scripts/com/bitstrips/character/BodyBuilder.as')
t = p.read_text(encoding='utf-8', errors='ignore')
needles = [
    'body.cld.set_colour("ffcc99",int("0xf6c9a4"));',
    'body.cld.set_colour("ffcc99",int("0xffcc99"));',
]
for n in needles:
    print(n[:60], '=>', n in t)
for line in t.splitlines():
    if 'cld.set_colour("ffcc99"' in line:
        print('LINE:', line.strip()[:220])
