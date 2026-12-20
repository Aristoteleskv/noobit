from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\char_scripts\scripts\com\bitstrips\character\CharLoader.as")
t = p.read_text(encoding='utf-8')
old = """      public function get_char(param1:String, param2:Function, param3:int = -1) : Boolean
      {
         trace("In get char, requesting " + param1);
         if((Boolean(dat_loader.get_char_data(param1,param3)) || Boolean(param1 == "-1")) && loaded == 2)
         {
            trace("\\tI already have body_id " + param1 + ", imediattely calling load_call");
            param2(param1,new_char(param1));
            return true;
         }
         if(load_calls[param1])
         {
            trace("\\tSomeone already requested this body, adding our load_call to the list");
            load_calls[param1].push(param2);
            return true;
         }
         trace("\\tI don\\'t have the body yet, making a load_data call");
         load_calls[param1] = [param2];
         if(param1 != "-1")
         {
            dat_loader.load_char(param1,loaded_body,param3);
         }
         return true;
      }"""
new = r"""      public function get_char(param1:String, param2:Function, param3:int = -1) : Boolean
      {
         trace("In get char, requesting " + param1);
         if((Boolean(dat_loader.get_char_data(param1,param3)) || Boolean(param1 == "-1")) && loaded == 2)
         {
            trace("\tI already have body_id " + param1 + ", imediattely calling load_call");
            param2(param1,new_char(param1));
            return true;
         }
         if(load_calls[param1])
         {
            trace("\tSomeone already requested this body, adding our load_call to the list");
            load_calls[param1].push(param2);
            return true;
         }
         trace("\tI don't have the body yet, making a load_data call");
         load_calls[param1] = [param2];
         if(param1 != "-1")
         {
            // Local rede-social-dev: load avatar JSON from PHP session DB bridge.
            var self:CharLoader = this;
            var triedLocal:Boolean = false;
            try
            {
               if(remote && remote.hasOwnProperty("get_my_char"))
               {
                  triedLocal = true;
                  remote.get_my_char(uint(param1), function(obj:Object):void {
                     trace("LOCAL get_my_char loaded for " + param1);
                     try {
                        dat_loader.chars[param1] = obj;
                        if(obj["body_id"]) { dat_loader.chars[String(obj["body_id"])] = obj; }
                     } catch(e:*) { }
                     self.loaded_body(obj);
                  }, function(err:*):void {
                     trace("LOCAL get_my_char miss for " + param1 + " err=" + err + " (fallback to default)");
                     // no saved avatar -> treat as new/default
                     var cb:Array = self.load_calls[param1];
                     delete self.load_calls[param1];
                     if(cb) { for each (var f:Function in cb) { try { f("-1", self.new_char("-1")); } catch(e2:*) { trace(e2); } } }
                  });
                  return true;
               }
            }
            catch(e0:*) { trace("LOCAL get_my_char hook error: " + e0); }
            if(!triedLocal) {
               dat_loader.load_char(param1,loaded_body,param3);
            }
         }
         return true;
      }"""
if old not in t:
    print('NOT FOUND')
    # debug
    import sys; sys.exit(1)
p2 = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\CharLoader.as")
p2.parent.mkdir(parents=True, exist_ok=True)
p2.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
