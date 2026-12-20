from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\api\bitstrips_avatar.php")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """if ($action === 'load') {
    if ($uid <= 0) j(['ok'=>false,'error'=>'not_logged'], 401);
    try {
        $conn = DB::getConn(); ensure_table($conn);
        $st = $conn->prepare('SELECT usuario_id, char_data, head_id, thumb_file, UNIX_TIMESTAMP(updated_at) AS updated_ts FROM user_bitstrips_avatar WHERE usuario_id=? LIMIT 1');
        $st->execute([$uid]);
        $row = $st->fetch(PDO::FETCH_ASSOC);
        if (!$row) j(['ok'=>true,'found'=>0,'user_id'=>$uid]);
        j(['ok'=>true,'found'=>1,'user_id'=>$uid,'head_id'=>(string)($row['head_id'] ?? $uid),'char_data'=>(string)($row['char_data'] ?? ''),'thumb_file'=>(string)($row['thumb_file'] ?? ''),'updated_ts'=>(string)($row['updated_ts'] ?? '')]);
    } catch (Throwable $e) { j(['ok'=>false,'error'=>$e->getMessage()], 500); }
}"""
if old not in t:
    print('NOT FOUND')
    # debug
    import sys
    sys.exit(1)
new = """if ($action === 'load') {
    // Session is preferred; fall back to explicit user_id for same-origin local SWF requests
    // (Ruffle/URLLoader may not forward PHP session cookies in some contexts).
    $target = $uid > 0 ? $uid : (int)($_POST['user_id'] ?? $_GET['user_id'] ?? $_GET['uid'] ?? 0);
    if ($target <= 0) j(['ok'=>false,'error'=>'not_logged'], 401);
    try {
        $conn = DB::getConn(); ensure_table($conn);
        $st = $conn->prepare('SELECT usuario_id, char_data, head_id, thumb_file, UNIX_TIMESTAMP(updated_at) AS updated_ts FROM user_bitstrips_avatar WHERE usuario_id=? LIMIT 1');
        $st->execute([$target]);
        $row = $st->fetch(PDO::FETCH_ASSOC);
        if (!$row) j(['ok'=>true,'found'=>0,'user_id'=>$target]);
        j(['ok'=>true,'found'=>1,'user_id'=>$target,'head_id'=>(string)($row['head_id'] ?? $target),'char_data'=>(string)($row['char_data'] ?? ''),'thumb_file'=>(string)($row['thumb_file'] ?? ''),'updated_ts'=>(string)($row['updated_ts'] ?? '')]);
    } catch (Throwable $e) { j(['ok'=>false,'error'=>$e->getMessage()], 500); }
}"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
