from pathlib import Path
p = Path(r"C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets/enhance_avatar_shading.py")
t = p.read_text(encoding='utf-8')
old = """    if not inserts and not replaced:
        return None
    # apply replacements from end to start
    out = text
    for start, end, new_tag in reversed(replaced):
        out = out[:start] + new_tag + out[end:]
    # recompute positions against modified text by using original path d values
    for m in reversed(matches):
        attrs = dict(ATTR_RE.findall(m.group(1)))
        if not FILL_RE.match(attrs.get('fill', '')) or not attrs.get('d'):
            continue
        d = attrs['d']
        base = FILL_RE.match(attrs['fill']).group(1).lower()
        dark = shade(base, -0.16)
        light = shade(base, 0.14)
        snippet = (f'    <g transform="matrix(1,0,0,1,-0.5,-0.7)"><path d="{d}" fill="#{light}" stroke="none"/></g>\\n'
                   f'    <g transform="matrix(1,0,0,1,0.7,1.0)"><path d="{d}" fill="#{dark}" stroke="none"/></g>\\n')
        # find the already-updated path tag containing this d and insert before it
        idx = out.find(f'd="{d}"')
        if idx == -1:
            continue
        line_start = out.rfind('\\n', 0, idx) + 1
        out = out[:line_start] + snippet + out[line_start:]
        used -= 1
        if used <= 0:
            break
    return out"""
new = """    if not inserts and not replaced:
        return None
    # Apply stroke-width replacements from end to start.
    out = text
    for start, end, new_tag in reversed(replaced):
        out = out[:start] + new_tag + out[end:]
    # Insert shadow/highlight once per selected shape (recomputed positions).
    inserted = 0
    for m in reversed(matches):
        if inserted >= 2:
            break
        attrs = dict(ATTR_RE.findall(m.group(1)))
        fm = FILL_RE.match(attrs.get('fill', ''))
        d = attrs.get('d')
        if not fm or not d:
            continue
        base = fm.group(1).lower()
        dark = shade(base, -0.16)
        light = shade(base, 0.14)
        snippet = (f'    <g transform="matrix(1,0,0,1,-0.5,-0.7)"><path d="{d}" fill="#{light}" stroke="none"/></g>\\n'
                   f'    <g transform="matrix(1,0,0,1,0.7,1.0)"><path d="{d}" fill="#{dark}" stroke="none"/></g>\\n')
        idx = out.find(f'd=\"{d}\"')
        if idx == -1:
            continue
        line_start = out.rfind('\\n', 0, idx) + 1
        out = out[:line_start] + snippet + out[line_start:]
        inserted += 1
    return out"""
if old not in t:
    print('NOT FOUND')
    # debug
    import sys; sys.exit(1)
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('fixed')
