from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\views\pages\bitstrips-builder.php")
t = p.read_text(encoding='utf-8', errors='ignore')
# The SPA view gets data from controller - need to see how char_id is set
print('has charId=', '$charId' in t)
print('has char_id set=', "u.searchParams.set('char_id'" in t)
# show the relevant lines
for i,line in enumerate(t.splitlines()):
    if 'char_id' in line or 'hasAvatar' in line or 'charId' in line:
        print(i+1, line[:260])
