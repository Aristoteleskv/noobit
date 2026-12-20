from pathlib import Path, shutil
src = Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")
dst = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")
# if locked, write bytes
try:
    dst.write_bytes(src.read_bytes())
    print('copied')
except Exception as e:
    print('err', e)
