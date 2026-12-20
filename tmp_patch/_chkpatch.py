from pathlib import Path
base=Path(r"C:\Users\Matutadidi A.Kivova\Downloads\POGRAMAS\Bitstrips-Assets\tmp_patch\avatar_bridge_patch\scripts")
for name in ['com/bitstrips/core/Remote.as','com/bitstrips/character/CharLoader.as','com/bitstrips/character/BodyBuilder.as','com/bitstrips/builder/BodyBuilderUI.as']:
    p=base/name
    t=p.read_text(encoding='utf-8',errors='ignore')
    checks=[]
    if 'Remote.as' in name:
        checks=[('local base', '/rede-social-dev/bitstrips/' in t), ('save bridge', 'bitstrips_avatar.php?action=save' in t), ('load bridge', 'bitstrips_avatar.php?action=load' in t)]
    elif 'CharLoader.as' in name:
        checks=[('save_char_data', 'save_char_data(bid, ver, obj)' in t), ('no dat_loader.chars', 'dat_loader.chars' not in t)]
    elif 'BodyBuilder.as' in name:
        checks=[('saveHeadId', 'saveHeadId' in t), ('isNewAvatar', 'isNewAvatar' in t)]
    elif 'BodyBuilderUI.as' in name:
        checks=[('auto advanced', 'open Advanced directly' in t)]
    print(name, checks)
