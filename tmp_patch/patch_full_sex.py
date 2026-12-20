from pathlib import Path
src = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\char_scripts\scripts\com\bitstrips\builder\BodyBuilderFull.as")
t = src.read_text(encoding='utf-8')
old = """      private function body_click_function(param1:String) : void
      {
         body_stuff.visible = true;
         build.visible = bodylib.visible = false;
         var _loc2_:Number = Number(param1.split("_")[1]);
         if(_loc2_ == 0)
         {
            bod.equalize();
            sex_bmps();
            bodylib.category = "sex";
            bodylib.visible = true;
         }
         else if(_loc2_ == 1)
         {
            build.sex(body.sex);
            build.visible = true;
         }
         else
         {
            bodylib.visible = true;
            bodylib.section = _loc2_;
         }
      }"""
new = r"""      private function body_click_function(param1:String) : void
      {
         body_stuff.visible = true;
         build.visible = bodylib.visible = false;
         var _loc2_:Number = Number(param1.split("_")[1]);
         if(_loc2_ == 0)
         {
            // Rede-social-dev: gender comes from DB profile; do not allow switching.
            var rsSex:String = "";
            try { rsSex = String(com.bitstrips.BSConstants["RS_SEX"] || ""); } catch(_e:*) {}
            if (rsSex == "m" || rsSex == "f" || rsSex == "male" || rsSex == "female" || rsSex == "homem" || rsSex == "mulher" || rsSex == "masculino" || rsSex == "feminino") {
               trace("RS: sex locked from profile (" + rsSex + ")");
               // keep current sex, show body type instead
               build.sex(body.sex);
               build.visible = true;
               return;
            }
            bod.equalize();
            sex_bmps();
            bodylib.category = "sex";
            bodylib.visible = true;
         }
         else if(_loc2_ == 1)
         {
            build.sex(body.sex);
            build.visible = true;
         }
         else
         {
            bodylib.visible = true;
            bodylib.section = _loc2_;
         }
      }"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\builder\BodyBuilderFull.as")
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
print('ok')
