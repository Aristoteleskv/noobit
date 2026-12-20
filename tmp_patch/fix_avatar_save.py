from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\api\bitstrips_avatar.php")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """if ($action === 'save') {
    if ($uid <= 0) j(['ok'=>false,'error'=>'not_logged'], 401);"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """if ($action === 'save') {
    // Session preferred; fallback to explicit user_id for same-origin local SWF requests.
    $target = $uid > 0 ? $uid : (int)($_POST['user_id'] ?? $_GET['user_id'] ?? $_GET['uid'] ?? 0);
    if ($target <= 0) j(['ok'=>false,'error'=>'not_logged'], 401);
    $uid = $target;"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
