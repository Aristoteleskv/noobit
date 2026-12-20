from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    t2 = t.replace("u.searchParams.set('v', '20261220c');", "u.searchParams.set('v', '20261220e');")
    t2 = t2.replace("u.searchParams.set('v', '20261220d');", "u.searchParams.set('v', '20261220e');")
    t2 = t2.replace("u.searchParams.set('v', '20261220b');", "u.searchParams.set('v', '20261220e');")
    if "u.searchParams.set('v'," not in t2:
        t2 = t2.replace("u.searchParams.set('pack', LOCAL_PACK);", "    u.searchParams.set('v', '20261220e');\n    u.searchParams.set('pack', LOCAL_PACK);",1)
    pth.write_text(t2, encoding='utf-8', newline='\n')
    print(pth.name, 'bumped=', t2!=t, 'has_v=', "20261220e" in t2)
