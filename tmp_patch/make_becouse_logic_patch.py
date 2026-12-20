from pathlib import Path
import re, shutil

root = Path(r"C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets")
src_dir = root / 'tmp_patch/becouse_as_patch/scripts'
out_dir = root / 'tmp_patch/becouse_logic_original_patch/scripts'
if out_dir.exists():
    shutil.rmtree(out_dir)

for p in src_dir.rglob('*.as'):
    rel = p.relative_to(src_dir)
    t = p.read_text(encoding='utf-8', errors='ignore')
    if rel.as_posix() == 'com/bitstrips/character/Head.as':
        t = re.sub(r'cld\.set_colour\("ffcc99",\s*[0-9]+\);', 'cld.set_colour("ffcc99",16173476);', t)
        t = re.sub(r'cld\.set_colour\("926715",\s*[0-9]+\);', 'cld.set_colour("926715",7160874);', t)
    dst = out_dir / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(t, encoding='utf-8', newline='\n')
    print('patched', rel.as_posix())

h = (out_dir / 'com/bitstrips/character/Head.as').read_text(encoding='utf-8')
print('skin ok', 'cld.set_colour("ffcc99",16173476);' in h)
print('hair ok', 'cld.set_colour("926715",7160874);' in h)
print('blink ok', '_becouse_tick_blink' in h)
print('ppdata', (out_dir/'com/bitstrips/character/PPData.as').exists())
