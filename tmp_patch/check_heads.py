from pathlib import Path
root = Path(r"C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets")
paths = [
    root/'tmp_patch/noop_auth_patch/scripts/com/bitstrips/character/Head.as',
    root/'tmp_patch/becouse_as_patch/scripts/com/bitstrips/character/Head.as',
    root/'tmp_patch/char_assets_patch/scripts/com/bitstrips/character/Head.as',
    root/'tmp_patch/fix_head_export/scripts/com/bitstrips/character/Head.as',
]
needles = ['16173476','7160874','9262372','f6c9a4','BECOUSE','_blink_timer','mouth_scale_x']
for p in paths:
    print('---', p.relative_to(root), p.exists())
    if not p.exists():
        continue
    t=p.read_text(encoding='utf-8',errors='ignore')
    for n in needles:
        found = n in t
        if found:
            for i,line in enumerate(t.splitlines(),1):
                if n in line:
                    print('  ',n,'@',i,':',line.strip()[:180])
                    break
        else:
            print('  ',n,'MISSING')
