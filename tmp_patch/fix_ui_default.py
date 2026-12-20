from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\builder\BodyBuilderUI.as")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """      private function loaded(param1:Event) : void
      {
         var tf:TextField = null;
         var e:Event = param1;
         pb.hide();
         trace("Body loaded - showing wizard");
         build = new BodyBuilderFull();
         wiz = new BodyBuilderWizard();
         trace("SETTING EVERYONE'S NAME");
         wiz.char_name.text = build.char_name.text = bod.name;
         if(Boolean(bs.user_id) && this.btype == 3)
         {
            wiz.char_name.type = build.char_name.type = TextFieldType.DYNAMIC;
            wiz.char_name.selectable = build.char_name.selectable = false;
         }
         if(bod.avatar)
         {
            prefix = _("AVATAR");
         }
         else if(bod.friend)
         {
            prefix = _("FRIEND");
         }
         if(display == "wiz")
         {
            load_wiz();
         }
         else
         {
            trace("Doing load build: ");
            load_build();
            trace("Done load build");
         }"""
if old not in t:
    print('NOT FOUND')
    # debug
    idx=t.find('Body loaded - showing wizard')
    print(idx)
    raise SystemExit(1)
new = """      private function loaded(param1:Event) : void
      {
         var tf:TextField = null;
         var e:Event = param1;
         pb.hide();
         trace("Body loaded - showing wizard");
         build = new BodyBuilderFull();
         wiz = new BodyBuilderWizard();
         trace("SETTING EVERYONE'S NAME");
         wiz.char_name.text = build.char_name.text = bod.name;
         if(Boolean(bs.user_id) && this.btype == 3)
         {
            wiz.char_name.type = build.char_name.type = TextFieldType.DYNAMIC;
            wiz.char_name.selectable = build.char_name.selectable = false;
         }
         if(bod.avatar)
         {
            prefix = _("AVATAR");
         }
         else if(bod.friend)
         {
            prefix = _("FRIEND");
         }
         // If an existing avatar was loaded, open Advanced directly so the saved avatar is visible/editable.
         // (Easy/wizard is a step-by-step creator flow and starts at gender/body selection, not the saved head preview.)
         try {
            if (bod.head_id != null && String(bod.head_id) != "-1" && String(bod.head_id) != "") {
               display = "build";
            }
         } catch(_d:*) {}
         if(display == "wiz")
         {
            load_wiz();
         }
         else
         {
            trace("Doing load build: ");
            load_build();
            trace("Done load build");
         }"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
