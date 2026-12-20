from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """    window.addEventListener('DOMContentLoaded', () => {
      let tries = 0;
      const timer = setInterval(() => {
        tries++;
        if (window.RufflePlayer) { clearInterval(timer); loadSwf(currentSwf); }
        else if (tries > 50) { clearInterval(timer); setStatus('Ruffle local n�o foi encontrado. Verifique a pasta "ruffle/" e rode via run.cmd.'); }
      }, 100);

      buttons.forEach(btn => btn.addEventListener('click', () => loadSwf(btn.dataset.swf)));
      document.getElementById('reload').addEventListener('click', () => loadSwf(currentSwf));
    });"""
if old not in t:
    print('NOT FOUND')
    import re
    idx=t.find("DOMContentLoaded")
    print(idx)
    print(t[idx:idx+200])
    raise SystemExit(1)
new = r"""    window.addEventListener('DOMContentLoaded', () => {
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
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
