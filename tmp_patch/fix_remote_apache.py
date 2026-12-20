from pathlib import Path
# Fix Remote.as to be 100% Apache (same-origin relative paths) and keep local fallback
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\noop_auth_patch\scripts\com\bitstrips\core\Remote.as")
t = p.read_text(encoding='utf-8')

# asset_url: use Apache-served path (same origin) as default; works when SWF is under /rede-social-dev/bitstrips/
old = '''      public var asset_url:String = "http://127.0.0.1:876/cassets.bitstrips.com/";'''
new = '''      public var asset_url:String = "/rede-social-dev/bitstrips/cassets.bitstrips.com/";'''
if old in t:
    t = t.replace(old, new)
    print('asset_url patched')
else:
    print('asset_url not found')

# api base: prefer same-origin Apache path; also works when hosted under /rede-social-dev/
old2 = """      private function _api_base() : String
      {
         // Prefer same-origin Apache path; serve.py also maps this path for local dev.
         return "/rede-social-dev/api/";
      }"""
new2 = """      private function _api_base() : String
      {
         // 100% Apache / same-origin (rede-social-dev). Works when SWF is served by Apache.
         return "/rede-social-dev/api/";
      }"""
if old2 in t:
    t = t.replace(old2, new2)
    print('api_base ok')
else:
    print('api_base not found (ok if different)')

p.write_text(t, encoding='utf-8', newline='\n')
print('ok')
