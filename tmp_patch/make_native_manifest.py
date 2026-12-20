from pathlib import Path, PurePosixPath
import json, re
root = Path(r'C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets/migration/charbuilder/assets/head_new_sprites')
items = {}
for d in root.iterdir():
    if not d.is_dir():
        continue
    m = re.search(r'_(cranium_art\d+|eye_art\d+|mouth_art\d+|nose_art\d+|hair_front_art\d+|hair_back_art\d+|beard_art\d+|moustache_art\d+|brow_L_art\d+|brow_R_art\d+|eyelid_L_art\d+|eyelid_R_art\d+|pupil_L_art\d+|pupil_R_art\d+|eyelash_L_art\d+|eyelash_R_art\d+|glasses_art\d+|hat_art\d+|jaw_art\d+|detail_L_art\d+|detail_R_art\d+|detail_T_art\d+|goatee_art\d+)$', d.name)
    if not m:
        continue
    name = m.group(1)
    frames = []
    for f in d.rglob('*.png'):
        frames.append(str(PurePosixPath(f.relative_to(root))))
    frames.sort(key=lambda x: (len(x), x))
    items.setdefault(name, []).extend(frames)
out = {k: sorted(v) for k, v in items.items()}
dst = Path(r'C:/Users/Matutadidi A.Kivova/Downloads/POGRAMAS/Bitstrips-Assets/migration/charbuilder/native')
dst.mkdir(parents=True, exist_ok=True)
(dst/'manifest.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
print('arts', len(out))
for k in sorted(out)[:20]:
    print(k, len(out[k]))
