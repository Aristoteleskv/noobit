from pathlib import Path
p = Path('tmp_patch/becouse_logic_original_patch/scripts/com/bitstrips/character/BodyBuilder.as')
if p.exists():
    t=p.read_text(encoding='utf-8',errors='ignore')
    for line in t.splitlines():
        if 'cld.set_colour("ffcc99"' in line:
            print(line.strip()[:220])
else:
    print('no becouse bodybuilder')
p2=Path('tmp_patch/becouse_logic_original_patch/scripts/com/bitstrips/character/Head.as')
if p2.exists():
    t=p2.read_text(encoding='utf-8',errors='ignore')
    for n in ['cld.set_colour("ffcc99",16173476);','cld.set_colour("926715",7160874);']:
        print(n[:50], n in t)
else:
    print('no becouse head')
