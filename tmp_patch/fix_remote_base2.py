from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\core\Remote.as")
t = p.read_text(encoding='utf-8')
old = '''         base_url = "http://" + BSConstants.URL + "/";
         trace("\t Done init Remote -- base_url: " + base_url + ", Asset URL: " + asset_url + " -- " + param1);'''
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = '''         // Local/noop mode: keep everything same-origin (never hit bitstripsforschools.com).
         base_url = "/rede-social-dev/bitstrips/";
         this.local = true;
         trace("\t Done init Remote -- base_url: " + base_url + ", Asset URL: " + asset_url + " -- " + param1);'''
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
