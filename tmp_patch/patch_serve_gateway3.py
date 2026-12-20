from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
t = p.read_text(encoding='utf-8')
old = """    def do_POST(self):
        raw = urllib.parse.urlsplit(self.path)
        path = raw.path
        qs = raw.query
        low = (path + '?' + qs).lower()
        # Proxy avatar/auth API calls (same-origin Apache paths) to XAMPP
        if "/rede-social-dev/api/bitstrips_" in low or ("/api/bitstrips_" in low and ("action=" in low)):
            n = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(n) if n else b""
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"POST {path}?{qs} -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
        # Static-file only: real POST handlers don't exist on this local snapshot."""
if old not in t:
    print('NOT FOUND')
    # show
    i=t.find('def do_POST')
    print(t[i:i+500])
    raise SystemExit(1)
new = r"""    def do_POST(self):
        raw = urllib.parse.urlsplit(self.path)
        path = raw.path
        qs = raw.query
        low = (path + '?' + qs).lower()
        # Proxy avatar/auth API calls (same-origin Apache paths) to XAMPP
        if "/rede-social-dev/api/bitstrips_" in low or ("/api/bitstrips_" in low and ("action=" in low)):
            n = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(n) if n else b""
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"POST {path}?{qs} -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
        # Minimal AMF stub for legacy NetConnection gateway (serve.py can't execute PHP)
        if low.rstrip('?').endswith('/flapjacks/gateway.php') or low == '/flapjacks/gateway.php':
            n = int(self.headers.get("Content-Length", "0") or "0")
            if n: self.rfile.read(n)
            payload = base64.b64decode('AAAAAAABAAsvMS9vblJlc3VsdAAALzEAAAAEAQU=')
            log(f"POST {path} -> 200 amf-stub ({len(payload)} bytes)")
            self._send(200, payload, "application/x-amf")
            return
        # Static-file only: real POST handlers don't exist on this local snapshot."""
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
