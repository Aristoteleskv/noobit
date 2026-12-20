from pathlib import Path
# patch CharLoader: if no saved avatar (default -1), pass user info so we can preselect gender/name
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\CharLoader.as")
t = p.read_text(encoding='utf-8')
old = r'''                  }, function(err:*):void {
                     trace("LOCAL get_my_char miss for " + param1 + " err=" + err + " (fallback to default)");
                     // no saved avatar -> treat as new/default
                     var cb:Array = self.load_calls[param1];
                     delete self.load_calls[param1];
                     if(cb) { for each (var f:Function in cb) { try { f("-1", self.new_char("-1")); } catch(e2:*) { trace(e2); } } }
                  });'''
new = r'''                  }, function(err:*):void {
                     trace("LOCAL get_my_char miss for " + param1 + " err=" + err + " (fallback to default)");
                     // no saved avatar -> treat as new/default but keep user context (sex/name/age) from BitStrips/flashvars
                     var cb:Array = self.load_calls[param1];
                     delete self.load_calls[param1];
                     if(cb) {
                        for each (var f:Function in cb) {
                           try {
                              var defChar:SkeletonBuddy = self.new_char("-1");
                              try {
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
                              } catch(ctx:*) { trace("default context err:"+ctx); }
                              f("-1", defChar);
                           } catch(e2:*) { trace(e2); }
                        }
                     }
                  });'''
if old not in t:
    print('NOT FOUND')
else:
    p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
    print('ok')
