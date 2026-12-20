from pathlib import Path
# bump cache
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    t2 = t.replace("u.searchParams.set('v', '20261220c');", "u.searchParams.set('v', '20261220d');", 1)
    if t2 == t:
        # maybe different
        pass
    pth.write_text(t2, encoding='utf-8', newline='\n')
    print('bumped', pth.name, t2!=t)
