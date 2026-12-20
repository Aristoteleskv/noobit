from pathlib import Path

root = Path(r'C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets')
p = root / 'tmp_patch/noop_auth_patch_cb/scripts/com/bitstrips/core/Remote.as'
t = p.read_text(encoding='utf-8')

repls = []

repls.append((
"""      public function username_check(param1:String, param2:Function) : void
      {
         var _loc3_:Responder = new Responder(param2,onError);
         trace("Username check: " + param1 + " " + param2);
         check_connection();
         log_call("username_check",param1);
         _connection.call("UserService.username_check",_loc3_,param1);
      }""",
"""      public function username_check(param1:String, param2:Function) : void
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
      }"""
))

repls.append((
"""      public function email_check(param1:String, param2:Function) : void
      {
         var _loc3_:Responder = new Responder(param2,onError);
         trace("email check: " + param1 + " " + param2);
         check_connection();
         log_call("email_check",param1);
         _connection.call("UserService.email_check",_loc3_,param1);
      }""",
"""      public function email_check(param1:String, param2:Function) : void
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
      }"""
))

repls.append((
"""      public function new_user(param1:String, param2:String, param3:String, param4:Function) : void
      {
         var _loc5_:Responder = new Responder(param4,onError);
         trace("New user: " + param1 + " " + param4);
         check_connection();
         log_call("make_new_user",[param1,param2,param3]);
         _connection.call("UserService.make_new_user",_loc5_,param1,param2,param3);
      }""",
"""      public function new_user(param1:String, param2:String, param3:String, param4:Function) : void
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
      }"""
))

for old, new in repls:
    if old not in t:
        print('MISS')
        raise SystemExit(1)
    t = t.replace(old, new)
p.write_text(t, encoding='utf-8', newline='\n')
print('remote patched')

# Signup.as
p = root / 'tmp_patch/noop_auth_patch_cb/scripts/com/bitstrips/ui/Signup.as'
t = p.read_text(encoding='utf-8')
old = """      private function joined(param1:Object) : void
      {
         var _loc2_:* = undefined;
         if(param1 != 0)
         {
            trace("They joined!" + param1[0] + " " + param1[1]);
            remote.code = param1[1];
            _loc2_ = ExternalInterface.call("set_auth_cookie",param1[1]);
            trace("set_auth val: " + _loc2_);
            set_id(param1[0]);
         }
         else
         {
            trace("Error...");
            ui.pen_name_mc.visible = false;
            ui.username_error.text = "an error occured, please try again";
            ui.username_error.visible = true;
            set_all(true);
         }
      }"""
new = """      private function joined(param1:Object) : void
      {
         var _loc2_:* = undefined;
         if(param1 != 0)
         {
            trace("They joined!" + param1[0] + " " + param1[1]);
            remote.code = param1[1];
            try
            {
               if(ExternalInterface.available)
               {
                  _loc2_ = ExternalInterface.call("set_auth_cookie",param1[1]);
                  trace("set_auth val: " + _loc2_);
               }
            }
            catch(e:*)
            {
               trace("LOCAL PATCH: set_auth_cookie skipped: " + e);
            }
            set_id(param1[0]);
         }
         else
         {
            trace("Error...");
            ui.pen_name_mc.visible = false;
            ui.username_error.text = "an error occured, please try again";
            ui.username_error.visible = true;
            set_all(true);
         }
      }"""
if old not in t:
    print('MISS signup')
    raise SystemExit(1)
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('signup patched')

# BitStrips.as
p = root / 'tmp_patch/noop_auth_patch_cb/scripts/com/bitstrips/BitStrips.as'
t = p.read_text(encoding='utf-8')
old = """            remote = new Remote(_url,code,_loc3_.testing);
            remote.bs_user_id = this.user_id;"""
new = """            // Local/offline mode: ensure a usable local user id when none is provided.
            if(this.user_id == 0 && BSConstants.EDU == false)
            {
               this.user_id = 1;
               if(code == "" || code == null)
               {
                  code = "local";
               }
            }
            remote = new Remote(_url,code,_loc3_.testing);
            remote.bs_user_id = this.user_id;"""
if old not in t:
    print('MISS bitstrips')
    raise SystemExit(1)
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('bitstrips patched')
