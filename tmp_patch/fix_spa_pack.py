from pathlib import Path
# also patch the SPA noop page
p = Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """    const u = new URL(<?= json_encode($base . '/bitstrips/Builds/CharBuilder.swf') ?>, window.location.origin);
    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');
    u.searchParams.set('sex', sex);
    u.searchParams.set('gender', sex);
    u.searchParams.set('age', String(age || 0));
    u.searchParams.set('name', name);
    u.searchParams.set('uid', String(uid || 0));"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = r"""    const LOCAL_PACK = "eJzj4mZkTywq4eJmZOQtTi3KTC3mZGQUTUoszkyOz8lMAvEEcyvji0tK09I4GRn5S4tTi+IzU1gYhMGsvMTcVDZun/zkxBxOMJuBEQBr/BZQ";
    const u = new URL(<?= json_encode($base . '/bitstrips/Builds/CharBuilder.swf') ?>, window.location.origin);
    u.searchParams.set('pack', LOCAL_PACK);
    u.searchParams.set('btype', '4');
    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');
    u.searchParams.set('sex', sex);
    u.searchParams.set('gender', sex);
    u.searchParams.set('age', String(age || 0));
    u.searchParams.set('name', name);
    u.searchParams.set('uid', String(uid || 0));"""
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
