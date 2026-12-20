from pathlib import Path
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py')
t = p.read_text(encoding='utf-8')

old = """    def do_POST(self):"""
new = r'''    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth calls to real rede-social-dev (XAMPP).
        bases = [
            "http://127.0.0.1/rede-social-dev/api/bitstrips_auth.php",
            "https://127.0.0.1/rede-social-dev/api/bitstrips_auth.php",
            "http://localhost/rede-social-dev/api/bitstrips_auth.php",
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
        data = urllib.parse.urlencode(form).encode("utf-8")
        # try https with no-verify context if needed
        ctx = None
        try:
            import ssl
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
        except Exception:
            ctx = None
        last_err = None
        for base in bases:
            url = base + "?action=" + urllib.parse.quote(action)
            req = urllib.request.Request(url, data=data, method="POST")
            req.add_header("Content-Type", "application/x-www-form-urlencoded")
            req.add_header("Origin", "http://127.0.0.1:876")
            try:
                with urllib.request.urlopen(req, timeout=5, context=ctx) as r:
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
                last_err = e
                continue
        if last_err:
            log(f"AUTH bridge unavailable: {last_err}")
        return None

    def do_POST(self):'''
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p.write_text(t.replace(old, new, 1), encoding='utf-8', newline='\n')
print('ok')
