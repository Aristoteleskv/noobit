from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
t = p.read_text(encoding='utf-8')

old = r"""        # Legacy patched SWF asset paths (zzzz.../art/...)
        # e.g. /zzzzzzzzzzzzzzzz/art/v1/lines.dat -> /cassets.bitstrips.com/art/v1/lines.dat
        low = p.lower()
        if "/art/" in low and (low.startswith("/zz") or "zzzz" in low):
            idx = low.find("/art/")
            p2 = "/cassets.bitstrips.com" + p[idx:]
            return p2
        return path"""
new = r"""        # Legacy patched SWF asset paths (zzzz.../art/... or zzzzz/<date>/...)
        low = p.lower()
        if low.startswith('/zz') or 'zzzz' in low:
            # /zzzzzzzzzzzzzzzz/art/v1/lines.dat -> /cassets.bitstrips.com/art/v1/lines.dat
            idx = low.find('/art/')
            if idx != -1:
                return '/cassets.bitstrips.com' + p[idx:]
            # /zzzzz/2009_10_12/body_art/points.dat -> /cassets.bitstrips.com/2009_10_12/body_art/points.dat
            import re as _re
            m = _re.match(r'^/z+(/.*)$', p, _re.IGNORECASE)
            if m:
                rest = m.group(1)
                return '/cassets.bitstrips.com' + rest
        return path"""
if old not in t:
    print('NOT FOUND')
    idx=t.find('Legacy patched SWF')
    print(idx)
else:
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
    print('ok')
