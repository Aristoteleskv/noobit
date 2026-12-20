from pathlib import Path
# simpler: just patch char_id line
p = Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")
t = p.read_text(encoding='utf-8', errors='ignore')
# add hasAvatar detection
old = "$displayName = $nome !== '' ? $nome : $user;"
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """$displayName = $nome !== '' ? $nome : $user;
$hasAvatar = false;
if ($uid > 0) {
    try {
        $st2 = DB::getConn()->prepare('SELECT 1 FROM user_bitstrips_avatar WHERE usuario_id = ? AND char_data IS NOT NULL AND char_data <> "" LIMIT 1');
        $st2->execute([$uid]);
        $hasAvatar = (bool)$st2->fetchColumn();
    } catch (Throwable $e) { $hasAvatar = false; }
}
$charId = ($hasAvatar && $uid > 0) ? (string)$uid : '-1';"""
p2 = t.replace(old, new, 1)
old2 = "    u.searchParams.set('char_id', String(uid || 0));"
if old2 not in p2:
    print('NOT FOUND char_id')
    raise SystemExit(1)
p2 = p2.replace(old2, "    u.searchParams.set('char_id', <?= json_encode($charId) ?>);", 1)
p.write_text(p2, encoding='utf-8', newline='\n')
print('ok')
