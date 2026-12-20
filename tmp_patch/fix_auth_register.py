from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\api\bitstrips_auth.php")
t = p.read_text(encoding='utf-8')
old = """if ($action === 'register') {
    $username = trim((string)($_POST['username'] ?? $_POST['nome'] ?? ''));
    $email = strtolower(trim((string)($_POST['email'] ?? '')));
    $senha = (string)($_POST['password'] ?? $_POST['senha'] ?? '');
    $nome = trim((string)($_POST['nome'] ?? $username));
    if ($username === '' || $email === '' || $senha === '') j(['ok' => false, 'error' => 'missing_fields'], 400);
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) j(['ok' => false, 'error' => 'invalid_email'], 400);
    try {
        $conn = DB::getConn();
        $st = $conn->prepare('SELECT id FROM usuarios WHERE email=? OR username=? LIMIT 1');
        $st->execute([$email, $username]);
        if ($st->fetch()) j(['ok' => false, 'error' => 'already_exists'], 409);
        $hash = password_hash($senha, PASSWORD_DEFAULT);
        $ins = $conn->prepare(\"INSERT INTO usuarios (email, senha, nome, sobrenome, username, sexo, pref_sexo, nascimento, cadastro, whatsapp) VALUES (?, ?, ?, '', ?, 'outro', 'ambos', '2000-01-01', NOW(), '')\");
        $ins->execute([$email, $hash, $nome, $username]);
        $newId = (int)$conn->lastInsertId();
        try { $conn->prepare('INSERT INTO user_security (usuario_id) VALUES (?)')->execute([$newId]); } catch (Throwable $e) {}
        try { $conn->prepare('INSERT INTO user_preferences (usuario_id) VALUES (?)')->execute([$newId]); } catch (Throwable $e) {}
        try { $conn->prepare('INSERT INTO user_avatar_config (usuario_id) VALUES (?)')->execute([$newId]); } catch (Throwable $e) {}
        session_regenerate_id(true);
        $_SESSION['hashtag_uid'] = $newId;
        $_SESSION['hashtag_usuario'] = $username;
        $_SESSION['hashtag_logado'] = true;
        unset($_SESSION['hashtag_2fa_pendente']);
        $_SESSION['hashtag_login_time'] = time();
        j(['ok' => true, 'user_id' => $newId, 'username' => $username, 'code' => 'local']);
    } catch (Throwable $e) {
        j(['ok' => false, 'error' => $e->getMessage()], 500);
    }
}"""
new = r"""if ($action === 'register') {
    $username = trim((string)($_POST['username'] ?? $_POST['nome'] ?? ''));
    $email = strtolower(trim((string)($_POST['email'] ?? '')));
    $senha = (string)($_POST['password'] ?? $_POST['senha'] ?? '');
    $nome = trim((string)($_POST['nome'] ?? $username));
    $sobrenome = trim((string)($_POST['sobrenome'] ?? ''));
    $sexo = strtolower(trim((string)($_POST['sexo'] ?? $_POST['sex'] ?? $_POST['gender'] ?? 'outro')));
    $nascimento = trim((string)($_POST['nascimento'] ?? $_POST['birth'] ?? $_POST['birthday'] ?? '2000-01-01'));
    if ($username === '' || $email === '' || $senha === '') j(['ok' => false, 'error' => 'missing_fields'], 400);
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) j(['ok' => false, 'error' => 'invalid_email'], 400);
    if (!in_array($sexo, ['m','f','o','outro','masculino','feminino'], true)) $sexo = 'outro';
    if (in_array($sexo, ['masculino','male','homem'], true)) $sexo = 'm';
    if (in_array($sexo, ['feminino','female','mulher'], true)) $sexo = 'f';
    if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $nascimento)) $nascimento = '2000-01-01';
    try {
        $conn = DB::getConn();
        $st = $conn->prepare('SELECT id FROM usuarios WHERE email=? OR username=? LIMIT 1');
        $st->execute([$email, $username]);
        if ($st->fetch()) j(['ok' => false, 'error' => 'already_exists'], 409);
        $hash = password_hash($senha, PASSWORD_DEFAULT);
        $ins = $conn->prepare("INSERT INTO usuarios (email, senha, nome, sobrenome, username, sexo, pref_sexo, nascimento, cadastro, whatsapp) VALUES (?, ?, ?, ?, ?, ?, 'ambos', ?, NOW(), '')");
        $ins->execute([$email, $hash, $nome, $sobrenome, $username, $sexo, $nascimento]);
        $newId = (int)$conn->lastInsertId();
        try { $conn->prepare('INSERT INTO user_security (usuario_id) VALUES (?)')->execute([$newId]); } catch (Throwable $e) {}
        try { $conn->prepare('INSERT INTO user_preferences (usuario_id) VALUES (?)')->execute([$newId]); } catch (Throwable $e) {}
        try { $conn->prepare('INSERT INTO user_avatar_config (usuario_id) VALUES (?)')->execute([$newId]); } catch (Throwable $e) {}
        session_regenerate_id(true);
        $_SESSION['id'] = $newId;
        $_SESSION['usuario'] = $username;
        $_SESSION['hashtag_uid'] = $newId;
        $_SESSION['hashtag_usuario'] = $username;
        $_SESSION['hashtag_logado'] = true;
        unset($_SESSION['hashtag_2fa_pendente']);
        $_SESSION['hashtag_login_time'] = time();
        j(['ok' => true, 'user_id' => $newId, 'username' => $username, 'name' => $nome, 'sexo' => $sexo, 'nascimento' => $nascimento, 'code' => 'local']);
    } catch (Throwable $e) {
        j(['ok' => false, 'error' => $e->getMessage()], 500);
    }
}"""
if old not in t:
    print('NOT FOUND')
else:
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
    print('ok')
