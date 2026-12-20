from pathlib import Path
p = Path('serve.py')
t = p.read_text(encoding='utf-8')
old = """    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth calls to real rede-social-dev (XAMPP).
        # Apache escuta em 8081; a porta 80 \ufffd o Caddy e devolve 308 -> HTTPS,
        # o que falha com ERR_ALPN_NEGOTIATION_FAILED dentro do Ruffle.
        bases = [
            \"http://127.0.0.1:8081/rede-social-dev/api/bitstrips_auth.php\",
            \"http://localhost:8081/rede-social-dev/api/bitstrips_auth.php\",
        ]"""
if old in t:
    new = """    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth/avatar calls to real rede-social-dev (XAMPP Apache 8081).
        target = 'bitstrips_avatar.php' if 'bitstrips_avatar' in (path or '').lower() else 'bitstrips_auth.php'
        bases = [
            f\"http://127.0.0.1:8081/rede-social-dev/api/{target}\",
            f\"http://localhost:8081/rede-social-dev/api/{target}\",
        ]"""
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\\n')
    print('patched')
    raise SystemExit(0)
# fallback: regex-ish manual
idx=t.find('def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):')
end=t.find('        q = urllib.parse.parse_qs', idx)
if idx!=-1 and end!=-1:
    new = """    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth/avatar calls to real rede-social-dev (XAMPP Apache 8081).
        target = 'bitstrips_avatar.php' if 'bitstrips_avatar' in (path or '').lower() else 'bitstrips_auth.php'
        bases = [
            f\"http://127.0.0.1:8081/rede-social-dev/api/{target}\",
            f\"http://localhost:8081/rede-social-dev/api/{target}\",
        ]
"""
    p.write_text(t[:idx]+new+t[end:], encoding='utf-8', newline='\\n')
    print('patched-fallback')
else:
    print('not found', idx, end)
