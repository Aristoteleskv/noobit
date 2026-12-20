from pathlib import Path
p=Path('index.html')
t=p.read_text(encoding='utf-8')
idx=t.find('<div class="card">')
print(idx)
print(t[idx:idx+500])
