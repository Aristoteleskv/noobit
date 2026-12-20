from pathlib import Path
print(Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\flapjacks\gateway.php').exists())
print(Path(r'C:\xampp\htdocs\rede-social-dev\bitstrips\flapjacks\gateway.php').exists())
t=Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\serve.py').read_text(encoding='utf-8')
print('amf-stub count=', t.count('amf-stub'))
