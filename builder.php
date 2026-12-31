<?php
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
$displayName = $nome !== '' ? $nome : $user;
$hasAvatar = false;
if ($uid > 0) {
    try {
        $st2 = DB::getConn()->prepare('SELECT 1 FROM user_bitstrips_avatar WHERE usuario_id = ? AND char_data IS NOT NULL AND char_data <> "" LIMIT 1');
        $st2->execute([$uid]);
        $hasAvatar = (bool)$st2->fetchColumn();
    } catch (Throwable $e) { $hasAvatar = false; }
}
$charId = ($hasAvatar && $uid > 0) ? (string)$uid : '-1';
$sexoNorm = in_array($sexo, ['m','masculino','male','homem'], true) ? 'm' : (in_array($sexo, ['f','feminino','female','mulher'], true) ? 'f' : 'o');
?><!doctype html>
<html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bitstrips Builder (integrado)</title>
<style>
body{margin:0;background:#f4f7fb;font-family:Arial,sans-serif;color:#1f2937}
.wrap{max-width:1120px;margin:16px auto;padding:0 12px}
.card{background:#fff;border:1px solid #dbe3ef;border-radius:10px;padding:14px;margin-bottom:12px}
#bs-ruffle-wrap{width:min(100%,980px,calc((100dvh - 220px) * 1.339286));aspect-ratio:750/560;max-height:calc(100dvh - 220px);margin:0 auto;background:#111;border-radius:8px;overflow:hidden}
#bs-ruffle-wrap ruffle-player,#bs-ruffle-wrap object{width:100%;height:100%;display:block}
@media(max-width:700px){.wrap{margin:8px auto;padding:0 8px}#bs-ruffle-wrap{width:100%;max-height:calc(100dvh - 190px)}}
.meta{font-size:13px;color:#4b5563;margin-top:8px}
.btn{display:inline-block;padding:8px 12px;border-radius:8px;background:#2563eb;color:#fff;text-decoration:none}
</style>
</head><body>
<div class="wrap">
  <div class="card">
    <h2 style="margin:0 0 8px">Bitstrips CharBuilder (rede-social-dev)</h2>
    <?php if (!$logged): ?>
      <p>Precisa de iniciar sessão na rede-social-dev para usar/guardar o avatar.</p>
      <a class="btn" href="/login.php">Entrar</a>
    <?php else: ?>
      <div class="meta">Conta: <strong><?=htmlspecialchars($displayName,ENT_QUOTES,'UTF-8')?></strong> (<?=htmlspecialchars($user,ENT_QUOTES,'UTF-8')?>) · ID <?= (int)$uid ?> · sexo <?=htmlspecialchars($sexoNorm,ENT_QUOTES,'UTF-8')?> · idade <?= (int)$idade ?></div>
      <div class="meta">O avatar guardado aqui será usado no teu perfil/noop.</div>
    <?php endif; ?>
  </div>
  <div class="card">
    <div id="bs-ruffle-wrap"><div id="bs-ruffle-mount" style="width:100%;height:100%"></div></div>
    <div class="meta" id="bs-status" role="status" aria-live="polite">A carregar builder...</div>
    <div class="meta">Preview (avatar guardado): <img id="bs-thumb" alt="" style="width:72px;height:72px;vertical-align:middle;border-radius:8px;border:1px solid #ddd;background:#fff;object-fit:cover"></div>
  </div>
</div>
<script>
window.__BITSTRIPS_BUILDER__ = <?= json_encode([
  'uid'=>$uid,'logged'=>$logged,'username'=>$user,'name'=>$displayName,'sex'=>$sexoNorm,'age'=>$idade,'charId'=>$charId,'hasAvatar'=>$hasAvatar
], JSON_UNESCAPED_UNICODE) ?>;
</script>
<script>
(function(){
  const cfg = window.__BITSTRIPS_BUILDER__ || {};
  const uid = cfg.uid || 0;
  const name = cfg.name || cfg.username || 'Avatar';
  const sex = cfg.sex || 'o';
  const age = cfg.age || 0;
  const statusEl = document.getElementById('bs-status');
  const mount = document.getElementById('bs-ruffle-mount');
  const thumb = document.getElementById('bs-thumb');

  function setStatus(m){ if(statusEl) statusEl.textContent = m; }

  function reloadThumb(){
    if(!thumb || !uid) return;
    thumb.src = '/rede-social-dev/api/bitstrips_avatar.php?action=thumb&uid=' + encodeURIComponent(uid) + '&v=' + Date.now();
  }
  if (thumb) {
    thumb.onerror = function(){ thumb.style.display='none'; };
    thumb.onload = function(){ thumb.style.display='inline-block'; };
    reloadThumb();
    setInterval(reloadThumb, 8000);
  }

  function loadRuffle(){
    return new Promise((resolve, reject) => {
      if (window.RufflePlayer) return resolve(window.RufflePlayer);
      const s = document.createElement('script');
      s.src = '/rede-social-dev/bitstrips/ruffle-nightly/ruffle.js';
      s.onload = () => resolve(window.RufflePlayer);
      s.onerror = () => reject(new Error('ruffle load failed'));
      document.head.appendChild(s);
    });
  }

  async function boot(){
    try {
      if (!cfg.logged) { setStatus('Inicia sessão para editar/guardar o avatar.'); return; }
      setStatus('A iniciar Ruffle...');
      const RP = await loadRuffle();
      const ruffle = RP.newest();
      const player = ruffle.createPlayer();
      player.style.width = '100%';
      player.style.height = '100%';
      mount.innerHTML = '';
      mount.appendChild(player);
      const base = (window.RufflePlayer && window.RufflePlayer.config) || {};
      player.config = Object.assign({}, base, {
        autoplay: 'on',
        contextMenu: 'on',
        unmuteOverlay: 'hidden',
        splashScreen: false,
        warnOnUnsupportedContent: false,
        allowScriptAccess: true,
        scale: 'showAll',
        logLevel: 'warn'
      });

      const LOCAL_PACK = "eJzj4mZkTywq4eJmZOQtTi3KTC3mZGQUTUoszkyOz8lMAvEEcyvji0tK09I4GRn5S4tTi+IzU1gYhMGsvMTcVDZun/zkxBxOMJuBEQBr/BZQ";
      const u = new URL('/rede-social-dev/bitstrips/Builds/CharBuilder.swf', window.location.origin);
      u.searchParams.set('v', '20261220g');
      u.searchParams.set('pack', LOCAL_PACK);
      u.searchParams.set('btype', '4');
      u.searchParams.set('user_id', String(uid || 0));
      u.searchParams.set('char_id', <?= json_encode($charId) ?>);
      u.searchParams.set('bs_code', 'rede-social-dev');
      u.searchParams.set('local', '1');
      u.searchParams.set('sex', sex); // m/f/o
      u.searchParams.set('gender', sex);
      u.searchParams.set('age', String(age || 0));
      u.searchParams.set('name', name);
      u.searchParams.set('uid', String(uid || 0));

      setStatus('A carregar CharBuilder...');
      await player.load({ url: u.toString(), allowScriptAccess: true, parameters: Object.fromEntries(u.searchParams.entries()) });
      setStatus('Builder carregado. Guarda o avatar para atualizar o perfil.');
    } catch (e) {
      console.error(e);
      setStatus('Erro ao carregar builder: ' + (e && e.message ? e.message : e));
    }
  }
  window.bitstrips_avatar_saved = function(id){
    setStatus('Avatar guardado (ID ' + id + '). A atualizar preview...');
    reloadThumb();
  };
  boot();
})();
</script>
</body></html>
