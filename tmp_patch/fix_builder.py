from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\builder.php")
content = r'''<?php
// Builder served from inside rede-social-dev (or via junction). Robust config path.
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) { header('Access-Control-Allow-Origin: ' . $origin); header('Vary: Origin'); header('Access-Control-Allow-Credentials: true'); }
if (!defined('WORKER_MODE')) define('WORKER_MODE', true);
$configCandidates = [
    __DIR__ . '/../includes/config.php',
    __DIR__ . '/../../includes/config.php',
    __DIR__ . '/includes/config.php',
    'C:/xampp/htdocs/rede-social-dev/includes/config.php',
    'C:\\xampp\\htdocs\\rede-social-dev\\includes\\config.php',
];
$configLoaded = false;
foreach ($configCandidates as $cfg) {
    if (is_file($cfg)) { require_once $cfg; $configLoaded = true; break; }
}
if (!$configLoaded) {
    http_response_code(500);
    header('Content-Type: text/plain; charset=utf-8');
    echo "Config não encontrado. Abra via Apache: http://127.0.0.1:8081/rede-social-dev/bitstrips/builder.php";
    exit;
}
if (session_status() !== PHP_SESSION_ACTIVE) { @session_start(); }
$uid = (int)($_SESSION['id'] ?? $_SESSION['hashtag_uid'] ?? 0);
$logged = $uid > 0 && empty($_SESSION['hashtag_2fa_pendente']);
$user = (string)($_SESSION['usuario'] ?? $_SESSION['hashtag_usuario'] ?? '');
$nome = '';
$sexo = 'outro';
$nascimento = '';
$idade = 0;
if ($uid > 0) {
    try {
        $st = DB::getConn()->prepare('SELECT nome, username, sexo, nascimento FROM usuarios WHERE id = ? LIMIT 1');
        $st->execute([$uid]);
        if ($row = $st->fetch(PDO::FETCH_ASSOC)) {
            $nome = trim((string)($row['nome'] ?? ''));
            $user = trim((string)($row['username'] ?? $user));
            $sexo = strtolower(trim((string)($row['sexo'] ?? 'outro')));
            $nascimento = (string)($row['nascimento'] ?? '');
            if ($nascimento && $nascimento !== '0000-00-00') {
                $dt = DateTime::createFromFormat('Y-m-d', substr($nascimento, 0, 10));
                if ($dt) { $idade = (int)$dt->diff(new DateTime('now'))->y; }
            }
        }
    } catch (Throwable $e) { /* ignore */ }
}
$sexoNorm = in_array($sexo, ['m','masculino','male','homem'], true) ? 'm' : (in_array($sexo, ['f','feminino','female','mulher'], true) ? 'f' : 'o');
$displayName = $nome !== '' ? $nome : $user;
?><!doctype html>
<html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bitstrips Builder (integrado)</title>
<style>
body{margin:0;font-family:system-ui,Segoe UI,Arial,sans-serif;background:#0f1115;color:#e8e8e8}
header{padding:12px 16px;background:#171a21;border-bottom:1px solid #2a2f3a;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
a{color:#8ab4ff} .muted{color:#b9c0cc;font-size:13px}
#wrap{padding:12px}
#ruffle{width:100%;max-width:980px;height:700px;border:1px solid #2a2f3a;border-radius:8px;overflow:hidden;background:#000}
.pill{padding:4px 8px;border-radius:999px;background:#1f2a1f;color:#7ee787;font-size:12px}
.warn{background:#3a2a12;color:#f2cc60}
button{background:#232936;color:#e8e8e8;border:1px solid #3a4252;border-radius:6px;padding:7px 10px;cursor:pointer}
</style>
<script src="https://unpkg.com/@ruffle-rs/ruffle"></script>
</head><body>
<header>
  <strong>Bitstrips CharBuilder</strong>
  <span class="pill <?= $logged ? '' : 'warn' ?>"><?= $logged ? 'Sessão PHP ativa' : 'Sem sessão (faça login no rede-social-dev)' ?></span>
  <span class="muted">user_id: <?= $uid ?> | <?= htmlspecialchars($displayName) ?> | sexo: <?= htmlspecialchars($sexoNorm) ?> | idade: <?= (int)$idade ?></span>
  <a href="/rede-social-dev/" target="_top">Voltar ao rede-social-dev</a>
</header>
<div id="wrap">
  <div class="muted" style="margin-bottom:8px">Registo único: usa a sessão do rede-social-dev. Ao guardar, o avatar fica salvo na BD e aparece no perfil.</div>
  <div id="ruffle"></div>
  <div style="margin-top:10px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
    <button onclick="reloadThumb()">Atualizar preview do avatar</button>
    <img id="thumb" src="/rede-social-dev/api/bitstrips_avatar.php?action=thumb&uid=<?= $uid ?>&v=<?= time() ?>" alt="thumb" style="width:72px;height:72px;border-radius:8px;border:1px solid #2a2f3a;background:#111;object-fit:cover" onerror="this.style.display='none'">
    <span class="muted">Preview do avatar salvo (atualiza após guardar).</span>
  </div>
</div>
<script>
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
  });
  function reloadThumb(){
    const img=document.getElementById('thumb');
    img.style.display='';
    img.src='/rede-social-dev/api/bitstrips_avatar.php?action=thumb&uid=<?= (int)$uid ?>&v='+Date.now();
  }
  setInterval(reloadThumb, 8000);
</script>
</body></html>
'''
p.write_text(content, encoding='utf-8', newline='\n')
print('ok')
