from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    marker = "    u.searchParams.set('pack', LOCAL_PACK);"
    if marker in t and "u.searchParams.set('v'," not in t:
        t = t.replace(marker, "    u.searchParams.set('v', '20261220c');\n" + marker, 1)
        pth.write_text(t, encoding='utf-8', newline='\n')
        print('patched')
    else:
        print('skip')
# bump spa too
p = Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")
t=p.read_text(encoding='utf-8',errors='ignore')
t=t.replace("u.searchParams.set('v', '20261220b');","u.searchParams.set('v', '20261220c');",1)
p.write_text(t,encoding='utf-8',newline='\n')
print('spa bumped')
