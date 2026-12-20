from pathlib import Path
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\CharLoader.as")
t = p.read_text(encoding='utf-8')
old = """                   remote.get_my_char(uint(param1), function(obj:Object):void {
                      trace("LOCAL get_my_char loaded for " + param1);
                      try {
                         dat_loader.chars[param1] = obj;
                         if(obj[\"body_id\"]) { dat_loader.chars[String(obj[\"body_id\"])] = obj; }
                      } catch(e:*) { }
                      self.loaded_body(obj);
                   }, function(err:*):void {"""
# normalize by checking
if old not in t:
    # try to locate by markers
    start = t.find('remote.get_my_char(uint(param1), function(obj:Object):void {')
    end = t.find('}, function(err:*):void {', start)
    if start == -1 or end == -1:
        print('NOT FOUND')
        raise SystemExit(1)
    old = t[start:end+len('}, function(err:*):void {')]
    print('found by markers')
new = """                   remote.get_my_char(uint(param1), function(obj:Object):void {
                      trace("LOCAL get_my_char loaded for " + param1);
                      try {
                         var bid:String = String(param1);
                         if (obj) {
                            if (obj["body_id"]) { bid = String(obj["body_id"]); }
                            else { obj["body_id"] = bid; }
                            var ver:int = 0;
                            try { if (obj["char_id_version"] != undefined) ver = int(obj["char_id_version"]); } catch(_ve:*) {}
                            dat_loader.save_char_data(bid, ver, obj);
                            if (String(param1) != bid) { dat_loader.save_char_data(String(param1), ver, obj); }
                         }
                      } catch(e:*) { trace("local save_char_data err:"+e); }
                      self.loaded_body(obj);
                   }, function(err:*):void {"""
p.write_text(t.replace(old, new), encoding='utf-8', newline='\n')
print('ok')
