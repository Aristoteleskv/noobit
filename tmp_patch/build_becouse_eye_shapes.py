#!/usr/bin/env python3
"""Generate refined Becouse-style eye shapes for head_new.swf (by CID).
Improves anatomy, gradients, highlights, contact shadows, and stroke variation.
"""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = json.loads((ROOT / "tmp_patch" / "head_shape_map.json").read_text(encoding="utf-8"))
ORIG = ROOT / "tmp_patch" / "head_orig_shapes"
OUT = ROOT / "tmp_patch" / "becouse_eye_shapes"
OUT.mkdir(parents=True, exist_ok=True)

def fmt(v):
    s=f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0','') else s

def eye_path(w,h,open_t):
    hw=w/2.0
    top=h*0.52*open_t
    bot=h*0.48*open_t
    # anatomical almond: upper lid flatter near center, lower rounder
    return (
        f"M{fmt(-hw)} 0 "
        f"C{fmt(-hw)} {fmt(-top*0.95)} {fmt(-hw*0.45)} {fmt(-top)} 0 {fmt(-top)} "
        f"C{fmt(hw*0.45)} {fmt(-top)} {fmt(hw)} {fmt(-top*0.95)} {fmt(hw)} 0 "
        f"C{fmt(hw)} {fmt(bot*0.92)} {fmt(hw*0.40)} {fmt(bot)} 0 {fmt(bot)} "
        f"C{fmt(-hw*0.40)} {fmt(bot)} {fmt(-hw)} {fmt(bot*0.92)} {fmt(-hw)} 0 Z"
    )

def upper_lid(w,h,open_t):
    hw=w/2.0; top=h*0.52*open_t
    return (f"M{fmt(-hw)} 0 C{fmt(-hw)} {fmt(-top*0.95)} {fmt(-hw*0.45)} {fmt(-top)} 0 {fmt(-top)} "
            f"C{fmt(hw*0.45)} {fmt(-top)} {fmt(hw)} {fmt(-top*0.95)} {fmt(hw)} 0")

def lower_lid(w,h,open_t):
    hw=w/2.0; bot=h*0.48*open_t
    return (f"M{fmt(-hw)} 0 C{fmt(-hw)} {fmt(bot*0.92)} {fmt(-hw*0.40)} {fmt(bot)} 0 {fmt(bot)} "
            f"C{fmt(hw*0.40)} {fmt(bot)} {fmt(hw)} {fmt(bot*0.92)} {fmt(hw)} 0")

def make_eye_svg(w_px,h_px,frame,cid,art):
    # frame-specific tuning (1 neutral,2 soft/happy,3 angry/narrow,4 sad/wide,5 closed)
    openness_map={1:1.00,2:0.84,3:0.56,4:1.04,5:0.14,45:0.32}
    look={1:(0.0,0.0),2:(0.0,-0.05),3:(0.04,0.02),4:(0.0,0.10),5:(0.0,0.0),45:(0.0,0.04)}
    open_t=openness_map.get(frame,1.0)
    lx,ly=look.get(frame,(0,0))

    cx,cy=w_px/2.0,h_px/2.0
    mx=max(0.6,w_px*0.05); my=max(0.5,h_px*0.08)
    ew=max(2.0,w_px-mx*2)
    eh_full=max(2.0,h_px-my*2)
    eh=max(0.8,eh_full*open_t)

    # iris/pupil
    iris_r=min(ew,eh_full)*0.30
    pupil_r=iris_r*0.52
    hl_r=max(0.35,iris_r*0.24)
    hl2_r=max(0.2,iris_r*0.12)
    max_off_x=max(0.0,(ew/2-iris_r)*0.55)
    max_off_y=max(0.0,(eh_full/2-iris_r)*0.45)
    ix=lx*max_off_x
    iy=ly*max_off_y

    stroke="#2c2019"
    stroke_w=max(0.45,min(w_px,h_px)*0.040)
    lash_w=stroke_w*0.95

    outline=eye_path(ew,eh,1.0)
    upper=upper_lid(ew,eh,1.0)
    lower=lower_lid(ew,eh,1.0)

    clip=f"clip{cid}f{frame}"
    sclera_grad=f"scl{cid}f{frame}"
    iris_grad=f"irg{cid}f{frame}"
    shadow_grad=f"sh{cid}f{frame}"

    parts=[]
    parts.append('<defs>')
    parts.append(f'  <clipPath id="{clip}"><path d="{outline}"/></clipPath>')
    parts.append(f'  <linearGradient id="{sclera_grad}" x1="0" y1="0" x2="0" y2="1">')
    parts.append('    <stop offset="0%" stop-color="#dfe6ee" stop-opacity="0.55"/>')
    parts.append('    <stop offset="35%" stop-color="#ffffff" stop-opacity="1"/>')
    parts.append('    <stop offset="100%" stop-color="#f6f3ef" stop-opacity="1"/>')
    parts.append('  </linearGradient>')
    parts.append(f'  <radialGradient id="{iris_grad}" cx="35%" cy="35%" r="75%">')
    parts.append('    <stop offset="0%" stop-color="#9a6a43"/>')
    parts.append('    <stop offset="65%" stop-color="#6f4a2d"/>')
    parts.append('    <stop offset="100%" stop-color="#3f2818"/>')
    parts.append('  </radialGradient>')
    parts.append(f'  <linearGradient id="{shadow_grad}" x1="0" y1="0" x2="0" y2="1">')
    parts.append('    <stop offset="0%" stop-color="#2c2019" stop-opacity="0.22"/>')
    parts.append('    <stop offset="100%" stop-color="#2c2019" stop-opacity="0"/>')
    parts.append('  </linearGradient>')
    parts.append('</defs>')

    parts.append(f'<g transform="translate({fmt(cx)},{fmt(cy)})">')
    parts.append(f'  <path d="{outline}" fill="url(#{sclera_grad})" stroke="none"/>')
    if open_t > 0.22:
        parts.append(f'  <g clip-path="url(#{clip})">')
        parts.append(f'    <ellipse cx="{fmt(-ew*0.28)}" cy="{fmt(-eh*0.05)}" rx="{fmt(ew*0.30)}" ry="{fmt(eh*0.55)}" fill="#b9c7d8" opacity="0.10"/>')
        parts.append(f'    <ellipse cx="{fmt(ew*0.28)}" cy="{fmt(-eh*0.05)}" rx="{fmt(ew*0.30)}" ry="{fmt(eh*0.55)}" fill="#b9c7d8" opacity="0.08"/>')
        parts.append(f'    <circle cx="{fmt(ix)}" cy="{fmt(iy)}" r="{fmt(iris_r)}" fill="url(#{iris_grad})"/>')
        parts.append(f'    <circle cx="{fmt(ix)}" cy="{fmt(iy)}" r="{fmt(iris_r)}" fill="none" stroke="#2c2019" stroke-opacity="0.25" stroke-width="{fmt(max(0.25,stroke_w*0.35))}"/>')
        parts.append(f'    <circle cx="{fmt(ix)}" cy="{fmt(iy)}" r="{fmt(pupil_r)}" fill="#1f1712"/>')
        parts.append(f'    <circle cx="{fmt(ix - iris_r*0.32)}" cy="{fmt(iy - iris_r*0.34)}" r="{fmt(hl_r)}" fill="#ffffff" opacity="0.95"/>')
        parts.append(f'    <circle cx="{fmt(ix + iris_r*0.18)}" cy="{fmt(iy - iris_r*0.05)}" r="{fmt(hl2_r)}" fill="#ffffff" opacity="0.75"/>')
        shadow_h = max(1.0, eh*0.55)
        parts.append(f'    <path d="M{fmt(-ew/2-1)} {fmt(-eh/2-1)} L{fmt(ew/2+1)} {fmt(-eh/2-1)} L{fmt(ew/2+1)} {fmt(-eh/2+shadow_h)} L{fmt(-ew/2-1)} {fmt(-eh/2+shadow_h)} Z" fill="url(#{shadow_grad})"/>')
        parts.append('  </g>')

    parts.append(f'  <path d="{outline}" fill="none" stroke="{stroke}" stroke-width="{fmt(stroke_w)}" stroke-linejoin="round" stroke-linecap="round"/>')
    parts.append(f'  <path d="{upper}" fill="none" stroke="{stroke}" stroke-width="{fmt(stroke_w*1.08)}" stroke-linecap="round"/>')
    parts.append(f'  <path d="{lower}" fill="none" stroke="{stroke}" stroke-opacity="0.85" stroke-width="{fmt(stroke_w*0.78)}" stroke-linecap="round"/>')

    if frame == 3:
        y = -eh*0.18
        parts.append(f'  <path d="M{fmt(-ew*0.35)} {fmt(y)} Q0 {fmt(y-eh*0.10)} {fmt(ew*0.28)} {fmt(y+eh*0.02)}" fill="none" stroke="{stroke}" stroke-width="{fmt(stroke_w*0.55)}" stroke-linecap="round"/>')
    elif frame == 2:
        parts.append(f'  <path d="M{fmt(-ew*0.28)} {fmt(eh*0.10)} Q0 {fmt(eh*0.22)} {fmt(ew*0.28)} {fmt(eh*0.10)}" fill="none" stroke="{stroke}" stroke-opacity="0.25" stroke-width="{fmt(stroke_w*0.45)}" stroke-linecap="round"/>')
    elif frame == 4:
        y = -eh*0.55
        parts.append(f'  <path d="M{fmt(-ew*0.30)} {fmt(y)} Q0 {fmt(y-eh*0.12)} {fmt(ew*0.30)} {fmt(y)}" fill="none" stroke="{stroke}" stroke-opacity="0.45" stroke-width="{fmt(stroke_w*0.5)}" stroke-linecap="round"/>')
    elif frame == 5:
        parts.append(f'  <path d="M{fmt(-ew*0.50)} 0 Q0 {fmt(eh*0.25)} {fmt(ew*0.50)} 0" fill="none" stroke="{stroke}" stroke-width="{fmt(stroke_w*1.0)}" stroke-linecap="round"/>')
        parts.append(f'  <path d="M{fmt(ew*0.35)} {fmt(-eh*0.02)} L{fmt(ew*0.46)} {fmt(-eh*0.18)}" fill="none" stroke="{stroke}" stroke-width="{fmt(lash_w*0.7)}" stroke-linecap="round"/>')

    parts.append('</g>')

    return ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:ffdec="https://www.free-decompiler.com/flash" ffdec:objectType="shape" width="{fmt(w_px)}px" height="{fmt(h_px)}px">\n'
            + '\n'.join(parts) + '\n</svg>\n')


def main():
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
                sp=ORIG/f"{cid}.svg"
                if not sp.exists():
                    print('WARN missing', cid); continue
                st=sp.read_text(encoding='utf-8',errors='ignore')
                wm=re.search(r'width="([0-9.]+)',st); hm=re.search(r'height="([0-9.]+)',st)
                if not wm or not hm:
                    print('WARN no size', cid); continue
                cid_info[cid]={'art':art,'frame':fi,'w':float(wm.group(1)),'h':float(hm.group(1))}
    # collision: frames 4 and 5 share same CID in originals -> use half-closed compromise
    for cid, fs in cid_frames.items():
        if cid in cid_info and fs == {4,5}:
            cid_info[cid]['frame'] = 45  # special compromise
    print('eye cids:', len(cid_info))
    for cid,info in sorted(cid_info.items()):
        (OUT/f"{cid}.svg").write_text(make_eye_svg(info['w'],info['h'],info['frame'],cid,info['art']), encoding='utf-8', newline='\n')
    print('written', len(cid_info))

if __name__=='__main__':
    main()
