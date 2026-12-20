from pathlib import Path
p = Path(r'C:\xampp\htdocs\rede-social-dev\api\bitstrips_auth.php')
t = p.read_text(encoding='utf-8')
old = "function j($arr, $code = 200) { http_response_code($code); echo json_encode($arr, JSON_UNESCAPED_UNICODE); exit; }"
new = r"""function j($arr, $code = 200) {
    $format = $_GET['format'] ?? $_POST['format'] ?? 'vars';
    http_response_code($code);
    if ($format === 'json') {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode($arr, JSON_UNESCAPED_UNICODE);
    } else {
        header('Content-Type: application/x-www-form-urlencoded; charset=utf-8');
        $out = array();
        foreach ($arr as $k => $v) {
            if (is_bool($v)) $out[$k] = $v ? '1' : '0';
            else if (is_scalar($v) || $v === null) $out[$k] = (string)$v;
            else $out[$k] = json_encode($v, JSON_UNESCAPED_UNICODE);
        }
        echo http_build_query($out);
    }
    exit;
}"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p.write_text(t.replace(old, new), encoding='utf-8')
print('ok')
