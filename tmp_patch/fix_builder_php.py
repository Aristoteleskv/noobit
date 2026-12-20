from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")
t = p.read_text(encoding='utf-8')
# pass char_id = uid when avatar exists
old = """    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');"""
new = """    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0)); // load existing avatar for this user
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');"""
if old in t:
    p.write_text(t.replace(old,new),encoding='utf-8',newline='\n')
    print('ok')
else:
    print('not found')
