from pathlib import Path, PurePosixPath
import re, json
from collections import Counter

def colors(p):
    t=Path(p).read_text(encoding='utf-8',errors='ignore')
    fills=re.findall(r'fill="(#[0-9a-fA-F]{6})"',t)
    return Counter(fills).most_common(10), len(t)

for name in [
 'tmp_patch/test_sprite_svg2/DefineSprite_1018_cranium_art9/1.svg',
 'tmp_patch/test_sprite_svg2/DefineSprite_1697_hair_front_art1/1.svg',
 'tmp_patch/test_sprite_svg2/DefineSprite_1954_mouth_art1/1.svg',
 'tmp_patch/test_sprite_svg2/DefineSprite_1188_eye_art1/1.svg',
]:
    c,n=colors(name)
    print(name.split('/')[-2], 'size',n)
    print(' ',c)
