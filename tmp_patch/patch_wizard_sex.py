from pathlib import Path
# Patch BodyBuilderWizard: skip gender stage when RS_SEX is provided (from DB)
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\builder\BodyBuilderWizard.as")
src = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\char_scripts\scripts\com\bitstrips\builder\BodyBuilderWizard.as")
t = src.read_text(encoding='utf-8')

old = """      public function set_bod(param1:BodyBuilder) : void
      {
         var new_bod:BodyBuilder = param1;
         bod = new_bod;
         body = bod.body;
         head_lib = bod.wiz_head_lib;
         addChild(head_lib);
         head_lib.addEventListener(MouseEvent.CLICK,function(param1:Event):void
         {
            wizard_stage += 1;
            c.click_function(wizard_stage);
         });
         head_lib.visible = false;
         hair_c = new hair_colour();
         BSConstants.tf_fix(hair_c.hair_txt);
         hair_c.hair_txt.text = _("HAIR COLOR");
         addChild(hair_c);
         hair_c.x = 250;
         hair_c.y = 485;
         hair_colour_setup(hair_c);
         clothes_c = new clothes_colour();
         addChild(clothes_c);
         clothes_colour_setup(clothes_c);
         clothes_c.x = 70;
         clothes_c.y = 475;
      }"""
new = r"""      public function set_bod(param1:BodyBuilder) : void
      {
         var new_bod:BodyBuilder = param1;
         bod = new_bod;
         body = bod.body;
         head_lib = bod.wiz_head_lib;
         addChild(head_lib);
         head_lib.addEventListener(MouseEvent.CLICK,function(param1:Event):void
         {
            wizard_stage += 1;
            c.click_function(wizard_stage);
         });
         head_lib.visible = false;
         hair_c = new hair_colour();
         BSConstants.tf_fix(hair_c.hair_txt);
         hair_c.hair_txt.text = _("HAIR COLOR");
         addChild(hair_c);
         hair_c.x = 250;
         hair_c.y = 485;
         hair_colour_setup(hair_c);
         clothes_c = new clothes_colour();
         addChild(clothes_c);
         clothes_colour_setup(clothes_c);
         clothes_c.x = 70;
         clothes_c.y = 475;

         // Rede-social-dev: if gender comes from DB profile, lock it and skip gender step.
         try {
            var rsSex:String = String(com.bitstrips.BSConstants["RS_SEX"] || "");
            if (rsSex == "m" || rsSex == "male" || rsSex == "homem" || rsSex == "masculino") {
               bod.set_sex(1);
               wizard_stage = 1; // skip gender
            } else if (rsSex == "f" || rsSex == "female" || rsSex == "mulher" || rsSex == "feminino") {
               bod.set_sex(2);
               wizard_stage = 1; // skip gender
            }
         } catch(e:*) { trace("RS wizard sex skip err: " + e); }
      }"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
print('ok')
