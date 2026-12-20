from pathlib import Path
p=Path('migration/charbuilder/index.html')
t=p.read_text(encoding='utf-8')
old = '<p><a href="/index.html">&larr; Voltar ao launcher (SWF original no Ruffle)</a> · <a href="/migration/charbuilder/manifest.json">manifest.json</a> · <a href="/migration/charbuilder/api_deps.json">api_deps.json</a></p>'
new = '<p><a href="/index.html">&larr; Voltar ao launcher (SWF original no Ruffle)</a> · <a href="/migration/charbuilder/native/">Abrir preview HTML5 nativo</a> · <a href="/migration/charbuilder/manifest.json">manifest.json</a> · <a href="/migration/charbuilder/api_deps.json">api_deps.json</a></p>'
if old in t:
    p.write_text(t.replace(old,new),encoding='utf-8',newline='\n')
    print('updated')
else:
    print('not found')
