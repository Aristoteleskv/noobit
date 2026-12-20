from pathlib import Path
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py')
t = p.read_text(encoding='utf-8')

old = '''    def _send(self, code, data=b"", content_type="application/octet-stream"):
        if isinstance(data, str):
            data = data.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass'''

new = r'''    def _send(self, code, data=b"", content_type="application/octet-stream"):
        if isinstance(data, str):
            data = data.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth calls to real rede-social-dev (XAMPP Apache on 127.0.0.1).
        base = "http://127.0.0.1/rede-social-dev/api/bitstrips_auth.php"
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
            if "username_check" in low:
                action = "username_check"
            elif "email_check" in low:
                action = "email_check"
            elif "register" in low or "signup" in low or "new_user" in low:
                action = "register"
            elif "login" in low or "auth" in low:
                action = "login"
            else:
                action = "status"
            form["action"] = action
        if "username" not in form:
            for k in ("user", "name", "login", "identificador"):
                if form.get(k):
                    form["username"] = form[k]
                    break
        if "email" not in form and form.get("mail"):
            form["email"] = form["mail"]
        if "password" not in form:
            for k in ("senha", "pass", "pwd"):
                if form.get(k):
                    form["password"] = form[k]
                    break
        url = base + "?action=" + urllib.parse.quote(action)
        req = urllib.request.Request(url, data=urllib.parse.urlencode(form).encode("utf-8"), method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        req.add_header("Origin", "http://127.0.0.1:876")
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                raw = r.read()
                ctype = r.headers.get("Content-Type", "application/json; charset=utf-8")
                return r.status, raw, ctype
        except urllib.error.HTTPError as e:
            try:
                raw = e.read()
            except Exception:
                raw = str(e).encode("utf-8", errors="ignore")
            ctype = e.headers.get("Content-Type", "application/json; charset=utf-8") if e.headers else "application/json; charset=utf-8"
            return e.code, raw, ctype
        except Exception as e:
            log(f"AUTH bridge unavailable: {e}")
            return None'''
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p.write_text(t.replace(old, new, 1), encoding='utf-8', newline='\n')
print('ok')
