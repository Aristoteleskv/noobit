from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
t = p.read_text(encoding='utf-8')
old = """        # Proxy auth/avatar endpoints to local XAMPP rede-social-dev when available.
        if "/rede-social-dev/api/bitstrips_" in low or "/api/bitstrips_" in low or "bitstrips_auth" in low or "bitstrips_avatar" in low or any(k in low for k in ("login", "register", "signup", "username_check", "email_check")):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """        # Minimal AMF stub for legacy NetConnection gateway (serve.py can't execute PHP)
        if low.rstrip('?').endswith('/flapjacks/gateway.php') or low == '/flapjacks/gateway.php':
            payload = base64.b64decode('AAAAAAABAAsvMS9vblJlc3VsdAAALzEAAAAEAQU=')
            log(f"POST {path} -> 200 amf-stub ({len(payload)} bytes)")
            self._send(200, payload, "application/x-amf")
            return
        # Proxy auth/avatar endpoints to local XAMPP rede-social-dev when available.
        if "/rede-social-dev/api/bitstrips_" in low or "/api/bitstrips_" in low or "bitstrips_auth" in low or "bitstrips_avatar" in low or any(k in low for k in ("login", "register", "signup", "username_check", "email_check")):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return"""
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
