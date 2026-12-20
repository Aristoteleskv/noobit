from pathlib import Path
# write a minimal AMF0 null-result packet as gateway stub (better than empty)
packet = bytes.fromhex("000000000001000b2f312f6f6e526573756c7400022f31000000040005")
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\flapjacks\gateway.php")
stub = "<?php\n// Local stub: return minimal AMF0 null response so NetConnection.call doesn't hard-fail.\nheader('Content-Type: application/x-amf');\nheader('Content-Length: " + str(len(packet)) + "');\necho base64_decode('" + __import__('base64').b64encode(packet).decode() + "');\n"
# easier just write raw bytes after headers via php
stub = """<?php
// Local stub: return minimal AMF0 null response so NetConnection.call doesn't hard-fail.
header('Content-Type: application/x-amf');
$data = base64_decode('AAAAAAABAAsvMS9vblJlc3VsdAAALzEAAAAEAQU=');
header('Content-Length: ' . strlen($data));
echo $data;
"""
p.write_text(stub, encoding='utf-8', newline='\n')
print('ok')
