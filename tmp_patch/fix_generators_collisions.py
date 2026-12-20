from pathlib import Path

# Eye generator: handle frame 4/5 shared CIDs
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\build_becouse_eye_shapes.py')
t = p.read_text(encoding='utf-8')
old = """def main():
    cid_info={}
    for art, frames in MAP.items():
        if not art.startswith('eye_art'):
            continue
        for fi, frame_items in enumerate(frames, start=1):
            for item in frame_items:
                cid=item['cid']
                if cid in cid_info:
                    continue
                sp=ORIG/f\"{cid}.svg\"
                if not sp.exists():
                    print('WARN missing', cid); continue
                t=sp.read_text(encoding='utf-8',errors='ignore')
                wm=re.search(r'width=\"([0-9.]+)',t); hm=re.search(r'height=\"([0-9.]+)',t)
                if not wm or not hm:
                    print('WARN no size', cid); continue
                cid_info[cid]={'art':art,'frame':fi,'w':float(wm.group(1)),'h':float(hm.group(1))}
    print('eye cids:', len(cid_info))
    for cid,info in sorted(cid_info.items()):
        (OUT/f\"{cid}.svg\").write_text(make_eye_svg(info['w'],info['h'],info['frame'],cid,info['art']), encoding='utf-8', newline='\\n')
    print('written', len(cid_info))"""
new = """def main():
    cid_info={}
    cid_frames={}
    for art, frames in MAP.items():
        if not art.startswith('eye_art'):
            continue
        for fi, frame_items in enumerate(frames, start=1):
            for item in frame_items:
                cid=item['cid']
                cid_frames.setdefault(cid, set()).add(fi)
                if cid in cid_info:
                    continue
                sp=ORIG/f\"{cid}.svg\"
                if not sp.exists():
                    print('WARN missing', cid); continue
                st=sp.read_text(encoding='utf-8',errors='ignore')
                wm=re.search(r'width=\"([0-9.]+)',st); hm=re.search(r'height=\"([0-9.]+)',st)
                if not wm or not hm:
                    print('WARN no size', cid); continue
                cid_info[cid]={'art':art,'frame':fi,'w':float(wm.group(1)),'h':float(hm.group(1))}
    # collision: frames 4 and 5 share same CID in originals -> use half-closed compromise
    for cid, fs in cid_frames.items():
        if cid in cid_info and fs == {4,5}:
            cid_info[cid]['frame'] = 45  # special compromise
    print('eye cids:', len(cid_info))
    for cid,info in sorted(cid_info.items()):
        (OUT/f\"{cid}.svg\").write_text(make_eye_svg(info['w'],info['h'],info['frame'],cid,info['art']), encoding='utf-8', newline='\\n')
    print('written', len(cid_info))"""
assert old in t, 'eye old not found'
p.write_text(t.replace(old, new), encoding='utf-8')
print('eye ok')

# also add frame 45 handling in eye generator
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\build_becouse_eye_shapes.py')
t = p.read_text(encoding='utf-8')
old = """    openness_map={1:1.00,2:0.84,3:0.56,4:1.04,5:0.14}
    look={1:(0.0,0.0),2:(0.0,-0.05),3:(0.04,0.02),4:(0.0,0.10),5:(0.0,0.0)}"""
new = """    openness_map={1:1.00,2:0.84,3:0.56,4:1.04,5:0.14,45:0.32}
    look={1:(0.0,0.0),2:(0.0,-0.05),3:(0.04,0.02),4:(0.0,0.10),5:(0.0,0.0),45:(0.0,0.04)}"""
if old not in t:
    print('eye map not found')
else:
    p.write_text(t.replace(old,new), encoding='utf-8')
    print('eye map ok')

# Mouth generator: handle 15/16 shared cids
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\build_becouse_mouth_shapes.py')
t = p.read_text(encoding='utf-8')
old = """def main():
    cid_info = {}
    for art, frames in MAP.items():
        if not art.startswith('mouth_art'):
            continue
        for fi, frame_items in enumerate(frames, start=1):
            for item in frame_items:
                cid=item['cid']
                if cid in cid_info:
                    continue
                svg_path = ORIG / f\"{cid}.svg\"
                if not svg_path.exists():
                    print(f\"WARN missing {cid}\")
                    continue
                t=svg_path.read_text(encoding='utf-8',errors='ignore')
                wm=re.search(r'width=\"([0-9.]+)',t); hm=re.search(r'height=\"([0-9.]+)',t)
                if not wm or not hm:
                    print(f\"WARN no size {cid}\")
                    continue
                w=float(wm.group(1)); h=float(hm.group(1))
                cid_info[cid]={'art':art,'frame':fi,'name':item['name'],'w':w,'h':h}
    print(f\"mouth cids: {len(cid_info)}\")
    for cid,info in sorted(cid_info.items()):
        svg=make_shape_svg(info['w'],info['h'],info['name'],info['frame'],info['art'])
        (OUT/f\"{cid}.svg\").write_text(svg, encoding='utf-8', newline='\\n')
    print(f\"written {len(cid_info)} mouth svgs to {OUT}\")"""
new = """def main():
    cid_info = {}
    cid_frames = {}
    for art, frames in MAP.items():
        if not art.startswith('mouth_art'):
            continue
        for fi, frame_items in enumerate(frames, start=1):
            for item in frame_items:
                cid=item['cid']
                cid_frames.setdefault(cid,set()).add(fi)
                if cid in cid_info:
                    continue
                svg_path = ORIG / f\"{cid}.svg\"
                if not svg_path.exists():
                    print(f\"WARN missing {cid}\")
                    continue
                st=svg_path.read_text(encoding='utf-8',errors='ignore')
                wm=re.search(r'width=\"([0-9.]+)',st); hm=re.search(r'height=\"([0-9.]+)',st)
                if not wm or not hm:
                    print(f\"WARN no size {cid}\")
                    continue
                w=float(wm.group(1)); h=float(hm.group(1))
                cid_info[cid]={'art':art,'frame':fi,'name':item['name'],'w':w,'h':h}
    # collision: frames 15/16 share same CID -> pick 15 (more natural mid-open) for compromise
    for cid, fs in cid_frames.items():
        if cid in cid_info and fs == {15,16}:
            cid_info[cid]['frame'] = 15
    print(f\"mouth cids: {len(cid_info)}\")
    for cid,info in sorted(cid_info.items()):
        svg=make_shape_svg(info['w'],info['h'],info['name'],info['frame'],info['art'])
        (OUT/f\"{cid}.svg\").write_text(svg, encoding='utf-8', newline='\\n')
    print(f\"written {len(cid_info)} mouth svgs to {OUT}\")"""
if old not in t:
    print('mouth old not found')
else:
    p.write_text(t.replace(old, new), encoding='utf-8')
    print('mouth ok')
