from pathlib import Path
# builder.php: only set char_id to uid if avatar exists
p = Path(r"C:\xampp\htdocs\rede-social-dev\bitstrips\builder.php")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """$uid = (int)($_SESSION['id'] ?? $_SESSION['hashtag_uid'] ?? 0);
$logged = $uid > 0 && empty($_SESSION['hashtag_2fa_pendente']);
$user = (string)($_SESSION['usuario'] ?? $_SESSION['hashtag_usuario'] ?? '');
$nome = '';
$sexo = 'outro';
$nascimento = '';
$idade = 0;
if ($uid > 0) {
    try {
        $st = DB::getConn()->prepare('SELECT nome, username, sexo, nascimento FROM usuarios WHERE id = ? LIMIT 1');
        $st->execute([$uid]);
        if ($row = $st->fetch(PDO::FETCH_ASSOC)) {
            $nome = trim((string)($row['nome'] ?? ''));
            $user = trim((string)($row['username'] ?? $user));
            $sexo = strtolower(trim((string)($row['sexo'] ?? 'outro')));
            $nascimento = (string)($row['nascimento'] ?? '');
            if ($nascimento && $nascimento !== '0000-00-00') {
                $dt = DateTime::createFromFormat('Y-m-d', substr($nascimento, 0, 10));
                if ($dt) { $idade = (int)$dt->diff(new DateTime('now'))->y; }
            }
        }
    } catch (Throwable $e) { /* ignore */ }
}
$sexoNorm = in_array($sexo, ['m','masculino','male','homem'], true) ? 'm' : (in_array($sexo, ['f','feminino','female','mulher'], true) ? 'f' : 'o');
$displayName = $nome !== '' ? $nome : $user;"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """$uid = (int)($_SESSION['id'] ?? $_SESSION['hashtag_uid'] ?? 0);
$logged = $uid > 0 && empty($_SESSION['hashtag_2fa_pendente']);
$user = (string)($_SESSION['usuario'] ?? $_SESSION['hashtag_usuario'] ?? '');
$nome = '';
$sexo = 'outro';
$nascimento = '';
$idade = 0;
$hasAvatar = false;
if ($uid > 0) {
    try {
        $st = DB::getConn()->prepare('SELECT nome, username, sexo, nascimento FROM usuarios WHERE id = ? LIMIT 1');
        $st->execute([$uid]);
        if ($row = $st->fetch(PDO::FETCH_ASSOC)) {
            $nome = trim((string)($row['nome'] ?? ''));
            $user = trim((string)($row['username'] ?? $user));
            $sexo = strtolower(trim((string)($row['sexo'] ?? 'outro')));
            $nascimento = (string)($row['nascimento'] ?? '');
            if ($nascimento && $nascimento !== '0000-00-00') {
                $dt = DateTime::createFromFormat('Y-m-d', substr($nascimento, 0, 10));
                if ($dt) { $idade = (int)$dt->diff(new DateTime('now'))->y; }
            }
        }
        $st2 = DB::getConn()->prepare('SELECT 1 FROM user_bitstrips_avatar WHERE usuario_id = ? AND char_data IS NOT NULL AND char_data <> "" LIMIT 1');
        $st2->execute([$uid]);
        $hasAvatar = (bool)$st2->fetchColumn();
    } catch (Throwable $e) { /* ignore */ }
}
$sexoNorm = in_array($sexo, ['m','masculino','male','homem'], true) ? 'm' : (in_array($sexo, ['f','feminino','female','mulher'], true) ? 'f' : 'o');
$displayName = $nome !== '' ? $nome : $user;
$charId = ($hasAvatar && $uid > 0) ? (string)$uid : '-1';"""
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
