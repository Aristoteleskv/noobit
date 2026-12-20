from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\noop_auth_patch\scripts\com\bitstrips\core\Remote.as")
t = p.read_text(encoding='utf-8')
old = '''      public var asset_url:String = "http://127.0.0.1:876/zzzzzzz/";'''
if old in t:
    t = t.replace(old, '''      public var asset_url:String = "/rede-social-dev/bitstrips/";''')
    p.write_text(t, encoding='utf-8', newline='\n')
    print('ok')
else:
    print('not found')
