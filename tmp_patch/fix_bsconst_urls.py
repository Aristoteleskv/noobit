from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\BSConstants.as")
t = p.read_text(encoding='utf-8')

repls = [
    ('public static const ASSET_URL:String = "http://127.0.0.1:876/zzzzzzz/";',
     'public static const ASSET_URL:String = "/rede-social-dev/bitstrips/cassets.bitstrips.com/";'),
    ('public static var NEW_ASSET_URL:String = "http://127.0.0.1:876/zzzzzzzzzzzzzzzz/";',
     'public static var NEW_ASSET_URL:String = "/rede-social-dev/bitstrips/cassets.bitstrips.com/";'),
]
for old,new in repls:
    if old in t:
        t = t.replace(old, new)
        print('ok')
    else:
        print('NOT FOUND', old[:60])
p.write_text(t, encoding='utf-8', newline='\n')
