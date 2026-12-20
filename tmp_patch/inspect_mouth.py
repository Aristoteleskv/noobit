#!/usr/bin/env python3
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
m = json.loads((ROOT/'tmp_patch/head_shape_map.json').read_text())
d = ROOT/'tmp_patch/head_orig_shapes'
for art in ['mouth_art1','mouth_art2','mouth_art3','mouth_art4','mouth_art5','mouth_art6']:
    print('==', art)
    for fi,fr in enumerate(m[art], start=1):
        items=[]
        for s in fr:
            t=(d/(str(s['cid'])+'.svg')).read_text(encoding='utf-8',errors='ignore')
            wm=re.search(r'width="([0-9.]+)',t); hm=re.search(r'height="([0-9.]+)',t)
            fm=re.search(r'fill="([^"]+)"',t)
            items.append({'cid':s['cid'],'name':s['name'],'fill':fm.group(1) if fm else '?','w':wm.group(1) if wm else '?','h':hm.group(1) if hm else '?'})
        print(' f',fi, items)
