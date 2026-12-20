from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")]:
    t = pth.read_text(encoding='utf-8')
    old = """    // also pass as flashvars-style params some SWFs expect
    u.searchParams.set('uid', String(uid || 0));
    player.ruffle().load(u.toString()).catch(e => {
      console.error('Ruffle load error', e);
      container.innerHTML = '<pre style="padding:16px;color:#f88;white-space:pre-wrap">'+String(e)+'</pre>';
    });
  });"""
    new = """    // also pass as flashvars-style params some SWFs expect
    u.searchParams.set('uid', String(uid || 0));
    player.load(u.toString()).catch(e => {
      console.error('Ruffle load error', e);
      container.innerHTML = '<pre style="padding:16px;color:#f88;white-space:pre-wrap">'+String(e)+'</pre>';
    });
  });"""
    if old in t:
        pth.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
        print('fixed', pth)
    else:
        print('NOT FOUND', pth)
