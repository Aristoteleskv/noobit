from pathlib import Path
import re
root = Path(r"C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets")
for name, src_dir in [('char','fix_head_export'), ('cb','fix_head_export_cb')]:
    src = root / f'tmp_patch/{src_dir}/scripts/com/bitstrips/character/Head.as'
    t = src.read_text(encoding='utf-8', errors='ignore')
    m = re.search(r'cld\.set_colour\("ffcc99",\s*([0-9]+)\);', t)
    print(name, 'skin', m.group(0) if m else None)
    if m and m.group(1) != '16173476':
        t = t[:m.start()] + 'cld.set_colour("ffcc99",16173476);' + t[m.end():]
    m = re.search(r'cld\.set_colour\("926715",\s*([0-9]+)\);', t)
    print(name, 'hair', m.group(0) if m else None)
    if m and m.group(1) != '7160874':
        t = t[:m.start()] + 'cld.set_colour("926715",7160874);' + t[m.end():]
    out = root / f'tmp_patch/fix_head_only_{name}/scripts/com/bitstrips/character/Head.as'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding='utf-8', newline='\n')
    print(' wrote', out)
