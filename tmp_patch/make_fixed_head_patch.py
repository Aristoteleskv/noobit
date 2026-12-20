from pathlib import Path
import re
root = Path(r"C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets")
src = root/'tmp_patch/becouse_as_patch/scripts/com/bitstrips/character/Head.as'
t = src.read_text(encoding='utf-8', errors='ignore')
# skin default
old = '         cld.set_colour("ffcc99",16764057);'
new = '         cld.set_colour("ffcc99",16173476);'
if old in t:
    t = t.replace(old, new, 1)
    print('skin fixed')
else:
    print('skin pattern not found')
# hair default
m = re.search(r'cld\.set_colour\("926715",\s*([0-9]+)\);', t)
print('hair found:', m.group(0) if m else None)
if m and m.group(1) != '7160874':
    t = t[:m.start()] + 'cld.set_colour("926715",7160874);' + t[m.end():]
    print('hair fixed')
out = root/'tmp_patch/fix_head_patch/scripts/com/bitstrips/character/Head.as'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(t, encoding='utf-8', newline='\n')
print('wrote', out)
for needle in ['16173476','7160874','BECOUSE','_blink_timer','mouth_scale_x']:
    print(needle, needle in t)
