from pathlib import Path
import time
# add cache buster to SWF URL
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    old = "    // FlashVars the SWF expects"
    if old in t and "u.searchParams.set('v'," not in t:
        t = t.replace(old, "    // FlashVars the SWF expects\n    u.searchParams.set('v', '20261220b');", 1)
        pth.write_text(t, encoding='utf-8', newline='\n')
        print('patched', pth.name)
    else:
        print('skip', pth.name, 'has_v=', "u.searchParams.set('v'," in t)
