from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")
t = p.read_text(encoding='utf-8', errors='ignore')
if '$charId' not in t:
    t = t.replace(
        "$displayName = $nome !== '' ? $nome : $user;",
        """$displayName = $nome !== '' ? $nome : $user;
$hasAvatar = false;
if ($uid > 0) {
    try {
        $st2 = DB::getConn()->prepare('SELECT 1 FROM user_bitstrips_avatar WHERE usuario_id = ? AND char_data IS NOT NULL AND char_data <> "" LIMIT 1');
        $st2->execute([$uid]);
        $hasAvatar = (bool)$st2->fetchColumn();
    } catch (Throwable $e) { $hasAvatar = false; }
}
$charId = ($hasAvatar && $uid > 0) ? (string)$uid : '-1';""",
        1
    )
    t = t.replace("    u.searchParams.set('char_id', String(uid || 0));", "    u.searchParams.set('char_id', <?= json_encode($charId) ?>);", 1)
    p.write_text(t, encoding='utf-8', newline='\n')
    print('patched')
else:
    print('already')
