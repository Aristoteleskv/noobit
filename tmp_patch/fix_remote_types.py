from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\noop_auth_patch\scripts\com\bitstrips\core\Remote.as")
t = p.read_text(encoding='utf-8')
# fix Base64 and JSON usage
t = t.replace('com.hurlant.util.Base64.encodeByteArray', 'com.dynamicflash.util.Base64.encodeByteArray')
# JSON: use com.adobe.serialization.json.JSON which exists
t = t.replace('JSON.stringify(param3)', 'com.adobe.serialization.json.JSON.encode(param3)')
t = t.replace('try { obj = JSON.parse(cd); }', 'try { obj = com.adobe.serialization.json.JSON.decode(cd); }')
p.write_text(t, encoding='utf-8', newline='\n')
print('fixed')
