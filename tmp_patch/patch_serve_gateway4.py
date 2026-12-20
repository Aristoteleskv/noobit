from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py")
t = p.read_text(encoding='utf-8')
old = """        # Static-file only: real POST handlers don't exist on this local snapshot.
        log(f"POST {path} -> 405 not supported locally")
        self._send(405, b"POST not supported on local static server", "text/plain; charset=utf-8")"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """        # Minimal AMF stub for legacy NetConnection gateway (serve.py can't execute PHP)
        if low.rstrip('?').endswith('/flapjacks/gateway.php') or low == '/flapjacks/gateway.php':
            n = int(self.headers.get("Content-Length", "0") or "0")
            if n:
                self.rfile.read(n)
            payload = base64.b64decode('AAAAAAABAAsvMS9vblJlc3VsdAAALzEAAAAEAQU=')
            log(f"POST {path} -> 200 amf-stub ({len(payload)} bytes)")
            self._send(200, payload, "application/x-amf")
            return
        # Static-file only: real POST handlers don't exist on this local snapshot.
        log(f"POST {path} -> 405 not supported locally")
        self._send(405, b"POST not supported on local static server", "text/plain; charset=utf-8")"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
