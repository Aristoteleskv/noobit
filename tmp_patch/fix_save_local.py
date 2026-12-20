from pathlib import Path
# also make finish_save set head_id to user_id when local new avatar so save overwrites same record
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\BodyBuilder.as")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """         this.error_callback = save_onError;
         if(avatar || head_id != "-1" && orig_name == name)
         {
            remote.save_char_v2(user_id,head_id,_loc3_,_loc7_,_loc4_,_loc5_,_loc6_,save_callback,save_onError);
         }
         else
         {
            remote.save_new_char_v2(user_id,save_new_name,_loc3_,Number(friend),_loc4_,_loc5_,_loc6_,save_callback,save_onError);
         }"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """         this.error_callback = save_onError;
         // Local rede-social-dev: always save to the logged-in user's avatar record.
         var saveHeadId:String = String(head_id);
         if (saveHeadId == "-1" || saveHeadId == "" || saveHeadId == "0") {
            saveHeadId = String(user_id);
         }
         trace("LOCAL save: user=" + user_id + " head_id=" + saveHeadId + " name=" + save_new_name);
         remote.save_char_v2(user_id,saveHeadId,_loc3_,_loc7_,_loc4_,_loc5_,_loc6_,save_callback,save_onError);"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
