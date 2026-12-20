from pathlib import Path
# patch BitStrips to read sex/age/name from flashvars and expose via BSConstants
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\BitStrips.as")
src = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\char_scripts\scripts\com\bitstrips\BitStrips.as")
t = src.read_text(encoding='utf-8')
old = """            if(param2.char_name)
            {
               char_name = param2.char_name;
            }"""
new = """            if(param2.char_name)
            {
               char_name = param2.char_name;
            }
            // Rede-social-dev integration: profile context from flashvars
            try {
               if(param2.name && !char_name) { char_name = String(param2.name); }
               if(param2.sex) { BSConstants.RS_SEX = String(param2.sex); }
               if(param2.gender && !BSConstants.RS_SEX) { BSConstants.RS_SEX = String(param2.gender); }
               if(param2.age) { BSConstants.RS_AGE = int(param2.age); }
               if(char_name) { BSConstants.RS_NAME = String(char_name); }
               trace("RS context sex=" + BSConstants.RS_SEX + " age=" + BSConstants.RS_AGE + " name=" + BSConstants.RS_NAME);
            } catch(rsErr:*) { trace("RS context err: " + rsErr); }"""
if old not in t:
    print('not found')
    raise SystemExit(1)
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
print('ok')
