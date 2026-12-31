import base64
import gzip
import http.server
import json
import mimetypes
import re
import socketserver
import os
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

PORT = int(os.environ.get("BITSTRIPS_PORT", "876"))
ROOT = Path(__file__).resolve().parent
LOG = ROOT / "serve.log"
LOG_MAX_BYTES = 1_000_000
FAVICON = ROOT / "favicon.svg"

# Resposta AMF minima para o gateway legado do NetConnection.
AMF_OK = base64.b64decode("AAAAAAABAAsvMS9vblJlc3VsdAAALzEAAAAEAQU=")

# Backend de autenticacao: configuravel por ambiente (XAMPP e o default local).
AUTH_BASES = [b.strip().rstrip("/") for b in os.environ.get(
    "BITSTRIPS_AUTH_BACKEND",
    "http://127.0.0.1:8081/rede-social-dev/api,http://localhost:8081/rede-social-dev/api",
).split(",") if b.strip()]
AUTH_UNAVAILABLE_LOGGED = set()


def _response_cookies(headers):
    try:
        return list(headers.get_all("Set-Cookie") or [])
    except Exception:
        sc = headers.get("Set-Cookie") if headers else None
        return [sc] if sc else []


def _proxy_result(response, default_status=200):
    payload = response.read().lstrip(b"\xef\xbb\xbf")
    return (
        getattr(response, "status", None) or default_status,
        payload,
        response.headers.get("Content-Type", "application/json; charset=utf-8"),
        _response_cookies(response.headers),
    )


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _dev_quick_login(uid: int):
    """Abre sessao PHP no backend local via quick-login dev (loopback + CSRF).

    So aceita backends em loopback, para nao expor login sem senha fora da maquina.
    Devolve (status, payload, content-type, Set-Cookie) para o browser partilhar
    a sessao entre a porta do launcher e o Apache (:8081).
    """
    if os.environ.get("BITSTRIPS_DEV_SESSION", "1").strip().lower() in ("0", "false", "off"):
        return 403, b'{"ok":false,"error":"dev_session_disabled"}', "application/json; charset=utf-8", []
    if uid <= 0:
        return 400, b'{"ok":false,"error":"missing_user_id"}', "application/json; charset=utf-8", []
    opener = urllib.request.build_opener(_NoRedirect())
    for base in AUTH_BASES:
        try:
            u = urllib.parse.urlsplit(base)
            if u.scheme not in ("http", "https") or u.hostname not in ("127.0.0.1", "localhost", "::1"):
                continue
            origin = f"{u.scheme}://{u.netloc}"
            app_base = base[:-4] if base.endswith("/api") else base
            login_url = app_base + "/login.php"
            try:
                with opener.open(urllib.request.Request(login_url, headers={"Accept": "text/html"}), timeout=5) as r:
                    html = r.read().decode("utf-8", "replace")
                    get_cookies = _response_cookies(r.headers)
            except urllib.error.HTTPError as he:
                html = he.read().decode("utf-8", "replace")
                get_cookies = _response_cookies(he.headers)
            m = re.search(r'name=["\']csrf_token["\']\s+value=["\']([^"\']+)["\']', html)
            if not m:
                continue
            cookie_hdr = "; ".join(c.split(";", 1)[0] for c in get_cookies)
            data = urllib.parse.urlencode({"quick_uid": str(uid), "csrf_token": m.group(1)}).encode("utf-8")
            req = urllib.request.Request(login_url, data=data, method="POST", headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "X-Requested-With": "XMLHttpRequest",
                "Origin": origin,
                "Referer": login_url,
                "Cookie": cookie_hdr,
            })
            try:
                with opener.open(req, timeout=5) as r2:
                    post_cookies = _response_cookies(r2.headers)
            except urllib.error.HTTPError as he:
                if he.code not in (302, 303):
                    continue
                post_cookies = _response_cookies(he.headers)
            cookies = post_cookies or get_cookies
            check_cookie = "; ".join(c.split(";", 1)[0] for c in cookies)
            st_req = urllib.request.Request(
                base + "/bitstrips_auth.php?action=status&format=json",
                headers={"Cookie": check_cookie},
            )
            with opener.open(st_req, timeout=5) as rs:
                j = json.loads(rs.read().decode("utf-8", "replace"))
            if j.get("logged") and int(j.get("user_id") or 0) == uid:
                payload = json.dumps({"ok": True, "user_id": uid, "username": j.get("username", "")}).encode("utf-8")
                return 200, payload, "application/json; charset=utf-8", cookies
        except Exception as e:
            log(f"DEV session erro {base}: {e}")
    return 502, b'{"ok":false,"error":"dev_session_failed"}', "application/json; charset=utf-8", []


def _rotate_log():
    try:
        if LOG.exists() and LOG.stat().st_size >= LOG_MAX_BYTES:
            backup = LOG.with_name(LOG.name + ".1")
            backup.unlink(missing_ok=True)
            LOG.rename(backup)
    except Exception:
        pass


def log(msg):
    try:
        _rotate_log()
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass
    print(msg, flush=True)


GZIP_EXT = (".json", ".js", ".css", ".svg", ".xml", ".html", ".txt")
GZIP_MAX = 8 * 1024 * 1024


def _cache_control(path):
    p = (path or "").split("?", 1)[0].lower()
    if p.endswith("/__log__") or p.endswith(".html") or p in ("/", ""):
        return "no-store, no-cache, must-revalidate, max-age=0"
    # Arte de versao fixa sob cassets.bitstrips.com/art/vN/ : imutavel.
    if "/cassets.bitstrips.com/art/v" in p and p.endswith((".swf", ".dat", ".zlib")):
        return "public, max-age=31536000, immutable"
    if p.endswith(".wasm"):
        return "public, max-age=31536000, immutable"
    if p.endswith((".svg", ".ico", ".png", ".jpg", ".jpeg", ".gif", ".webp")):
        return "public, max-age=86400"
    if p.endswith(".json"):
        return "public, max-age=3600"
    if p.endswith(".swf"):
        # openSwfMode() acrescenta _v=<mtime-size> estavel: o cache/304 e reutilizado
        # e qualquer rebuild do SWF altera a URL e invalida o cache.
        return "public, max-age=86400"
    if p.endswith((".js", ".css", ".dat", ".zlib")):
        return "no-cache"
    return "no-store, no-cache, must-revalidate, max-age=0"


class H(http.server.SimpleHTTPRequestHandler):
    def _allow_origin(self):
        # Nunca combinar CORS curinga com credenciais/cookies repassados ao backend.
        origin = self.headers.get("Origin")
        allowed = {
            f"http://127.0.0.1:{PORT}",
            f"http://localhost:{PORT}",
        }
        for base in AUTH_BASES:
            try:
                u = urllib.parse.urlsplit(base)
                if u.scheme and u.netloc:
                    allowed.add(f"{u.scheme}://{u.netloc}")
            except Exception:
                pass
        return origin if origin in allowed else f"http://127.0.0.1:{PORT}"

    def send_error(self, code, message=None, explain=None):
        if code >= 400:
            raw_path = getattr(self, "path", "")
            tag = "MISSING" if code == 404 else f"ERR_{code}"
            log(f"{tag} {raw_path} -> {code}")
        super().send_error(code, message, explain)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", self._allow_origin())
        self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("Vary", "Origin")
        cc = _cache_control(getattr(self, "path", ""))
        self.send_header("Cache-Control", cc)
        if cc.startswith("no-store"):
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept, Cookie, X-Requested-With")
        self.end_headers()

    def _send(self, status, payload: bytes, ctype="application/octet-stream", extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        if extra_headers:
            for k, v in extra_headers:
                try:
                    self.send_header(k, v)
                except Exception:
                    pass
        self.end_headers()
        try:
            self.wfile.write(payload)
        except Exception:
            pass

    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Ponte local SWF -> backend de autenticacao/avatar/comics.
        low_path = (path or "").lower()
        if "bitstrips_comic" in low_path:
            target = "bitstrips_comic.php"
        elif "bitstrips_avatar" in low_path:
            target = "bitstrips_avatar.php"
        else:
            target = "bitstrips_auth.php"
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
            elif "register" in low or "new_user" in low or "signup" in low:
                action = "register"
            elif "login" in low:
                action = "login"
            elif "status" in low or "whoami" in low:
                action = "status"
            elif "save" in low:
                action = "save"
            elif "load" in low or "get" in low:
                action = "load"
        form["action"] = action
        fmt = (form.get("format") or ("vars" if "format=vars" in low else "json")).strip().lower()
        form["format"] = fmt
        data = urllib.parse.urlencode(form).encode("utf-8")
        cookie = self.headers.get("Cookie")
        for base in AUTH_BASES:
            try:
                if not body:
                    fwd_qs = qs if qs else urllib.parse.urlencode({"action": action, "format": fmt})
                    url = f"{base}/{target}?{fwd_qs}"
                    req = urllib.request.Request(url, method="GET")
                else:
                    url = f"{base}/{target}?" + urllib.parse.urlencode({"action": action, "format": fmt})
                    req = urllib.request.Request(url, data=data, method="POST")
                    req.add_header("Content-Type", "application/x-www-form-urlencoded")
                req.add_header("Accept", "text/plain, application/json" if fmt == "vars" else "application/json")
                if cookie:
                    req.add_header("Cookie", cookie)
                # GET de status/load deve falhar rapido quando o Apache/XAMPP nao responde;
                # POST (save) mantem margem maior para escrita na BD.
                timeout = 20 if body else 5
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return _proxy_result(r)
            except urllib.error.HTTPError as he:
                # Respostas 4xx/5xx do backend sao respostas validas: devem chegar
                # ao cliente (ex.: action=check -> 400), nao cair no 404 estatico.
                return _proxy_result(he, he.code)
            except Exception as e:
                log(f"AUTH backend erro {base} ({target}?action={action}&format={fmt}): {e}")
        return None

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = b""
        if length > 0:
            try:
                body = self.rfile.read(length)
            except Exception:
                pass
        raw = urllib.parse.urlsplit(self.path)
        path, qs, low = raw.path, raw.query, (raw.path + "?" + raw.query).lower()
        if path == "/modern" or path.startswith("/modern/"):
            self.send_error(404, "Not Found")
            return
        # Sessao dev partilhada com o Apache (:8081): so origens locais.
        if path == "/__session__":
            origin = self.headers.get("Origin")
            if origin and origin != self._allow_origin():
                self.send_error(403, "Forbidden")
                return
            try:
                q = urllib.parse.parse_qs(body.decode("utf-8", errors="ignore"), keep_blank_values=True)
                uid = int((q.get("user_id") or q.get("quick_uid") or ["0"])[-1])
            except Exception:
                uid = 0
            status, payload, ctype, cookies = _dev_quick_login(uid)
            log(f"POST /__session__ (uid={uid}) -> {status}")
            self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
            return
        # Stub AMF minimo para o gateway legado do NetConnection.
        if low.rstrip("?").endswith("/flapjacks/gateway.php") or low == "/flapjacks/gateway.php":
            log(f"POST {path} -> 200 amf-stub ({len(AMF_OK)} bytes)")
            self._send(200, AMF_OK, "application/x-amf")
            return
        if ("/rede-social-dev/api/bitstrips_" in low or "/api/bitstrips_" in low
                or "bitstrips_auth" in low or "bitstrips_avatar" in low
                or any(k in low for k in ("login", "register", "signup", "username_check", "email_check"))):
            prox = self._proxy_rede_social_auth(path, qs, body)
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"POST {path}?{qs} ({len(body)} bytes) -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
            if "format=vars" in low:
                self._send(502, b"ok=0&error=backend_unavailable", "application/x-www-form-urlencoded; charset=utf-8")
            else:
                self._send(502, b'{"ok":false,"error":"backend_unavailable","offline":true}', "application/json; charset=utf-8")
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
        self._send(200, resp, "text/plain; charset=utf-8")

    def _rewrite_apache_path(self, path: str) -> str:
        # Caminhos do Apache (/rede-social-dev/bitstrips/...) -> raiz local.
        p = path
        prefixes = ["/rede-social-dev/bitstrips/", "/bitstrips/"]
        for pref in prefixes:
            if p.lower().startswith(pref.lower()):
                p2 = "/" + p[len(pref):]
                return p2 if p2 != "/" else "/"
        # Caminhos legados com zzz... -> cassets.bitstrips.com.
        low = p.lower()
        if low.startswith("/zz") or "zzzz" in low:
            idx = low.find("/art/")
            if idx != -1:
                return "/cassets.bitstrips.com" + p[idx:]
            import re as _re
            m = _re.match(r"^/z+(/.*)$", p, _re.IGNORECASE)
            if m:
                return "/cassets.bitstrips.com" + m.group(1)
        return path

    def _send_static_gzip(self, path):
        """Serve textos estaticos comprimidos com ETag/304 quando o cliente aceita gzip."""
        if not path.lower().endswith(GZIP_EXT):
            return False
        if "gzip" not in self.headers.get("Accept-Encoding", "").lower():
            return False
        rel = urllib.parse.unquote(path).lstrip("/")
        f = (ROOT / rel).resolve()
        try:
            f.relative_to(ROOT)
        except ValueError:
            return False
        if not f.is_file() or f.stat().st_size > GZIP_MAX:
            return False
        st = f.stat()
        etag = f'"{int(st.st_mtime):x}-{st.st_size}"'
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.end_headers()
            return True
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/json", "application/javascript", "image/svg+xml"):
            ctype += "; charset=utf-8"
        try:
            payload = gzip.compress(f.read_bytes(), 6)
        except OSError:
            return False
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Content-Encoding", "gzip")
        self.send_header("Vary", "Accept-Encoding")
        self.send_header("ETag", etag)
        self.send_header("Last-Modified", self.date_time_string(st.st_mtime))
        self.end_headers()
        try:
            self.wfile.write(payload)
        except Exception:
            pass
        return True

    def do_GET(self):
        raw = urllib.parse.urlsplit(self.path)
        path, qs, low = raw.path, raw.query, (raw.path + "?" + raw.query).lower()

        # Rota /modern/ removida definitivamente (prototipo antigo).
        if path == "/modern" or path.startswith("/modern/"):
            self.send_error(404, "Not Found")
            return

        # Versao estavel de um SWF local (mtime-tamanho), usada como _v pelo launcher.
        if path == "/__swf_version__":
            origin = self.headers.get("Origin")
            if origin and origin != self._allow_origin():
                self.send_error(403, "Forbidden")
                return
            rel = urllib.parse.unquote((urllib.parse.parse_qs(qs).get("f") or [""])[0]).lstrip("/")
            try:
                f = (ROOT / rel).resolve()
                f.relative_to(ROOT)
            except (ValueError, OSError):
                f = None
            if f is not None and f.is_file() and f.suffix.lower() == ".swf":
                st = f.stat()
                stamp = f"{int(st.st_mtime):x}-{st.st_size}"
            else:
                stamp = "0"
            self._send(200, stamp.encode("ascii"), "text/plain; charset=utf-8")
            return

        # Painel de log usado pelo README (apenas origens locais).
        if path == "/__log__":
            origin = self.headers.get("Origin")
            if origin and origin != self._allow_origin():
                self.send_error(403, "Forbidden")
                return
            try:
                payload = LOG.read_bytes() if LOG.exists() else b""
            except Exception:
                payload = b""
            self._send(200, payload, "text/plain; charset=utf-8")
            return

        # Favicon local: elimina os 404 repetidos de /favicon.ico.
        if path in ("/favicon.ico", "/favicon.svg"):
            try:
                payload = FAVICON.read_bytes()
            except Exception:
                payload = b""
            self._send(200, payload, "image/svg+xml")
            return

        if "/rede-social-dev/api/bitstrips_" in low or ("/api/bitstrips_" in low and "action=" in low):
            prox = self._proxy_rede_social_auth(path, qs, b"")
            if prox is not None:
                status, payload, ctype, cookies = prox
                log(f"GET {path}?{qs} -> {status} auth-bridge ({len(payload)} bytes)")
                self._send(status, payload, ctype, [("Set-Cookie", c) for c in cookies])
                return
            if "bitstrips_auth" in low:
                self._send(200, b'{"ok":true,"logged":false,"user_id":0,"username":"","offline":true}', "application/json; charset=utf-8")
                return
            if "bitstrips_avatar" in low:
                self._send(200, b'{"ok":false,"found":false,"offline":true}', "application/json; charset=utf-8")
                return
        if low.rstrip("?").endswith("/flapjacks/gateway.php") or low == "/flapjacks/gateway.php":
            log(f"GET {path} -> 200 amf-stub ({len(AMF_OK)} bytes)")
            self._send(200, AMF_OK, "application/x-amf")
            return
        rewritten = self._rewrite_apache_path(path)
        if rewritten != path:
            self.path = rewritten + (("?" + qs) if qs else "")
            log(f"GET {path} -> REWRITE {self.path}")
        if self._send_static_gzip(rewritten):
            return
        return super().do_GET()


os.chdir(ROOT)


class ThreadingHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


log(f"Serving Bitstrips local on http://127.0.0.1:{PORT}/ (root={ROOT})")
with ThreadingHTTPServer(("127.0.0.1", PORT), H) as httpd:
    httpd.serve_forever()
