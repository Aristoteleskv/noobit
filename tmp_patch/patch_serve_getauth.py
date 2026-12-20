from pathlib import Path
p = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py')
t = p.read_text(encoding='utf-8')
old = '''        if low in ("crossdomain.xml", "cross-domain-policy.xml"):
            log(f"GET {path} -> crossdomain.xml")
            return self._send(200, CROSSDOMAIN, "application/xml")'''
new = '''        if low in ("crossdomain.xml", "cross-domain-policy.xml"):
            log(f"GET {path} -> crossdomain.xml")
            return self._send(200, CROSSDOMAIN, "application/xml")

        # Proxy auth bridge to local XAMPP rede-social-dev
        if low == "api/bitstrips_auth.php" or "bitstrips_auth.php" in low:
            raw_qs = urllib.parse.urlsplit(self.path).query
            prox = self._proxy_rede_social_auth(path, raw_qs, b"")
            if prox is not None:
                status, payload, ctype = prox
                log("GET " + path + "?" + raw_qs + " -> " + str(status) + " auth-bridge (" + str(len(payload)) + " bytes)")
                return self._send(status, payload, ctype)'''
if old not in t:
    print('NOT FOUND'); raise SystemExit(1)
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
