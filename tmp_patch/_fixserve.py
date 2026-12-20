from pathlib import Path
p=Path('serve.py')
t=p.read_text(encoding='utf-8')
old = "    def end_headers(self):\n        self.send_header(\"Access-Control-Allow-Origin\", \"*\")\n        super().end_headers()"
if old in t and 'Cache-Control' not in t:
    new = "    def end_headers(self):\n        self.send_header(\"Access-Control-Allow-Origin\", \"*\")\n        self.send_header(\"Cache-Control\", \"no-store, no-cache, must-revalidate, max-age=0\")\n        self.send_header(\"Pragma\", \"no-cache\")\n        super().end_headers()"
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
    print('patched')
else:
    print('already or missing', 'Cache-Control' in t)
