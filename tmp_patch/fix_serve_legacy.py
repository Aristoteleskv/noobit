from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
t = p.read_text(encoding='utf-8')

old = r"""    def _rewrite_apache_path(self, path: str) -> str:
        # When SWF is built for Apache (/rede-social-dev/bitstrips/...), map to local serve.py root.
        p = path
        prefixes = ["/rede-social-dev/bitstrips/", "/bitstrips/"]
        for pref in prefixes:
            if p.lower().startswith(pref.lower()):
                p2 = "/" + p[len(pref):]
                return p2 if p2 != "/" else "/"
        return path"""
new = r"""    def _rewrite_apache_path(self, path: str) -> str:
        # When SWF is built for Apache (/rede-social-dev/bitstrips/...), map to local serve.py root.
        p = path
        prefixes = ["/rede-social-dev/bitstrips/", "/bitstrips/"]
        for pref in prefixes:
            if p.lower().startswith(pref.lower()):
                p2 = "/" + p[len(pref):]
                return p2 if p2 != "/" else "/"
        # Legacy patched SWF asset paths (zzzz.../art/...)
        # e.g. /zzzzzzzzzzzzzzzz/art/v1/lines.dat -> /cassets.bitstrips.com/art/v1/lines.dat
        low = p.lower()
        if "/art/" in low and (low.startswith("/zz") or "zzzz" in low):
            idx = low.find("/art/")
            p2 = "/cassets.bitstrips.com" + p[idx:]
            return p2
        return path"""
if old not in t:
    print('NOT FOUND')
else:
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
    print('ok')
