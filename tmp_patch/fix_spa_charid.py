from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")
t = p.read_text(encoding='utf-8', errors='ignore')
old = "    u.searchParams.set('char_id', String(uid || 0));"
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = "    const charId = (cfg && cfg.charId) ? String(cfg.charId) : ((uid && cfg && cfg.hasAvatar) ? String(uid) : '-1');\n    u.searchParams.set('char_id', charId);"
p.write_text(t.replace(old, new, 1), encoding='utf-8', newline='\n')
print('ok')
