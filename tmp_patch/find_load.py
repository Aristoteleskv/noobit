from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """    async function loadSWF(swfPath) {
      log('A carregar ' + swfPath + ' ...');
      container.innerHTML = '';
      try {
        const ruffle = window.RufflePlayer.newest();
        const player = ruffle.createPlayer();
        player.style.width = '100%';
        player.style.height = '100%';
        container.appendChild(player);

        // Carregar o SWF como bytes (evita que o fetch do Ruffle siga redirects
        // de forma estranha) e passar como ArrayBuffer. base = a pr"""
if old not in t:
    # find anchor
    idx = t.find('async function loadSWF')
    print('NOT FOUND', idx)
    print(t[idx:idx+120])
else:
    print('FOUND')
