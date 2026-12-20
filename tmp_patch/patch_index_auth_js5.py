from pathlib import Path
import re
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\index.html")
t = p.read_text(encoding='utf-8', errors='ignore')
pat = r"    window\.addEventListener\('DOMContentLoaded', \(\) => \{.*?document\.getElementById\('reload'\)\.addEventListener\('click', \(\) => loadSwf\(currentSwf\)\);\n    \}\);"
m = re.search(pat, t, re.S)
if not m:
    print('NOT FOUND')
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
p.write_text(t[:m.start()] + new + t[m.end():], encoding='utf-8', newline='\n')
print('ok')
