from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    # different marker
    marker = "    u.searchParams.set('pack', LOCAL_PACK);"
    if marker in t and "u.searchParams.set('v'," not in t:
        t = t.replace(marker, "    u.searchParams.set('v', '20261220b');\n" + marker, 1)
        pth.write_text(t, encoding='utf-8', newline='\n')
        print('patched', pth.name)
    else:
        print('skip', pth.name)
