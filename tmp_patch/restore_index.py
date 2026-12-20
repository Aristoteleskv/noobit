from pathlib import Path
html = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
  <meta http-equiv="Pragma" content="no-cache" />
  <meta http-equiv="Expires" content="0" />
  <title>Bitstrips Assets Launcher</title>
  <style>
    :root { color-scheme: dark; }
    body { margin: 0; font-family: Arial, sans-serif; background: #111; color: #eee; }
    header { padding: 16px 20px; border-bottom: 1px solid #333; background: #181818; }
    h1 { margin: 0 0 6px; font-size: 20px; }
    p { margin: 4px 0; color: #bbb; font-size: 14px; }
    .bar { display: flex; gap: 8px; flex-wrap: wrap; padding: 12px 20px; border-bottom: 1px solid #333; background: #141414; align-items: center; }
    button { background: #2a2a2a; color: #eee; border: 1px solid #444; padding: 10px 14px; border-radius: 6px; cursor: pointer; }
    button:hover { background: #333; }
    button.active { background: #2f5ea6; border-color: #4a86dc; }
    #status { padding: 10px 20px; font-size: 13px; color: #cfcfcf; border-bottom: 1px solid #2a2a2a; min-height: 18px; white-space: pre-wrap; }
    #player-wrap { padding: 16px 20px; }
    #player { width: 100%; max-width: 1100px; height: 720px; background: #000; border: 1px solid #333; display: block; }
    .note { padding: 0 20px 20px; color: #aaa; font-size: 13px; max-width: 1100px; line-height: 1.5; }
    code { background: #1f1f1f; padding: 1px 4px; border-radius: 4px; }
    .spacer { flex: 1; }
    .small { font-size: 12px; color: #999; }
  </style>
  <script>
    // Rewrites any old Bitstrips host to this local server before Ruffle uses fetch.
    (function () {
      const realFetch = window.fetch ? window.fetch.bind(window) : null;
      if (!realFetch) return;
      window.fetch = function (input, init) {
        if (typeof input === "string") {
          if (input.indexOf("bitstrips.com") !== -1) {
            input = input
              .replace(/https?:\/\/www\.bitstrips\.com/gi, "http://127.0.0.1:876")
              .replace(/https?:\/\/bitstrips\.com/gi, "http://127.0.0.1:876")
              .replace(/https?:\/\/[\w.-]*bitstrips[\w.-]*\.com/gi, "http://127.0.0.1:876");
          }
        } else if (input && typeof input === "object" && input.url) {
          if (input.url.indexOf("bitstrips.com") !== -1) {
            const newUrl = input.url
              .replace(/https?:\/\/www\.bitstrips\.com/gi, "http://127.0.0.1:876")
              .replace(/https?:\/\/bitstrips\.com/gi, "http://127.0.0.1:876")
              .replace(/https?:\/\/[\w.-]*bitstrips[\w.-]*\.com/gi, "http://127.0.0.1:876");
            try { input = new Request(newUrl, input); } catch (_) { input = newUrl; }
          }
        }
        return realFetch(input, init);
      };
    })();

    window.leave_block = function () { console.log("[EI] leave_block"); };
    window.enter_block = function () { console.log("[EI] enter_block"); };

    window.RufflePlayer = window.RufflePlayer || {};
    window.RufflePlayer.config = {
      autoplay: "on",
      unmuteOverlay: "hidden",
      backgroundColor: "#1a1a1a",
      letterbox: "off",
      warnOnUnsupportedContent: false,
      logLevel: "warn",
      showSwfDownload: false,
      allowNetworking: "all",
      allowScriptAccess: "always"
    };
  </script>
  <script src="ruffle/ruffle.js"></script>
</head>
<body>
  <header>
    <h1>Bitstrips (local)</h1>
    <p>Launcher local (fluxo padrão). CharBuilder / ComicBuilder / SceneBuilder via Ruffle.</p>
  </header>
  <div class="bar">
    <button data-swf="Builds/CharBuilder.swf" class="active">Character Builder</button>
    <button data-swf="Builds/ComicBuilder.swf">Comic Builder</button>
    <button data-swf="Builds/SceneBuilder.swf">Scene Builder</button>
    <button id="reload">Recarregar</button>
    <span class="spacer"></span>
    <span class="small">Rode via <code>run.cmd</code></span>
  </div>
  <div id="status">Carregando...</div>
  <div id="player-wrap"><div id="player"></div></div>
  <div class="note">
    <strong>Como usar:</strong> execute <code>run.cmd</code> e abra <code>http://127.0.0.1:876/</code> no navegador.
  </div>
  <div id="log" aria-label="Ruffle log" style="max-height:130px;overflow:auto;font-family:Consolas,monospace;font-size:11px;background:#0a0a0a;border-top:1px solid #333;padding:8px 20px;color:#cfcfcf;"></div>

  <script>
    const LOCAL_PACK = "eJzj4mZkTywq4eJmZOQtTi3KTC3mZGQUTUoszkyOz8lMAvEEcyvji0tK09I4GRn5S4tTi+IzU1gYhMGsvMTcVDZun/zkxBxOMJuBEQBr/BZQ";
    const statusEl = document.getElementById('status');
    const container = document.getElementById('player');
    const logEl = document.getElementById('log');
    const buttons = Array.from(document.querySelectorAll('button[data-swf]'));
    let currentSwf = buttons[0].dataset.swf;
    let player = null;

    function setStatus(msg) { statusEl.textContent = msg; }
    function addLog(msg) {
      const line = document.createElement('div');
      line.textContent = msg;
      logEl.appendChild(line);
      logEl.scrollTop = logEl.scrollHeight;
    }

    function ensureRufflePlayer() {
      const ruffle = window.RufflePlayer;
      if (!ruffle) return null;
      const factory = ruffle.newest ? ruffle.newest() : ruffle;
      if (!player) {
        player = factory.createPlayer();
        player.style.width = '100%';
        player.style.height = '100%';
        container.innerHTML = '';
        container.appendChild(player);
        player.addEventListener('loadedmetadata', () => {
          const m = player.metadata || {};
          setStatus('SWF carregado: ' + currentSwf + (m.width ? ' (' + m.width + 'x' + m.height + ', Flash ' + (m.swfVersion || '?') + ')' : ''));
          addLog('[info] SWF metadata loaded.');
        });
        player.addEventListener('loaderror', (e) => {
          addLog('[error] loaderror: ' + (e && e.message ? e.message : 'unknown'));
        });
      }
      return player;
    }

    async function loadSwf(swf) {
      currentSwf = swf;
      buttons.forEach(b => b.classList.toggle('active', b.dataset.swf === swf));
      const p = ensureRufflePlayer();
      if (!p) { setStatus('Ruffle nao carregou. Confirme a pasta "ruffle/".'); return; }
      logEl.textContent = '';
      addLog('[info] Loading ' + swf);
      setStatus('Carregando ' + swf + ' ...');
      try {
        const urlWithPack = swf + (swf.includes('?') ? '&' : '?') + 'pack=' + encodeURIComponent(LOCAL_PACK) + '&btype=4&_v=' + Date.now();
        await p.load({
          url: urlWithPack,
          parameters: { pack: LOCAL_PACK, btype: "4" },
          autoplay: 'on',
          unmuteOverlay: 'hidden',
          backgroundColor: '#1a1a1a',
          letterbox: 'on',
          warnOnUnsupportedContent: false,
          logLevel: 'warn',
          showSwfDownload: false,
          allowNetworking: window.RufflePlayer.config.allowNetworking
        });
        setTimeout(() => {
          if (statusEl.textContent.startsWith('Carregando ')) {
            setStatus('Aberto: ' + swf + '. Se ficar em "Loading" interno, abra F12 (Console/Network).');
          }
        }, 2000);
      } catch (err) {
        console.error(err);
        addLog('[error] ' + (err && err.message ? err.message : String(err)));
        setStatus('Falha ao carregar ' + swf + ': ' + (err && err.message ? err.message : String(err)));
      }
    }

    window.addEventListener('DOMContentLoaded', () => {
      let tries = 0;
      const timer = setInterval(() => {
        tries++;
        if (window.RufflePlayer) { clearInterval(timer); loadSwf(currentSwf); }
        else if (tries > 50) { clearInterval(timer); setStatus('Ruffle local nao foi encontrado. Verifique a pasta "ruffle/" e rode via run.cmd.'); }
      }, 100);
      buttons.forEach(btn => btn.addEventListener('click', () => loadSwf(btn.dataset.swf)));
      document.getElementById('reload').addEventListener('click', () => loadSwf(currentSwf));
    });
  </script>
</body>
</html>
"""
Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html").write_text(html, encoding='utf-8', newline='\n')
print('ok')
