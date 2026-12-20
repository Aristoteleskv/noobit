#!/usr/bin/env python3
import os, re
from pathlib import Path

d = Path('tmp_patch/becouse_eye_import4')
files = sorted([f for f in os.listdir(d) if f.endswith('.svg')])[:3]
for f in files:
    text = Path(d/f).read_text(encoding='utf-8', errors='replace')
    m2 = re.search(r'ffdec:original-stroke-width=["\']([^"\']+)"', text)
    if m2:
        print(f + ': original stroke width = ' + m2.group(1))
    has_c = 'c_' in text
    print(f + ': has c_ = ' + str(has_c))
    if has_c:
        m = re.search(r'name=["\']([^"\']+)"', text)
        if m:
            print('    name attr: ' + m.group(1))
