from pathlib import Path
# hide ruffle splash in builder pages
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    changed = False
    if "splashScreen" not in t:
        t = t.replace("unmuteOverlay: 'hidden',", "unmuteOverlay: 'hidden',\n        splashScreen: false,\n        preloader: false,", 1)
        changed = True
    # also set background to match
    pth.write_text(t, encoding='utf-8', newline='\n')
    print(('patched' if changed else 'skip'), pth.name)
