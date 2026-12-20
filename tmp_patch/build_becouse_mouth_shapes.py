#!/usr/bin/env python3
"""
Generate refined Becouse-style mouth shapes for head_new.swf (by CID).
Improves anatomy, tonal variation, contact shadows, and stroke variation.
Preserves CIDs (filename=id) so no symbol/CHID references change.
"""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = json.loads((ROOT / 'tmp_patch/head_shape_map.json').read_text(encoding='utf-8'))
ORIG = ROOT / 'tmp_patch/head_orig_shapes'
OUT = ROOT / 'tmp_patch/becouse_mouth_shapes'
OUT.mkdir(parents=True, exist_ok=True)

def fmt(v):
    s=f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0','') else s

def frame_to_mels(frame):
    out=[]
    for me in range(1,5):
        for ls in range(0,6):
            raw=(me-1)*4+ls
            clamped=min(max(1,raw),16)
            if clamped==frame:
                out.append((me,ls))
    return out

def mouth_params(me, ls):
    if me == 1:
        smile, openv, w, roundness = 0.05, 0.0, 1.0, 0.55
    elif me == 2:
        smile, openv, w, roundness = 0.78, 0.16, 1.03, 0.65
    elif me == 3:
        smile, openv, w, roundness = -0.60, 0.05, 0.96, 0.50
    elif me == 4:
        smile, openv, w, roundness = -0.20, 0.10, 1.00, 0.45
    else:
        smile, openv, w, roundness = 0.0, 0.0, 1.0, 0.55
    ls_open = {0:0.0, 1:0.15, 2:0.35, 3:0.55, 4:0.78, 5:0.30}
    ls_smile_adj = {0:0.0, 1:0.0, 2:-0.05, 3:-0.10, 4:-0.05, 5:0.08}
    ls_w = {0:1.0, 1:1.0, 2:0.96, 3:0.92, 4:0.88, 5:1.04}
    openv = max(openv, ls_open.get(ls, 0.0))
    if me == 2 and ls in (2,3,4):
        openv = max(openv, ls_open[ls] + 0.10)
        smile = max(smile, 0.35)
    if me == 3:
        smile = min(smile, -0.28 - ls_open.get(ls,0.0)*0.18)
    smile += ls_smile_adj.get(ls,0.0)
    w *= ls_w.get(ls,1.0)
    smile = max(-1.0, min(1.0, smile))
    openv = max(0.0, min(1.0, openv))
    return smile, openv, w, roundness

def mouth_outer_path(w, h, smile, openv, roundness):
    cx, cy = w/2.0, h/2.0
    hw = w*0.48
    base_h = h*0.20
    open_h = h*0.40 * openv
    top_h = base_h + open_h*0.28
    bot_h = base_h + open_h*0.78
    corner_y = cy - smile * h * 0.18
    top_mid_y = cy - top_h - smile * h * 0.10
    bot_mid_y = cy + bot_h - smile * h * 0.14
    c = 0.45 + roundness*0.18
    return (
        f"M{fmt(cx-hw)},{fmt(corner_y)} "
        f"C{fmt(cx-hw*c)},{fmt(top_mid_y)} {fmt(cx+hw*c)},{fmt(top_mid_y)} {fmt(cx+hw)},{fmt(corner_y)} "
        f"C{fmt(cx+hw*c)},{fmt(bot_mid_y)} {fmt(cx-hw*c)},{fmt(bot_mid_y)} {fmt(cx-hw)},{fmt(corner_y)} Z"
    )

def mouth_inner_path(w, h, smile, openv):
    if openv < 0.05:
        return None
    cx, cy = w/2.0, h/2.0
    hw = w*0.36
    open_h = h*0.32 * openv
    top_h = open_h*0.34
    bot_h = open_h*0.72
    corner_y = cy - smile * h * 0.10 + h*0.02
    top_mid_y = cy - top_h - smile * h * 0.05
    bot_mid_y = cy + bot_h - smile * h * 0.10
    return (
        f"M{fmt(cx-hw)},{fmt(corner_y)} "
        f"C{fmt(cx-hw*0.45)},{fmt(top_mid_y)} {fmt(cx+hw*0.45)},{fmt(top_mid_y)} {fmt(cx+hw)},{fmt(corner_y)} "
        f"C{fmt(cx+hw*0.45)},{fmt(bot_mid_y)} {fmt(cx-hw*0.45)},{fmt(bot_mid_y)} {fmt(cx-hw)},{fmt(corner_y)} Z"
    )

def mouth_tongue_path(w, h, smile, openv):
    if openv < 0.22:
        return None
    cx, cy = w/2.0, h/2.0
    hw = w*0.24
    open_h = h*0.30 * openv
    bot_h = open_h*0.60
    top_y = cy + h*0.03 - smile*h*0.05
    bot_mid_y = cy + bot_h - smile*h*0.06
    return (
        f"M{fmt(cx-hw)},{fmt(top_y)} "
        f"C{fmt(cx-hw*0.4)},{fmt(bot_mid_y)} {fmt(cx+hw*0.4)},{fmt(bot_mid_y)} {fmt(cx+hw)},{fmt(top_y)} "
        f"C{fmt(cx+hw*0.3)},{fmt(top_y - h*0.06)} {fmt(cx-hw*0.3)},{fmt(top_y - h*0.06)} {fmt(cx-hw)},{fmt(top_y)} Z"
    )

def upper_teeth_path(w,h,smile,openv):
    if openv < 0.20:
        return None
    cx, cy = w/2.0, h/2.0
    hw = w*0.30
    th = h*0.16*min(1.0, openv+0.2)
    y = cy - smile*h*0.08 + h*0.01
    top = y - th*0.15
    bot = y + th
    return (
        f"M{fmt(cx-hw)},{fmt(y)} "
        f"C{fmt(cx-hw*0.4)},{fmt(top)} {fmt(cx+hw*0.4)},{fmt(top)} {fmt(cx+hw)},{fmt(y)} "
        f"L{fmt(cx+hw*0.92)},{fmt(bot)} Q{fmt(cx)},{fmt(bot+h*0.03)} {fmt(cx-hw*0.92)},{fmt(bot)} Z"
    )

def neutral_line_path(w,h,smile):
    cx, cy = w/2.0, h/2.0
    hw = w*0.46
    corner_y = cy - smile*h*0.12
    mid_y = cy - smile*h*0.20
    return (f"M{fmt(cx-hw)},{fmt(corner_y)} Q{fmt(cx)},{fmt(mid_y)} {fmt(cx+hw)},{fmt(corner_y)} "
            f"Q{fmt(cx)},{fmt(mid_y + h*0.08)} {fmt(cx-hw)},{fmt(corner_y)} Z")

def lip_highlight_path(w,h,smile):
    cx, cy = w/2.0, h/2.0
    hw = w*0.22
    y = cy + h*0.10 - smile*h*0.10
    return f"M{fmt(cx-hw)},{fmt(y)} Q{fmt(cx)},{fmt(y+h*0.08)} {fmt(cx+hw)},{fmt(y)} Q{fmt(cx)},{fmt(y+h*0.02)} {fmt(cx-hw)},{fmt(y)} Z"


def make_shape_svg(w, h, name, frame, art):
    mels = frame_to_mels(frame)
    me, ls = (mels[0] if mels else (1,0))
    smile, openv, ws, roundness = mouth_params(me, ls)

    fill = '#ffffff'
    path = ''
    extras = []
    stroke = 'none'
    stroke_w = max(0.35, min(w,h)*0.06)

    if name == 'c_000000':
        if openv < 0.05:
            path = neutral_line_path(w,h,smile)
            fill = '#2c2019'
        else:
            p = mouth_inner_path(w,h,smile,openv)
            path = p if p else neutral_line_path(w,h,smile)
            fill = '#2c2019'
    elif name == 'c_ff9866':
        p = mouth_tongue_path(w,h,smile,openv)
        if p is None:
            path = lip_highlight_path(w,h,smile)
            fill = '#ffffff'
        else:
            path = p
            fill = '#ffffff'
            cx,cy=w/2.0,h/2.0
            hw=w*0.20
            y = cy + h*0.04 - smile*h*0.05
            extras.append(f'<path d="M{fmt(cx-hw)},{fmt(y)} Q{fmt(cx)},{fmt(y+h*0.05)} {fmt(cx+hw)},{fmt(y)}" fill="none" stroke="#000000" stroke-opacity="0.12" stroke-width="{fmt(max(0.25,stroke_w*0.35))}" stroke-linecap="round"/>')
    else:
        if openv < 0.05:
            path = neutral_line_path(w,h,smile)
            fill = '#ffffff'
            stroke = '#2c2019'
            stroke_w = max(0.3, min(w,h)*0.05)
        else:
            path = mouth_outer_path(w,h,smile,openv,roundness)
            fill = '#ffffff'
            teeth = upper_teeth_path(w,h,smile,openv)
            if teeth:
                extras.append(f'<path d="{teeth}" fill="#f7f4ef" stroke="#d8d2ca" stroke-width="{fmt(max(0.2,stroke_w*0.25))}"/>')
            cx,cy=w/2.0,h/2.0
            hw=w*0.34
            uy = cy - smile*h*0.08 + h*0.02
            extras.append(f'<path d="M{fmt(cx-hw)},{fmt(uy)} Q{fmt(cx)},{fmt(uy-h*0.10)} {fmt(cx+hw)},{fmt(uy)}" fill="none" stroke="#2c2019" stroke-opacity="0.18" stroke-width="{fmt(max(0.25,stroke_w*0.35))}" stroke-linecap="round"/>')
            extras.append(f'<path d="{lip_highlight_path(w,h,smile)}" fill="#ffffff" fill-opacity="0.35" stroke="none"/>')
            stroke = '#2c2019'
            stroke_w = max(0.35, min(w,h)*0.055)

    if w < 2 or h < 2:
        path = f"M0,0 L{fmt(w)},0 L{fmt(w)},{fmt(h)} L0,{fmt(h)} Z"
        extras = []
        stroke = 'none'

    defs = []
    gid = f"mg{abs(hash((name,frame,art,w,h)))%1000000}"
    if name != 'c_000000' and openv >= 0.05:
        defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">')
        defs.append('  <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>')
        defs.append('  <stop offset="100%" stop-color="#efe7df" stop-opacity="1"/>')
        defs.append('</linearGradient>')
        fill_attr = f'fill="url(#{gid})"'
    else:
        fill_attr = f'fill="{fill}"'

    defs_block = ('  <defs>\n    ' + '\n    '.join(defs) + '\n  </defs>\n') if defs else ''
    extras_block = ('\n    ' + '\n    '.join(extras)) if extras else ''

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:ffdec="https://www.free-decompiler.com/flash" '
        f'ffdec:objectType="shape" width="{fmt(w)}px" height="{fmt(h)}px">\n'
        f'{defs_block}'
        f'  <g>\n'
        f'    <path d="{path}" {fill_attr} fill-rule="evenodd" stroke="{stroke}" stroke-width="{fmt(stroke_w)}" stroke-linejoin="round" stroke-linecap="round"/>{extras_block}\n'
        f'  </g>\n'
        f'</svg>\n'
    )


def main():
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
                svg_path = ORIG / f"{cid}.svg"
                if not svg_path.exists():
                    print(f"WARN missing {cid}")
                    continue
                st=svg_path.read_text(encoding='utf-8',errors='ignore')
                wm=re.search(r'width="([0-9.]+)',st); hm=re.search(r'height="([0-9.]+)',st)
                if not wm or not hm:
                    print(f"WARN no size {cid}")
                    continue
                w=float(wm.group(1)); h=float(hm.group(1))
                cid_info[cid]={'art':art,'frame':fi,'name':item['name'],'w':w,'h':h}
    # collision: frames 15/16 share same CID -> compromise on 15
    for cid, fs in cid_frames.items():
        if cid in cid_info and fs == {15,16}:
            cid_info[cid]['frame'] = 15
    print(f"mouth cids: {len(cid_info)}")
    for cid,info in sorted(cid_info.items()):
        svg=make_shape_svg(info['w'],info['h'],info['name'],info['frame'],info['art'])
        (OUT/f"{cid}.svg").write_text(svg, encoding='utf-8', newline='\n')
    print(f"written {len(cid_info)} mouth svgs to {OUT}")

if __name__=='__main__':
    main()
