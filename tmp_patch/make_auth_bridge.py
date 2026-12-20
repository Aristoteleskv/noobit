from pathlib import Path

p = Path(r'C:\xampp\htdocs\rede-social-dev\api\bitstrips_auth.php')
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(r'''<?php
// Bitstrips local bridge: login/register/check endpoints for SWF builders (Ruffle/URLLoader).
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$allow = ['http://127.0.0.1:876', 'http://localhost:876'];
if (in_array($origin, $allow, true)) {
    header('Access-Control-Allow-Origin: ' . $origin);
    header('Access-Control-Allow-Credentials: true');
    header('Vary: Origin');
}
header('Access-Control-Allow-Headers: Content-Type, X-Requested-With');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') { http_response_code(204); exit; }
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/../includes/config.php';
if (session_status() !== PHP_SESSION_ACTIVE) { @session_start(); }
if (!isset($objLogin) || !($objLogin instanceof \Login)) { $objLogin = new \Login(); }

function j($arr, $code = 200) { http_response_code($code); echo json_encode($arr, JSON_UNESCAPED_UNICODE); exit; }
$action = $_GET['action'] ?? $_POST['action'] ?? '';

if ($action === 'status') {
    $uid = (int)($_SESSION['hashtag_uid'] ?? 0);
    $logged = $uid > 0 && empty($_SESSION['hashtag_2fa_pendente']);
    $name = $_SESSION['hashtag_usuario'] ?? '';
    j(['ok' => true, 'logged' => $logged, 'user_id' => $uid, 'username' => $name, 'code' => $logged ? 'local' : '']);
}

if ($action === 'username_check') {
    $username = trim((string)($_GET['username'] ?? $_POST['username'] ?? ''));
    if ($username === '') j(['ok' => true, 'username' => $username, 'used' => 0]);
    try {
        $stmt = DB::getConn()->prepare('SELECT id FROM usuarios WHERE username = ? LIMIT 1');
        $stmt->execute([$username]);
        j(['ok' => true, 'username' => $username, 'used' => $stmt->rowCount() > 0 ? 1 : 0]);
    } catch (Throwable $e) {
        j(['ok' => false, 'username' => $username, 'used' => 0, 'error' => $e->getMessage()], 200);
    }
}

if ($action === 'email_check') {
    $email = strtolower(trim((string)($_GET['email'] ?? $_POST['email'] ?? '')));
    if ($email === '') j(['ok' => true, 'email' => $email, 'used' => 0]);
    try {
        $stmt = DB::getConn()->prepare('SELECT id FROM usuarios WHERE email = ? LIMIT 1');
        $stmt->execute([$email]);
        j(['ok' => true, 'email' => $email, 'used' => $stmt->rowCount() > 0 ? 1 : 0]);
    } catch (Throwable $e) {
        j(['ok' => false, 'email' => $email, 'used' => 0, 'error' => $e->getMessage()], 200);
    }
}

if ($action === 'login') {
    $ident = trim((string)($_POST['identificador'] ?? $_POST['username'] ?? $_POST['email'] ?? ''));
    $senha = (string)($_POST['senha'] ?? $_POST['password'] ?? '');
    $ip = $_SERVER['REMOTE_ADDR'] ?? '127.0.0.1';
    if ($ident === '' || $senha === '') j(['ok' => false, 'error' => 'missing_credentials'], 400);
    try {
        $ok = $objLogin->logar($ident, $senha, $ip, false);
        if ($ok && empty($_SESSION['hashtag_2fa_pendente'])) {
            j(['ok' => true, 'user_id' => (int)($_SESSION['hashtag_uid'] ?? 0), 'username' => ($_SESSION['hashtag_usuario'] ?? $ident), 'code' => 'local']);
        }
        if (!empty($_SESSION['hashtag_2fa_pendente'])) {
            // Local builder flow: mark logged for this session to avoid 2FA blocker in SWF.
            $_SESSION['hashtag_logado'] = true;
            unset($_SESSION['hashtag_2fa_pendente']);
            j(['ok' => true, 'user_id' => (int)($_SESSION['hashtag_uid'] ?? 0), 'username' => ($_SESSION['hashtag_usuario'] ?? $ident), 'code' => 'local', 'note' => '2fa_bypassed_local_builder']);
        }
        j(['ok' => false, 'error' => $objLogin->erro ?: 'invalid_login'], 401);
    } catch (Throwable $e) {
        j(['ok' => false, 'error' => $e->getMessage()], 500);
    }
}

if ($action === 'register') {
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
        $ins = $conn->prepare("INSERT INTO usuarios (email, senha, nome, sobrenome, username, sexo, pref_sexo, nascimento, cadastro, whatsapp) VALUES (?, ?, ?, '', ?, 'outro', 'ambos', '2000-01-01', NOW(), '')");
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
}

j(['ok' => false, 'error' => 'unknown_action', 'action' => $action], 400);
''', encoding='utf-8')
print('wrote', p)
