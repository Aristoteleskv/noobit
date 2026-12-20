from pathlib import Path
t=Path('index.html').read_text(encoding='utf-8')
for i,line in enumerate(t.splitlines()):
    if 'class="card"' in line or 'O que foi feito' in line:
        print(i+1, line[:260])
