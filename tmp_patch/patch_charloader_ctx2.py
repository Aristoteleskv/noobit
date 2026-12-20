from pathlib import Path
# Also patch the CharLoader default-name/sex application to be safer (set head.name and also BSConstants context)
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\CharLoader.as")
t = p.read_text(encoding='utf-8')
old = """                              try {
                                 // attach user context for builder UI
                                 var sexStr:String = "";
                                 var uname:String = "";
                                 try { sexStr = String(com.bitstrips.BSConstants["RS_SEX"] || ""); } catch(sexE:*) {}
                                 try { uname = String(com.bitstrips.BSConstants["RS_NAME"] || ""); } catch(nameE:*) {}
                                 if (defChar && defChar.head) {
                                    if (uname && uname != "" && uname != "null") { defChar.head.name = uname; defChar.name = uname; }
                                 }
                                 if (defChar && sexStr == "f" || sexStr == "female") { defChar.sex = 2; }
                                 else if (defChar && (sexStr == "m" || sexStr == "male")) { defChar.sex = 1; }
                              } catch(ctx:*) { trace("default context err:"+ctx); }"""
new = """                              try {
                                 // attach user context for builder UI (rede-social-dev profile)
                                 var sexStr:String = "";
                                 var uname:String = "";
                                 try { sexStr = String(com.bitstrips.BSConstants["RS_SEX"] || ""); } catch(sexE:*) {}
                                 try { uname = String(com.bitstrips.BSConstants["RS_NAME"] || ""); } catch(nameE:*) {}
                                 if (defChar) {
                                    if (uname && uname != "" && uname != "null") {
                                       try { defChar.name = uname; } catch(n1:*) {}
                                       try { if (defChar.head) { defChar.head.name = uname; } } catch(n2:*) {}
                                    }
                                    if (sexStr == "f" || sexStr == "female" || sexStr == "mulher" || sexStr == "feminino") { defChar.sex = 2; }
                                    else if (sexStr == "m" || sexStr == "male" || sexStr == "homem" || sexStr == "masculino") { defChar.sex = 1; }
                                    try { if (defChar.head) { defChar.head.sex = defChar.sex; } } catch(sx:*) {}
                                 }
                              } catch(ctx:*) { trace("default context err:"+ctx); }"""
if old not in t:
    print('NOT FOUND')
else:
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
    print('ok')
