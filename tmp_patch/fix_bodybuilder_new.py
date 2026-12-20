from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\BodyBuilder.as")
t = p.read_text(encoding='utf-8')
old = """      private function loaded(param1:Number, param2:SkeletonBuddy) : void
      {
         trace("BodyBuilder: loaded");
         body = param2;
         head = body.head as Head;
         param2.head.set_lipsync(1);
         param2.head.set_lids([1,1]);
         param2.head.set_expression(1);
         if(head_id == "-1")
         {
            body.add_clothing("pants05");
            body.add_clothing("shirt02");
            body.cld.set_colour("ffcc99",int("0xf6c9a4"));
         }
         body.name = "BigBoy";
         head.name = body.name;
         head.cld.name = head.name;
         // Rede-social-dev profile context (new avatar only): name/sex/age from DB via flashvars
         try {
            if (head_id == "-1") {
               var rsName:String = String(com.bitstrips.BSConstants["RS_NAME"] || "");
               var rsSex:String = String(com.bitstrips.BSConstants["RS_SEX"] || "");
               if (rsName && rsName != "null" && rsName != "") {
                  name = rsName;
                  body.name = rsName;
                  head.name = rsName;
                  head.cld.name = head.name;
               }
               if (rsSex == "f" || rsSex == "female" || rsSex == "mulher" || rsSex == "feminino") {
                  body.sex = 2;
                  try { head.sex = 2; } catch(_se1:*) {}
                  set_woman(head);
               } else if (rsSex == "m" || rsSex == "male" || rsSex == "homem" || rsSex == "masculino") {
                  body.sex = 1;
                  try { head.sex = 1; } catch(_se2:*) {}
                  set_man(head);
               }
            }
         } catch(rsCtx:*) { trace("RS ctx apply err: " + rsCtx); }
         head_lib.set_head(head);
         head_lib.set_body(body);
         head.library = head_lib.head_event;
         if(name != "introbuilder_99")
         {
            wiz_head_lib.set_head(head);
            wiz_head_lib.set_body(body);
         }
         if(head_id == "-1")
         {
            body.cld.set_colour("fffffe",15987699);
            body.cld.set_colour("f5f5f5",6710886);
            body.cld.set_colour("D4D4D4",6710886);
         }"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = r"""      private function loaded(param1:Number, param2:SkeletonBuddy) : void
      {
         trace("BodyBuilder: loaded");
         body = param2;
         head = body.head as Head;
         param2.head.set_lipsync(1);
         param2.head.set_lids([1,1]);
         param2.head.set_expression(1);
         var isNewAvatar:Boolean = (head_id == "-1" || String(param1) == "-1" || param1 == -1);
         if (isNewAvatar)
         {
            body.add_clothing("pants05");
            body.add_clothing("shirt02");
            body.cld.set_colour("ffcc99",int("0xf6c9a4"));
         }
         body.name = "BigBoy";
         head.name = body.name;
         head.cld.name = head.name;
         // Rede-social-dev profile context (new avatar only): name/sex/age from DB via flashvars
         try {
            if (isNewAvatar) {
               var rsName:String = String(com.bitstrips.BSConstants["RS_NAME"] || "");
               var rsSex:String = String(com.bitstrips.BSConstants["RS_SEX"] || "");
               if (rsName && rsName != "null" && rsName != "") {
                  name = rsName;
                  body.name = rsName;
                  head.name = rsName;
                  head.cld.name = head.name;
               }
               if (rsSex == "f" || rsSex == "female" || rsSex == "mulher" || rsSex == "feminino") {
                  body.sex = 2;
                  try { head.sex = 2; } catch(_se1:*) {}
                  set_woman(head);
               } else if (rsSex == "m" || rsSex == "male" || rsSex == "homem" || rsSex == "masculino") {
                  body.sex = 1;
                  try { head.sex = 1; } catch(_se2:*) {}
                  set_man(head);
               }
               // keep builder in "new avatar" mode for correct save/flow
               head_id = "-1";
            }
         } catch(rsCtx:*) { trace("RS ctx apply err: " + rsCtx); }
         head_lib.set_head(head);
         head_lib.set_body(body);
         head.library = head_lib.head_event;
         if(name != "introbuilder_99")
         {
            wiz_head_lib.set_head(head);
            wiz_head_lib.set_body(body);
         }
         if (isNewAvatar)
         {
            body.cld.set_colour("fffffe",15987699);
            body.cld.set_colour("f5f5f5",6710886);
            body.cld.set_colour("D4D4D4",6710886);
         }"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
