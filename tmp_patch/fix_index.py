from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8', errors='ignore')
bad = """    window.addEventListener('DOMContentLoaded'    window.addEventListener('DOMContentLoaded', () => {
      wireAuthForms();
      let tries = 0;
      const timer = setInterval(async () => {
        tries++;
        if (window.RufflePlayer) {
          clearInterval(timer);
          await refreshAuth();
          loadSwf(currentSwf);
        }
        else if (tries > 50) { clearInterval(timer); setStatus('Ruffle local nao foi encontrado. Verifique a pasta "ruffle/" e rode via run.cmd.'); }
      }, 100);

      buttons.forEach(btn => btn.addEventListener('click', () => loadSwf(btn.dataset.swf)));
      document.getElementById('reload').addEventListener('click', () => loadSwf(currentSwf));
    });"""
if bad not in t:
    print('NOT FOUND')
    # show context
    idx=t.find("DOMContentLoaded")
    print(repr(t[idx:idx+120]))
else:
    good = """    window.addEventListener('DOMContentLoaded', () => {
      wireAuthForms();
      let tries = 0;
      const timer = setInterval(async () => {
        tries++;
        if (window.RufflePlayer) {
          clearInterval(timer);
          await refreshAuth();
          loadSwf(currentSwf);
        }
        else if (tries > 50) { clearInterval(timer); setStatus('Ruffle local nao foi encontrado. Verifique a pasta "ruffle/" e rode via run.cmd.'); }
      }, 100);

      buttons.forEach(btn => btn.addEventListener('click', () => loadSwf(btn.dataset.swf)));
      document.getElementById('reload').addEventListener('click', () => loadSwf(currentSwf));
    });"""
    p.write_text(t.replace(bad, good), encoding='utf-8', newline='\n')
    print('ok')
