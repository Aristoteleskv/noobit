from pathlib import Path

path = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\noop_auth_patch\scripts\com\bitstrips\core\Remote.as')
t = path.read_text(encoding='utf-8')

old = '''      public function username_check(param1:String, param2:Function) : void
      {
         trace("LOCAL PATCH username_check: " + param1);
         try
         {
            param2({
               "username":param1,
               "used":0
            });
         }
         catch(e:*)
         {
            trace("LOCAL PATCH username_check callback error: " + e);
         }
      }'''
new = r'''      private function _auth_bridge(action:String, params:Object, cb:Function) : void
      {
         var loader:URLLoader = new URLLoader();
         var req:URLRequest = new URLRequest("http://127.0.0.1:876/api/bitstrips_auth.php?action=" + action + "&format=vars");
         req.method = URLRequestMethod.POST;
         var vars:URLVariables = new URLVariables();
         for (var k:String in params)
         {
            vars[k] = params[k];
         }
         vars["action"] = action;
         req.data = vars;
         loader.addEventListener(Event.COMPLETE, function(e:Event):void
         {
            try
            {
               var v:URLVariables = new URLVariables(String(loader.data));
               cb(v);
            }
            catch(err:*)
            {
               trace("LOCAL AUTH bridge parse error: " + err + " data=" + loader.data);
               cb({"ok":"0","error":String(err)});
            }
         });
         loader.addEventListener(IOErrorEvent.IO_ERROR, function(e:IOErrorEvent):void
         {
            trace("LOCAL AUTH bridge IO error: " + e);
            cb({"ok":"0","error":"io_error"});
         });
         loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR, function(e:SecurityErrorEvent):void
         {
            trace("LOCAL AUTH bridge security error: " + e);
            cb({"ok":"0","error":"security_error"});
         });
         try
         {
            loader.load(req);
         }
         catch(e:*)
         {
            trace("LOCAL AUTH bridge load error: " + e);
            cb({"ok":"0","error":String(e)});
         }
      }

      public function username_check(param1:String, param2:Function) : void
      {
         trace("BRIDGE username_check: " + param1);
         _auth_bridge("username_check",{"username":param1},function(v:Object):void
         {
            var used:int = 0;
            try
            {
               used = int(v["used"]);
            }
            catch(e:*)
            {
               used = 0;
            }
            try
            {
               param2({
                  "username":param1,
                  "used":used
               });
            }
            catch(e:*)
            {
               trace(e);
            }
         });
      }'''
if old not in t:
    print('NOT FOUND username_check')
    raise SystemExit(1)
t = t.replace(old, new)

old = '''      public function email_check(param1:String, param2:Function) : void
      {
         trace("LOCAL PATCH email_check: " + param1);
         try
         {
            param2({
               "email":param1,
               "used":0
            });
         }
         catch(e:*)
         {
            trace("LOCAL PATCH email_check callback error: " + e);
         }
      }'''
new = r'''      public function email_check(param1:String, param2:Function) : void
      {
         trace("BRIDGE email_check: " + param1);
         _auth_bridge("email_check",{"email":param1},function(v:Object):void
         {
            var used:int = 0;
            try
            {
               used = int(v["used"]);
            }
            catch(e:*)
            {
               used = 0;
            }
            try
            {
               param2({
                  "email":param1,
                  "used":used
               });
            }
            catch(e:*)
            {
               trace(e);
            }
         });
      }'''
if old not in t:
    print('NOT FOUND email_check')
    raise SystemExit(1)
t = t.replace(old, new)

old = '''      public function new_user(param1:String, param2:String, param3:String, param4:Function) : void
      {
         trace("LOCAL PATCH new_user: " + param1 + " " + param2);
         this.code = "local";
         try
         {
            param4([1,"local"]);
         }
         catch(e:*)
         {
            trace("LOCAL PATCH new_user callback error: " + e);
         }
      }'''
new = r'''      public function new_user(param1:String, param2:String, param3:String, param4:Function) : void
      {
         trace("BRIDGE new_user: " + param1 + " " + param2);
         var self:Remote = this;
         _auth_bridge("register",{"username":param1,"email":param2,"password":param3,"nome":param1},function(v:Object):void
         {
            var ok:* = v["ok"];
            var uid:int = 1;
            var code:String = "local";
            try
            {
               if(v["user_id"] != undefined && String(v["user_id"]) != "")
               {
                  uid = int(v["user_id"]);
               }
            }
            catch(e:*)
            {
            }
            try
            {
               if(v["code"] != undefined && String(v["code"]) != "")
               {
                  code = String(v["code"]);
               }
            }
            catch(e2:*)
            {
            }
            if(String(ok) == "1" || String(ok) == "true")
            {
               self.code = code;
               self.bs_user_id = uid;
               try
               {
                  param4([uid,code]);
               }
               catch(e3:*)
               {
                  trace("LOCAL PATCH new_user callback error: " + e3);
               }
            }
            else
            {
               trace("BRIDGE new_user failed: " + v["error"]);
               // fallback local so builder remains usable offline
               self.code = "local";
               try
               {
                  param4([1,"local"]);
               }
               catch(e4:*)
               {
                  trace("LOCAL PATCH new_user fallback error: " + e4);
               }
            }
         });
      }'''
if old not in t:
    print('NOT FOUND new_user')
    raise SystemExit(1)
t = t.replace(old, new)

path.write_text(t, encoding='utf-8', newline='\n')
print('ok')
