from pathlib import Path
# Check current BodyBuilderWizard for colour array
p=Path('tmp_patch/avatar_bridge_patch/scripts/com/bitstrips/builder/BodyBuilderWizard.as')
t=p.read_text(encoding='utf-8',errors='ignore')
for line in t.splitlines():
    if 'colours = [' in line and '1598' in line or '16769476' in line:
        print(line.strip()[:260])
# also check original/remaster expected
# BodyBuilder in avatar_bridge_patch
p2=Path('tmp_patch/avatar_bridge_patch/scripts/com/bitstrips/character/BodyBuilder.as')
for line in p2.read_text(encoding='utf-8',errors='ignore').splitlines():
    if 'ffcc99' in line and 'cld.set_colour' in line:
        print('BB:', line.strip())
# Head in patch
p3=Path('tmp_patch/avatar_bridge_patch/scripts/com/bitstrips/character/Head.as')
t3=p3.read_text(encoding='utf-8',errors='ignore')
for n in ['cld.set_colour("ffcc99",16173476);','cld.set_colour("926715",7160874);']:
    print('HEAD', n[:40], n in t3)
