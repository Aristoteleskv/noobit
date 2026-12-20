from pathlib import Path
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py')
t = p.read_text(encoding='utf-8')
old = '''        low = (path + '?' + qs).lower()
        # Best-effort local stubs (no real backend). Formats are guesses; goal is to not hang.
        if "email_check" in low:
            resp = b"0"
        elif any(k in low for k in ("get_friends", "get_chars", "get_stuff", "get_class_lib", "list")):
            resp = b"[]"
        elif any(k in low for k in ("get_bio", "get_user", "whoami")):
            resp = b"{}"
        elif any(k in low for k in ("save", "upload", "send_char", "send")):
            resp = b"1"
        else:
            resp = b"0"
        log(f"POST {path}?{qs} ({len(body)} bytes) -> 200 stub ({len(resp)} bytes)")
        self._send(200, resp, "text/plain; charset=utf-8")'''
new = '''        low = (path + '?' + qs).lower()
        # Best-effort local stubs (no real backend). Formats are guesses; goal is to not hang.
        # Proxy auth/register endpoints to local XAMPP rede-social-dev when available.
        if "bitstrips_auth" in low or "flapjacks/gateway.php" in low or any(k in low for k in ("login", "register", "signup", "username_check", "email_check")):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype = prox
                log(f"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype)
                return
        if "email_check" in low:
            resp = b"0"
        elif any(k in low for k in ("get_friends", "get_chars", "get_stuff", "get_class_lib", "list")):
            resp = b"[]"
        elif any(k in low for k in ("get_bio", "get_user", "whoami")):
            resp = b"{}"
        elif any(k in low for k in ("save", "upload", "send_char", "send")):
            resp = b"1"
        else:
            resp = b"0"
        log(f"POST {path}?{qs} ({len(body)} bytes) -> 200 stub ({len(resp)} bytes)")
        self._send(200, resp, "text/plain; charset=utf-8")'''
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
