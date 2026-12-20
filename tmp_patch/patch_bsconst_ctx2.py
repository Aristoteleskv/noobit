from pathlib import Path
# Fix BSConstants patch - use actual structure
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\BSConstants.as")
src = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\char_scripts\scripts\com\bitstrips\BSConstants.as")
t = src.read_text(encoding='utf-8')
old = """   public final class BSConstants
   {"""
new = """   public final class BSConstants
   {
      
      public static var RS_SEX:String = "";
      
      public static var RS_AGE:int = 0;
      
      public static var RS_NAME:String = "";"""
if old not in t:
    print('not found')
    # debug
    idx=t.find('class BSConstants')
    print(repr(t[idx:idx+80]))
    raise SystemExit(1)
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
print('ok')
