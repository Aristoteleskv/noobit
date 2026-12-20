from pathlib import Path
p = Path(r"C:\xampp\htdocs\rede-social-dev\php\funcoes.php")
t = p.read_text(encoding='utf-8')
old = """function storage_path(?string $path, ?int $uid = null): string
{
    if (empty($path) || $path === 'default.png') {"""
new = """function storage_path(?string $path, ?int $uid = null): string
{
    // Bitstrips avatar (CharBuilder) tem prioridade quando existir.
    if ($uid > 0) {
        $bs = __DIR__ . '/../uploads/bitstrips/' . (int)$uid . '/avatar.png';
        if (is_file($bs)) {
            $v = @filemtime($bs) ?: time();
            return 'api/bitstrips_avatar.php?action=thumb&uid=' . (int)$uid . '&v=' . $v;
        }
    }
    if (empty($path) || $path === 'default.png') {"""
if old not in t:
    print('NOT FOUND')
    # debug
    idx=t.find('function storage_path')
    print(repr(t[idx:idx+120]))
else:
    p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
    print('ok')
