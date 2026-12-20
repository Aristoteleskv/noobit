from pathlib import Path
# create a no-op AMF-like / empty gateway stub in both places
stub = b"<?php\nheader('Content-Type: application/x-amf');\nhttp_response_code(200);\n// Stub gateway for local Bitstrips builders (no-op)\necho '';\n"
for p in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\flapjacks\gateway.php"), Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\flapjacks\gateway.php")]:
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_bytes(stub)
        print('created', p)
    else:
        print('exists', p)
