from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\BodyBuilder.as")
t = p.read_text(encoding='utf-8', errors='ignore')
old = """      public function save(param1:String, param2:Function = null, param3:Function = null) : Boolean
      {
         if(param1 == "Name")
         {
            return false;
         }
         if(user_id <= 0)
         {
            return false;
         }"""
if old not in t:
    print('NOT FOUND')
    raise SystemExit(1)
new = """      public function save(param1:String, param2:Function = null, param3:Function = null) : Boolean
      {
         if(param1 == "Name")
         {
            return false;
         }
         if(user_id <= 0)
         {
            try {
               if (bs && bs.user_id) { user_id = int(bs.user_id); }
            } catch(_uid:*) {}
         }
         if(user_id <= 0)
         {
            try {
               var _rsUid:String = String(com.bitstrips.BSConstants.params["user_id"] || com.bitstrips.BSConstants.params["uid"] || "");
               if (_rsUid && _rsUid != "0" && _rsUid != "null") { user_id = int(_rsUid); }
            } catch(_uid2:*) {}
         }
         if(user_id <= 0)
         {
            return false;
         }"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
