from pathlib import Path
p = Path('serve.py')
t = p.read_text(encoding='utf-8')
old = '''        # Proxy local auth bridge to XAMPP Apache (not Caddy) so Bitstrips SWF can login/register/check.
        if path == "/api/bitstrips_auth.php":
            return self._proxy_auth(parsed)'''
new = '''        # Proxy local auth/avatar bridge to XAMPP Apache (not Caddy) so Bitstrips SWF can login/register/check/save.
        if path in ("/api/bitstrips_auth.php", "/api/bitstrips_avatar.php") or path.startswith("/rede-social-dev/api/bitstrips_"):
            return self._proxy_auth(parsed)'''
if old not in t:
    print('not found')
    raise SystemExit(1)
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
