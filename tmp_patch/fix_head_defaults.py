from pathlib import Path
import re
root = Path(r"C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets")
for name in ['fix_head_only_char', 'fix_head_only_cb']:
    p = root / f'tmp_patch/{name}/scripts/com/bitstrips/character/Head.as'
    t = p.read_text(encoding='utf-8', errors='ignore')
    t2 = re.sub(r'cld\.set_colour\("ffcc99",\s*[0-9]+\);', 'cld.set_colour("ffcc99",16173476);', t)
    t2 = re.sub(r'cld\.set_colour\("926715",\s*[0-9]+\);', 'cld.set_colour("926715",7160874);', t2)
    p.write_text(t2, encoding='utf-8', newline='\n')
    print(name, '16764057' in t2, '9594645' in t2, '16173476' in t2, '7160874' in t2)
