from pathlib import Path
p=Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")
t=p.read_text(encoding='utf-8',errors='ignore')
i=t.find("char_id")
print(i)
print(t[i:i+200])
