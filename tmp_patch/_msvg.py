from pathlib import Path, PurePosixPath
import json,re
root=Path(r'C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets/migration/charbuilder/assets/head_new_sprites_svg')
out={}
for d in root.iterdir():
    if not d.is_dir(): continue
    m=re.search(r'_(cranium_art\d+|eye_art\d+|mouth_art\d+|nose_art\d+|hair_front_art\d+|hair_back_art\d+|beard_art\d+|moustache_art\d+|brow_L_art\d+|brow_R_art\d+|eyelid_L_art\d+|eyelid_R_art\d+|pupil_L_art\d+|pupil_R_art\d+|eyelash_L_art\d+|eyelash_R_art\d+|glasses_art\d+|hat_art\d+|jaw_art\d+|detail_L_art\d+|detail_R_art\d+|detail_T_art\d+|goatee_art\d+|detail_E_L_art\d+|detail_E_R_art\d+|earring_L_art\d+|earring_R_art\d+|forehead_art\d+)$', d.name)
    if not m: continue
    name=m.group(1)
    frames={}
    for f in d.rglob('*.svg'):
        try: n=int(f.stem)
        except: continue
        frames[n]='/migration/charbuilder/assets/head_new_sprites_svg/'+str(PurePosixPath(f.relative_to(root)))
    if frames:
        out[name]=[frames[k] for k in sorted(frames)]
cats={}
for k in out:
    base=re.sub(r'_art\d+$','',k); cats[base]=cats.get(base,0)+1
Path(r'C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets/migration/charbuilder/native/manifest.json').write_text(json.dumps({'categories':cats,'arts':out},ensure_ascii=False),encoding='utf-8')
print('ok', len(out), 'cats', len(cats))
