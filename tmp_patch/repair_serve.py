from pathlib import Path
p = Path('serve.py')
t = p.read_text(encoding='utf-8')
if 'def _proxy_rede_social_auth' in t:
    print('already exists')
    raise SystemExit(0)

proxy = r'''
    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth/avatar calls to real rede-social-dev (XAMPP Apache 8081).
        target = 'bitstrips_avatar.php' if 'bitstrips_avatar' in (path or '').lower() else 'bitstrips_auth.php'
        bases = [
            f"http://127.0.0.1:8081/rede-social-dev/api/{target}",
            f"http://localhost:8081/rede-social-dev/api/{target}",
        ]
        q = urllib.parse.parse_qs(qs, keep_blank_values=True)
        form = {}
        for k, v in q.items():
            if v:
                form[k] = v[-1]
        try:
            bq = urllib.parse.parse_qs(body.decode("utf-8", errors="ignore"), keep_blank_values=True)
            for k, v in bq.items():
                if v:
                    form[k] = v[-1]
        except Exception:
            pass
        low = (path + "?" + qs).lower()
        action = (form.get("action") or "").strip().lower()
        if not action:
            if "username_check" in low: action = "username_check"
            elif "email_check" in low: action = "email_check"
            elif "register" in low or "new_user" in low or "signup" in low: action = "register"
            elif "login" in low: action = "login"
            elif "status" in low or "whoami" in low: action = "status"
            elif "save" in low: action = "save"
            elif "load" in low or "get" in low: action = "load"
        form["action"] = action
        form.setdefault("format", "json")
        data = urllib.parse.urlencode(form).encode("utf-8")
        # forward cookies from client to PHP session
        cookie = self.headers.get('Cookie')
        for base in bases:
            try:
                req = urllib.request.Request(base + "?" + urllib.parse.urlencode({"action": action, "format": "json"}), data=data, method="POST")
                req.add_header("Content-Type", "application/x-www-form-urlencoded")
                req.add_header("Accept", "application/json")
                if cookie:
                    req.add_header("Cookie", cookie)
                with urllib.request.urlopen(req, timeout=8) as r:
                    payload = r.read()
                    ctype = r.headers.get("Content-Type", "application/json; charset=utf-8")
                    cookies = []
                    try:
                        # Python 3: get_all
                        cookies = r.headers.get_all('Set-Cookie') or []
                    except Exception:
                        sc = r.headers.get('Set-Cookie')
                        if sc: cookies = [sc]
                    return (r.status or 200, payload, ctype, cookies)
            except Exception as e:
                log(f"AUTH proxy failed {base}: {e}")
        return None
'''
# insert before do_POST
marker = "    def do_POST(self):"
assert marker in t, 'do_POST not found'
t = t.replace(marker, proxy + marker, 1)
# also fix the call site
old = """        # Proxy auth/register endpoints to local XAMPP rede-social-dev when available.
        if \"bitstrips_auth\" in low or any(k in low for k in (\"login\", \"register\", \"signup\", \"username_check\", \"email_check\")):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f\"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)\")
                self._send(status, payload, ctype, [(\"Set-Cookie\", c) for c in cookies])
                return"""
new = """        # Proxy auth/avatar endpoints to local XAMPP rede-social-dev when available.
        if \"bitstrips_auth\" in low or \"bitstrips_avatar\" in low or \"rede-social-dev/api/bitstrips_\" in low or any(k in low for k in (\"login\", \"register\", \"signup\", \"username_check\", \"email_check\")):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f\"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)\")
                self._send(status, payload, ctype, [(\"Set-Cookie\", c) for c in cookies])
                return"""
if old in t:
    t = t.replace(old, new)
    print('callsite patched')
else:
    print('callsite not found (may be ok)')
p.write_text(t, encoding='utf-8', newline='\n')
print('serve.py repaired')
