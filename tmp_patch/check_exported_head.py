from pathlib import Path
for name in ['fix_head_export/scripts/com/bitstrips/character/Head.as','fix_head_export_cb/scripts/com/bitstrips/character/Head.as']:
    p=Path(r'C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets/tmp_patch')/name
    t=p.read_text(encoding='utf-8',errors='ignore')
    needles=['set_colour("ffcc99"','set_colour("926715"','16173476','7160874','_blink_timer','mouth_scale_x','lip_sync','becouse_param']
    print('==',name)
    for n in needles:
        hit = n in t
        print(' ',hit,'\t',n)
