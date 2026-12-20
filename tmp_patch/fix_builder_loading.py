from pathlib import Path
for pth in [Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php"), Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")]:
    t = pth.read_text(encoding='utf-8')
    old = """<script>
  window.RufflePlayer = window.RufflePlayer || {};
  window.addEventListener('load', () => {
    const ruffle = window.RufflePlayer.newest();
    const player = ruffle.createPlayer();
    const container = document.getElementById('ruffle');
    container.appendChild(player);
    player.style.width = '100%';
    player.style.height = '700px';
    const uid = <?= (int)$uid ?>;
    const sex = <?= json_encode($sexoNorm) ?>;
    const age = <?= (int)$idade ?>;
    const name = <?= json_encode($displayName, JSON_UNESCAPED_UNICODE) ?>;
    // 100% Apache (same-origin). SWF + cassets servidos pelo Apache via /rede-social-dev/bitstrips/
    const u = new URL('/rede-social-dev/bitstrips/Builds/CharBuilder.swf', window.location.origin);
    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');
    u.searchParams.set('sex', sex); // m/f/o
    u.searchParams.set('gender', sex);
    u.searchParams.set('age', String(age || 0));
    u.searchParams.set('name', name);
    player.load(u.toString()).catch(e => { container.innerHTML = '<pre style="padding:16px;color:#f88">'+String(e)+'</pre>'; });
  });"""
    new = r"""<script>
  window.RufflePlayer = window.RufflePlayer || {};
  window.RufflePlayer.config = {
    allowScriptAccess: true,
    allowNetworking: "all",
    autoplay: "on",
    unmuteOverlay: "hidden",
    backgroundColor: "#ffffff",
    logLevel: "warn",
    contextMenu: "on",
    scale: "showAll"
  };
  window.addEventListener('load', () => {
    const ruffle = window.RufflePlayer.newest();
    const player = ruffle.createPlayer();
    const container = document.getElementById('ruffle');
    container.innerHTML = '';
    container.appendChild(player);
    player.style.width = '100%';
    player.style.height = '700px';
    const uid = <?= (int)$uid ?>;
    const sex = <?= json_encode($sexoNorm) ?>;
    const age = <?= (int)$idade ?>;
    const name = <?= json_encode($displayName, JSON_UNESCAPED_UNICODE) ?>;
    // 100% Apache (same-origin). SWF + cassets servidos pelo Apache via /rede-social-dev/bitstrips/
    const u = new URL('/rede-social-dev/bitstrips/Builds/CharBuilder.swf', window.location.origin);
    u.searchParams.set('user_id', String(uid || 0));
    u.searchParams.set('char_id', String(uid || 0));
    u.searchParams.set('bs_code', 'rede-social-dev');
    u.searchParams.set('local', '1');
    u.searchParams.set('sex', sex); // m/f/o
    u.searchParams.set('gender', sex);
    u.searchParams.set('age', String(age || 0));
    u.searchParams.set('name', name);
    // also pass as flashvars-style params some SWFs expect
    u.searchParams.set('uid', String(uid || 0));
    player.ruffle().load(u.toString()).catch(e => {
      console.error('Ruffle load error', e);
      container.innerHTML = '<pre style="padding:16px;color:#f88;white-space:pre-wrap">'+String(e)+'</pre>';
    });
  });"""
    if old not in t:
        print('NOT FOUND', pth)
    else:
        pth.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
        print('ok', pth)
