import zlib
from pathlib import Path
for n in ['_out_charloader2.swf','_out_ui2.swf','_out_folder2.swf','_out_folder.swf']:
    p=Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch' + '\\' + n)
    if not p.exists():
        print(n,'missing'); continue
    b=zlib.decompress(p.read_bytes()[8:])
    if 'charloader' in n.lower():
        print(n, 'save_char_data=', b'dat_loader.save_char_data' in b, 'dat_loader.chars=', b'dat_loader.chars' in b)
    elif 'ui' in n.lower():
        print(n, 'has bodybuilderui marker wizard name=', b'BodyBuilderUI' in b)
    else:
        print(n, 'save_char_data=', b'dat_loader.save_char_data' in b, 'localbase=', b'/rede-social-dev/bitstrips/' in b, 'avatar=', b'bitstrips_avatar.php' in b)
