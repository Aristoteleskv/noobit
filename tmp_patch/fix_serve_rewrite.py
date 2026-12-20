from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
t = p.read_text(encoding='utf-8')

old = """    def do_GET(self):
        raw = urllib.parse.urlsplit(self.path)
        path = raw.path
        qs = raw.query
        # allow GET proxy for avatar thumb/status too
        if \"bitstrips_avatar.php\" in (path + '?' + qs).lower() and (\"action=thumb\" in (qs or '').lower() or \"action=load\" in (qs or '').lower() or \"action=status\" in (qs or '').lower()):
            prox = self._proxy_rede_social_auth(path, qs, b\"\")
            if prox is not None:
                status, payload, ctype, cookies = prox
                self._send(status, payload, ctype, [(\"Set-Cookie\", c) for c in cookies])
                return
        return super().do_GET()"""
new = r"""    def _rewrite_apache_path(self, path: str) -> str:
        # When SWF is built for Apache (/rede-social-dev/bitstrips/...), map to local serve.py root.
        p = path
        prefixes = ["/rede-social-dev/bitstrips/", "/bitstrips/"]
        for pref in prefixes:
            if p.lower().startswith(pref.lower()):
                p2 = "/" + p[len(pref):]
                return p2 if p2 != "/" else "/"
        return path

    def do_GET(self):
        raw = urllib.parse.urlsplit(self.path)
        path = raw.path
        qs = raw.query
        low = (path + '?' + qs).lower()
        # Proxy avatar/auth API calls (same-origin Apache paths) to XAMPP
        if "/rede-social-dev/api/bitstrips_" in low or ("/api/bitstrips_" in low and ("action=" in low)):
            prox = self._proxy_rede_social_auth(path, qs, b"")
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"GET {path}?{qs} -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
        # Rewrite Apache-style asset paths to local root
        rewritten = self._rewrite_apache_path(path)
        if rewritten != path:
            self.path = rewritten + (("?" + qs) if qs else "")
            log(f"GET {path} -> REWRITE {self.path}")
        return super().do_GET()"""
if old not in t:
    print('NOT FOUND')
    # debug
    idx=t.find('def do_GET')
    print(idx)
else:
    p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
    print('ok')
