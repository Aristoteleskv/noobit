from pathlib import Path
# Need to make BodyBuilder read sex from BSConstants/name from BSConstants when it's a new/default char?
# Easier: in BitStrips.as set char_name and also set a global; and in BodyBuilder when loaded default (-1) apply.
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\BodyBuilder.as")
src = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\char_scripts\scripts\com\bitstrips\character\BodyBuilder.as")
t = src.read_text(encoding='utf-8')
old = """      private function loaded(param1:Number, param2:SkeletonBuddy) : void
      {
         trace("BodyBuilder: loaded");
         body = param2;
         head = body.head as Head;
         param2.head.set_lipsync(1);
         param2.head.set_lids([1,1]);
         param2.head.set_mood(0);
         if(head_id == "-1")
         {
            remote.get_man(head.data_loaded);
         }
         else
         {
            head.data_loaded();
         }
         head.registerExpression("default");
      }"""
if old not in t:
    print('NOT FOUND')
    # show actual
    for i,line in enumerate(t.splitlines()):
        if 'private function loaded(' in line:
            print('\n'.join(t.splitlines()[i:i+25]))
            break
    raise SystemExit(1)
new = r"""      private function loaded(param1:Number, param2:SkeletonBuddy) : void
      {
         trace("BodyBuilder: loaded");
         body = param2;
         head = body.head as Head;
         param2.head.set_lipsync(1);
         param2.head.set_lids([1,1]);
         param2.head.set_mood(0);
         // Rede-social-dev: prefill name/sex from PHP profile (flashvars) for NEW avatars only.
         try {
            if (head_id == "-1") {
               var rsName:String = String(com.bitstrips.BSConstants["RS_NAME"] || "");
               var rsSex:String = String(com.bitstrips.BSConstants["RS_SEX"] || "");
               if (rsName && rsName != "null" && rsName != "") {
                  name = rsName;
                  try { body.name = rsName; } catch(eN:*) {}
                  try { head.name = rsName; } catch(eN2:*) {}
               }
               if (rsSex == "f" || rsSex == "female" || rsSex == "mulher" || rsSex == "feminino") {
                  body.sex = 2;
                  try { head.sex = 2; } catch(eS1:*) {}
               } else if (rsSex == "m" || rsSex == "male" || rsSex == "homem" || rsSex == "masculino") {
                  body.sex = 1;
                  try { head.sex = 1; } catch(eS2:*) {}
               }
            }
         } catch(rsCtx:*) { trace("RS ctx apply err: " + rsCtx); }
         if(head_id == "-1")
         {
            remote.get_man(head.data_loaded);
         }
         else
         {
            head.data_loaded();
         }
         head.registerExpression("default");
      }"""
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
print('ok')
