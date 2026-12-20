import zlib
from pathlib import Path
b=zlib.decompress(Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\Builds\CharBuilder.swf").read_bytes()[8:])
needles=[
 b'LOCAL get_my_char loaded for',
 b'dat_loader.save_char_data',
 b'no saved avatar -> treat as new/default',
 b'LOCAL save: user=',
 b'display = "build"',
]
for n in needles:
    print(n.decode('latin1','ignore')[:70], '=', n in b)
