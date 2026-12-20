from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\core\Remote.as")
t = p.read_text(encoding='utf-8')
old = """      public function Remote(param1:String = "", param2:String = "", param3:uint = 0)
      {
         super();
         if(Boolean(param3) || param1.substr(0,4) == "file")
         {
            BSConstants.URL = "staging." + BSConstants.DOMAIN;
            if(BSConstants.STAGING == false && param3 == 2)
            {
               BSConstants.URL = "local." + BSConstants.DOMAIN;
               BSConstants.TESTING_PF = "_testing";
            }
         }
         base_url = "http://" + BSConstants.URL + "/";
         trace("\t Done init Remote -- base_url: " + base_url + ", Asset URL: " + asset_url + " -- " + param1);
         code = param2;
         var _loc4_:int = 4 * 60 * 1000;
         if(BSConstants.EDU == false)
         {
            _loc4_ = 10 * 60 * 1000;
         }
         save_timeout = new Timer(_loc4_,1);
         save_timeout.addEventListener(TimerEvent.TIMER,save_timeout_event);
      }"""
if old not in t:
    print('NOT FOUND')
    # debug
    idx=t.find('public function Remote(')
    print(idx)
    print(t[idx:idx+400])
    raise SystemExit(1)
new = r"""      public function Remote(param1:String = "", param2:String = "", param3:uint = 0)
      {
         super();
         if(Boolean(param3) || param1.substr(0,4) == "file")
         {
            BSConstants.URL = "staging." + BSConstants.DOMAIN;
            if(BSConstants.STAGING == false && param3 == 2)
            {
               BSConstants.URL = "local." + BSConstants.DOMAIN;
               BSConstants.TESTING_PF = "_testing";
            }
         }
         // Local/noop mode: keep everything same-origin (never hit bitstripsforschools.com).
         base_url = "/rede-social-dev/bitstrips/";
         this.local = true;
         trace("\t Done init Remote -- base_url: " + base_url + ", Asset URL: " + asset_url + " -- " + param1);
         code = param2;
         var _loc4_:int = 4 * 60 * 1000;
         if(BSConstants.EDU == false)
         {
            _loc4_ = 10 * 60 * 1000;
         }
         save_timeout = new Timer(_loc4_,1);
         save_timeout.addEventListener(TimerEvent.TIMER,save_timeout_event);
      }"""
p.write_text(t.replace(old,new), encoding='utf-8', newline='\n')
print('ok')
