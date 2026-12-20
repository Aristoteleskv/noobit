from pathlib import Path
p = Path('serve.py')
t = p.read_text(encoding='utf-8')
old = """    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth calls to real rede-social-dev (XAMPP).
        # Apache escuta em 8081; a porta 80 � o Caddy e devolve 308 -> HTTPS,
        # o que falha com ERR_ALPN_NEGOTIATION_FAILED dentro do Ruffle.
        bases = [
            "http://127.0.0.1:8081/rede-social-dev/api/bitstrips_auth.php",
            "http://localhost:8081/rede-social-dev/api/bitstrips_auth.php",
        ]"""
new = """    def _proxy_rede_social_auth(self, path: str, qs: str, body: bytes):
        # Bridge local SWF auth/avatar calls to real rede-social-dev (XAMPP).
        # Apache escuta em 8081; a porta 80 � o Caddy e devolve 308 -> HTTPS.
        bases = [
            "http://127.0.0.1:8081/rede-social-dev/api/bitstrips_auth.php",
            "http://localhost:8081/rede-social-dev/api/bitstrips_auth.php",
        ]"""
if old not in t:
    print('not found')
else:
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\\n')
    print('ok')
