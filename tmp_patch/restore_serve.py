from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
p.write_text(r'''import http.server, socketserver, os, urllib.parse, urllib.request, urllib.error
from pathlib import Path

PORT = 876
ROOT = Path(__file__).resolve().parent
LOG = ROOT / "serve.log"

def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass
    print(msg, flush=True)

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()

    def _send(self, status, payload: bytes, ctype="application/octet-stream", extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        if extra_headers:
            for k,v in extra_headers:
                try: self.send_header(k,v)
                except Exception: pass
        self.end_headers()
        try:
            self.wfile.write(payload)
        except Exception:
            pass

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
            if v: form[k] = v[-1]
        try:
            bq = urllib.parse.parse_qs(body.decode("utf-8", errors="ignore"), keep_blank_values=True)
            for k, v in bq.items():
                if v: form[k] = v[-1]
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
        cookie = self.headers.get('Cookie')
        for base in bases:
            try:
                req = urllib.request.Request(base + "?" + urllib.parse.urlencode({"action": action, "format": "json"}), data=data, method="POST")
                req.add_header("Content-Type", "application/x-www-form-urlencoded")
                req.add_header("Accept", "application/json")
                if cookie:
                    req.add_header("Cookie", cookie)
                with urllib.request.urlopen(req, timeout=10) as r:
                    payload = r.read()
                    ctype = r.headers.get("Content-Type", "application/json; charset=utf-8")
                    cookies = []
                    try:
                        cookies = r.headers.get_all('Set-Cookie') or []
                    except Exception:
                        sc = r.headers.get('Set-Cookie')
                        if sc: cookies = [sc]
                    return (r.status or 200, payload, ctype, cookies)
            except Exception as e:
                log(f"AUTH proxy failed {base}: {e}")
        return None

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = b""
        if length > 0:
            try: body = self.rfile.read(length)
            except Exception: pass
        raw = urllib.parse.urlsplit(self.path)
        path, qs, low = raw.path, raw.query, (raw.path + "?" + raw.query).lower()
        # Proxy auth/avatar endpoints to local XAMPP rede-social-dev when available.
        if "bitstrips_auth" in low or "bitstrips_avatar" in low or "rede-social-dev/api/bitstrips_" in low or any(k in low for k in ("login", "register", "signup", "username_check", "email_check")):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
        # Stubs
        if "email_check" in low: resp = b"0"
        elif any(k in low for k in ("get_friends", "get_chars", "get_stuff", "get_class_lib", "list")): resp = b"[]"
        elif any(k in low for k in ("get_bio", "get_user", "whoami")): resp = b"{}"
        elif any(k in low for k in ("save", "upload", "send_char", "send")): resp = b"1"
        else: resp = b"0"
        log(f"POST {path}?{qs} ({len(body)} bytes) -> 200 stub ({len(resp)} bytes)")
        self._send(200, resp, "text/plain; charset=utf-8")

    def do_GET(self):
        raw = urllib.parse.urlsplit(self.path)
        path = raw.path
        qs = raw.query
        # allow GET proxy for avatar thumb/status too
        if "bitstrips_avatar.php" in (path + '?' + qs).lower() and ("action=thumb" in (qs or '').lower() or "action=load" in (qs or '').lower() or "action=status" in (qs or '').lower()):
            prox = self._proxy_rede_social_auth(path, qs, b"")
            if prox is not None:
                status, payload, ctype, cookies = prox
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
        return super().do_GET()

os.chdir(ROOT)
class ThreadingHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True

log(f"Serving Bitstrips local on http://127.0.0.1:{PORT}/ (root={ROOT})")
with ThreadingHTTPServer(("127.0.0.1", PORT), H) as httpd:
    httpd.serve_forever()
''', encoding='utf-8', newline='\n')
print('ok')
