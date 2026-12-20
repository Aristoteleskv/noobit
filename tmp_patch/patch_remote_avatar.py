from pathlib import Path
path = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\noop_auth_patch\scripts\com\bitstrips\core\Remote.as")
t = path.read_text(encoding='utf-8')

old = '''      private function _auth_bridge(action:String, params:Object, cb:Function) : void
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
      }'''

new = r'''      private function _api_base() : String
      {
         // Prefer same-origin Apache path; serve.py also maps this path for local dev.
         return "/rede-social-dev/api/";
      }

      private function _api_post(url:String, params:Object, cb:Function) : void
      {
         var loader:URLLoader = new URLLoader();
         var req:URLRequest = new URLRequest(url);
         req.method = URLRequestMethod.POST;
         var vars:URLVariables = new URLVariables();
         for (var k:String in params)
         {
            vars[k] = params[k];
         }
         req.data = vars;
         loader.addEventListener(Event.COMPLETE, function(e:Event):void
         {
            try
            {
               cb(new URLVariables(String(loader.data)));
            }
            catch(err:*)
            {
               trace("LOCAL API parse error: " + err + " data=" + loader.data);
               cb({"ok":"0","error":String(err)});
            }
         });
         loader.addEventListener(IOErrorEvent.IO_ERROR, function(e:IOErrorEvent):void
         {
            trace("LOCAL API IO error: " + e);
            cb({"ok":"0","error":"io_error"});
         });
         loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR, function(e:SecurityErrorEvent):void
         {
            trace("LOCAL API security error: " + e);
            cb({"ok":"0","error":"security_error"});
         });
         try
         {
            loader.load(req);
         }
         catch(e:*)
         {
            trace("LOCAL API load error: " + e);
            cb({"ok":"0","error":String(e)});
         }
      }

      private function _auth_bridge(action:String, params:Object, cb:Function) : void
      {
         params["action"] = action;
         _api_post(_api_base() + "bitstrips_auth.php?action=" + action + "&format=vars", params, cb);
      }'''
assert old in t, "not found"
t = t.replace(old, new)

# save_char_v2
old2 = """      public function save_char_v2(param1:uint, param2:String, param3:Object, param4:uint, param5:ByteArray, param6:ByteArray, param7:ByteArray, param8:Function, param9:Function) : void
      {
         var _loc10_:Responder = new Responder(param8,param9);
         trace(\"Calling save_data: \" + param1 + \", \" + param2);
         this.error_callback = param9;
         check_connection();
         log_call(\"save_char_v2\",[param1,param2]);
         _connection.call(\"CharService.save_char\",_loc10_,code,param1,param2,param3,param4,param5,param6,param7);
      }"""
new2 = r"""      public function save_char_v2(param1:uint, param2:String, param3:Object, param4:uint, param5:ByteArray, param6:ByteArray, param7:ByteArray, param8:Function, param9:Function) : void
      {
         trace("LOCAL save_char_v2 -> rede-social-dev user=" + param1 + " name=" + param2);
         this.error_callback = param9;
         var charJson:String = "";
         try { charJson = com.adobe.serialization.json.JSON.encode(param3); }
         catch(e:*) { try { charJson = JSON.stringify(param3); } catch(e2:*) { charJson = String(param3); } }
         var thumb:String = "";
         try {
            if (param6 && param6.length > 0) { param6.position = 0; thumb = com.hurlant.util.Base64.encodeByteArray(param6); }
            else if (param5 && param5.length > 0) { param5.position = 0; thumb = com.hurlant.util.Base64.encodeByteArray(param5); }
         } catch(e3:*) { thumb = ""; }
         var self:Remote = this;
         _api_post(_api_base() + "bitstrips_avatar.php?action=save&format=vars", {
            "user_id":param1,
            "head_id":param2,
            "char_data":charJson,
            "thumb_png_b64":thumb
         }, function(v:Object):void {
            var ok:* = v["ok"];
            if (ok == 1 || ok == "1" || ok == true || ok == "true") {
               try { param8(String(param2 != "" ? param2 : String(param1))); } catch(cbErr:*) { trace(cbErr); }
            } else {
               try { if (param9 != null) param9(v["error"] ? String(v["error"]) : "save_failed"); } catch(cbErr2:*) { trace(cbErr2); }
            }
         });
      }"""
if old2 not in t:
    print('save_char_v2 not found')
else:
    t = t.replace(old2, new2)
    print('save_char_v2 patched')

# save_new_char_v2
old3 = """      public function save_new_char_v2(param1:uint, param2:String, param3:Object, param4:uint, param5:ByteArray, param6:ByteArray, param7:ByteArray, param8:Function, param9:Function) : void
      {
         var _loc10_:Responder = new Responder(param8,param9);
         trace(\"Calling save_data: \" + param1 + \", \" + param2);
         this.error_callback = param9;
         check_connection();
         log_call(\"save_new_char_v2\",[param1,param2]);
         _connection.call(\"CharService.save_new_char\",_loc10_,code,param1,param2,param3,param4,param5,param6,param7);
      }"""
new3 = r"""      public function save_new_char_v2(param1:uint, param2:String, param3:Object, param4:uint, param5:ByteArray, param6:ByteArray, param7:ByteArray, param8:Function, param9:Function) : void
      {
         // Same as save_char_v2 but new: store under logged-in user.
         trace("LOCAL save_new_char_v2 -> rede-social-dev user=" + param1 + " name=" + param2);
         save_char_v2(param1, param2, param3, param4, param5, param6, param7, param8, param9);
      }"""
if old3 not in t:
    print('save_new_char_v2 not found')
else:
    t = t.replace(old3, new3)
    print('save_new_char_v2 patched')

path.write_text(t, encoding='utf-8', newline='\n')
print('ok')
