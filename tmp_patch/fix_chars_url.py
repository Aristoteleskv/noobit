from pathlib import Path
p=Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\BSConstants.as")
t=p.read_text(encoding='utf-8')
t=t.replace('public static var CHARS_URL:String = "http://127.0.0.1:876/zzzzzzzzzzzzz/";',
            'public static var CHARS_URL:String = "/rede-social-dev/bitstrips/cassets.bitstrips.com/";')
p.write_text(t,encoding='utf-8',newline='\n')
print('ok')
