from pathlib import Path
# fix builder.php in both locations
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")]:
    t = pth.read_text(encoding='utf-8', errors='ignore')
    old = """    const u = new URL('/rede-social-dev/bitstrips/Builds/CharBuilder.swf', window.location.origin);
    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');
    u.searchParams.set('sex', sex); // m/f/o
    u.searchParams.set('gender', sex);
    u.searchParams.set('age', String(age || 0));
    u.searchParams.set('name', name);
    // also pass as flashvars-style params some SWFs expect
    u.searchParams.set('uid', String(uid || 0));"""
    if old not in t:
        print('NOT FOUND', pth)
        continue
    new = r"""    const LOCAL_PACK = "eJzj4mZkTywq4eJmZOQtTi3KTC3mZGQUTUoszkyOz8lMAvEEcyvji0tK09I4GRn5S4tTi+IzU1gYhMGsvMTcVDZun/zkxBxOMJuBEQBr/BZQ";
    const u = new URL('/rede-social-dev/bitstrips/Builds/CharBuilder.swf', window.location.origin);
    // FlashVars the SWF expects
    u.searchParams.set('pack', LOCAL_PACK);
    u.searchParams.set('btype', '4');
    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');
    u.searchParams.set('sex', sex); // m/f/o
    u.searchParams.set('gender', sex);
    u.searchParams.set('age', String(age || 0));
    u.searchParams.set('name', name);
    // also pass as flashvars-style params some SWFs expect
    u.searchParams.set('uid', String(uid || 0));"""
    pth.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
    print('ok', pth)
