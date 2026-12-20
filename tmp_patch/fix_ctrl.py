from pathlib import Path

# patch controller
p = Path(r"C:\xampp\htdocs\rede-social-dev\src\Http\Controllers\BitstripsBuilderController.php")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """        $displayName = $nome !== '' ? $nome : $user;

        $builderConfig = ["""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """        $displayName = $nome !== '' ? $nome : $user;
        $hasAvatar = false;
        if ($uid > 0) {
            try {
                $st2 = \\DB::getConn()->prepare('SELECT 1 FROM user_bitstrips_avatar WHERE usuario_id = ? AND char_data IS NOT NULL AND char_data <> "" LIMIT 1');
                $st2->execute([$uid]);
                $hasAvatar = (bool)$st2->fetchColumn();
            } catch (\\Throwable $e) { $hasAvatar = false; }
        }
        $charId = ($hasAvatar && $uid > 0) ? (string)$uid : '-1';

        $builderConfig = ["""
t = t.replace(old, new, 1)
old2 = """        $builderConfig = [
            'uid' => $uid,
            'username' => $user,
            'name' => $displayName,
            'sex' => $sexoNorm,
            'age' => $idade,
            'csrfToken' => Security::gerarToken(),
        ];"""
new2 = """        $builderConfig = [
            'uid' => $uid,
            'username' => $user,
            'name' => $displayName,
            'sex' => $sexoNorm,
            'age' => $idade,
            'charId' => $charId,
            'hasAvatar' => $hasAvatar,
            'csrfToken' => Security::gerarToken(),
        ];"""
if old2 not in t:
    print('NOT FOUND 2')
    raise SystemExit(1)
t = t.replace(old2, new2, 1)
p.write_text(t, encoding='utf-8', newline='\n')
print('ok')
