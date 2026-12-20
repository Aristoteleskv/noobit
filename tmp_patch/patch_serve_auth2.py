from pathlib import Path
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py')
t = p.read_text(encoding='utf-8')

old = """def sha1(s: str) -> str:
    import hashlib
    return hashlib.sha1(s.encode("utf-8", errors="ignore")).hexdigest()"""
new = """def sha1(s: str) -> str:
    import hashlib
    return hashlib.sha1(s.encode("utf-8", errors="ignore")).hexdigest()


def _http_post(url: str, data: dict, timeout: float = 4.0):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode('utf-8'), method='POST')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    req.add_header('Origin', 'http://127.0.0.1:876')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            ctype = r.headers.get('Content-Type', 'application/json; charset=utf-8')
            return r.status, raw, ctype
    except urllib.error.HTTPError as e:
        try:
            raw = e.read()
        except Exception:
            raw = str(e).encode('utf-8', errors='ignore')
        ctype = e.headers.get('Content-Type', 'application/json; charset=utf-8') if e.headers else 'application/json; charset=utf-8'
        return e.code, raw, ctype
    except Exception:
        return None"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p.write_text(t.replace(old, new, 1), encoding='utf-8', newline='\n')
print('ok')
