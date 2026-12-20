from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\noop_auth_patch\scripts\com\bitstrips\core\Remote.as")
t = p.read_text(encoding='utf-8')
old = """      public function save_char_v2(param1:uint, param2:String, param3:Object, param4:uint, param5:ByteArray, param6:ByteArray, param7:ByteArray, param8:Function, param9:Function) : void"""
new = r"""      public function get_my_char(param1:uint, param2:Function, param3:Function) : void
      {
         trace("LOCAL get_my_char -> rede-social-dev user=" + param1);
         _api_post(_api_base() + "bitstrips_avatar.php?action=load&format=vars", {"user_id":param1}, function(v:Object):void {
            var ok:* = v["ok"]; var found:* = v["found"];
            if ((ok == 1 || ok == "1" || ok == true || ok == "true") && (found == 1 || found == "1" || found == true || found == "true")) {
               var cd:String = String(v["char_data"] || "");
               try {
                  var obj:Object = null;
                  try { obj = com.adobe.serialization.json.JSON.decode(cd); }
                  catch(e:*) { obj = JSON.parse(cd); }
                  if (obj) {
                     obj["user_id"] = param1;
                     obj["body_id"] = String(v["head_id"] || param1);
                     param2(obj);
                     return;
                  }
               } catch(err:*) { trace("get_my_char decode error: " + err); }
            }
            try { param3({"error":"no_avatar"}); } catch(e2:*) { trace(e2); }
         });
      }

""" + old
assert old in t, 'not found'
p.write_text(t.replace(old, new, 1), encoding='utf-8', newline='\n')
print('ok')
