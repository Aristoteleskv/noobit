import re, json
p='Character Builder/scripts/com/bitstrips/ui/ArtLibrary.as'
s=open(p,encoding='utf-8').read()

def extract_obj(name):
    i=s.find('const %s:Object = {'%name)
    if i<0: i=s.find('var %s:Object = {'%name)
    assert i>=0, name
    start=s.index('{', i)
    depth=0; in_str=False; esc=False
    for j in range(start,len(s)):
        c=s[j]
        if in_str:
            if esc: esc=False
            elif c=='\\': esc=True
            elif c=='"': in_str=False
            continue
        if c=='"': in_str=True
        elif c=='{': depth+=1
        elif c=='}':
            depth-=1
            if depth==0:
                return s[start:j+1]
    raise RuntimeError(name)

cuts=json.loads(extract_obj('cuts'))
styles=json.loads(extract_obj('styles'))

# curated wiz swap lists from get_swap_list
i=s.find('public function get_swap_list')
j=s.find('return _loc8_;', i)
block=s[i:j]
m=re.search(r'_loc6_ = (\{.*?\});\s*_loc7_ =', block, re.S)
assert m, 'swap list'
swap=json.loads(m.group(1))
# note: JSON requires quoted keys - they are quoted in AS object
out={'cuts':cuts,'styles':styles,'wiz_swap':swap,'wiz_map':{'wiz4':'head','wiz5':'hairstyle','wiz6':'nose','wiz7':'eyes','wiz8':'eyebrows','wiz9':'mouth'}}
open('charbuilder/art_library.json','w',encoding='utf-8').write(json.dumps(out,indent=1))
print('cuts',len(cuts),'styles',len(styles),'wiz_swap',list(swap.keys()))
for k,v in swap.items(): print(' ',k, 'sexes',list(v.keys()), 'counts',[len(v[x]) for x in v])
