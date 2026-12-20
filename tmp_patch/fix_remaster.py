from pathlib import Path
# Fix BodyBuilder remaster color
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\character\BodyBuilder.as")
t = p.read_text(encoding='utf-8')
t2 = t.replace('body.cld.set_colour("ffcc99",int("0xffcc99"));', 'body.cld.set_colour("ffcc99",int("0xf6c9a4"));', 1)
if t2 == t:
    print('NOT FOUND')
else:
    p.write_text(t2, encoding='utf-8', newline='\n')
    print('fixed')

# Fix wizard remaster colors
p = Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts\com\bitstrips\builder\BodyBuilderWizard.as")
t = p.read_text(encoding='utf-8')
old = 'colours = [15983070,16764057,14467743,13407847,9001789];'
new = 'colours = [16769476,16173476,14985085,13009750,9262372];'
if old in t:
    p.write_text(t.replace(old,new,1), encoding='utf-8', newline='\n')
    print('fixed wizard')
else:
    print('wizard not found', 'has new?', new in t)
