from pathlib import Path
js = r"""
const MANIFEST_URL = './manifest.json';
const $ = (id) => document.getElementById(id);
const avatar = $('avatar');
const statusEl = $('status');
const jsonOut = $('jsonOut');

const CATS = ['cranium','jaw','eye','mouth','nose','hair_front','hair_back','beard','moustache','glasses','hat','forehead','detail_L'];
const state = {
  cranium:'cranium_art1', jaw:'jaw_art1', eye:'eye_art1', mouth:'mouth_art1', nose:'nose_art1',
  hair_front:'hair_front_art1', hair_back:'hair_back_art1', beard:null, moustache:null, glasses:null, hat:null, forehead:null, detail_L:null,
  skinColor:'#f6c9a4', hairColor:'#6d442a', lineColor:'#2c2019', exprFrame:1, autoBlink:true, blinking:false
};

let manifest = {arts:{}, categories:{}};
const cache = new Map();

function artFrames(name){ return (manifest.arts[name] || []); }
function artCount(base){ return (manifest.categories[base] || 0); }
function artName(base,n){ return base + '_art' + n; }
function clamp(n,a,b){ return Math.max(a, Math.min(b,n)); }

async function loadText(url){
  if(cache.has(url)) return cache.get(url);
  const r = await fetch(url, {cache:'no-store'});
  const t = await r.text();
  cache.set(url,t);
  return t;
}

function colorizeSvg(svgText, {skin, hair, line}){
  // Base shapes are exported white-filled; recolor by role heuristics.
  // Skin targets: cranium/jaw/nose/ear/forehead/cheek/chin
  let out = svgText;
  // Replace white fills with a marker then apply role color at layer level.
  out = out.replace(/fill="#ffffff"/ig, 'fill="__FILL__"');
  out = out.replace(/fill="#FFFFFF"/g, 'fill="__FILL__"');
  // some shapes have no fill attr but use white in style; leave as-is
  // line/stroke recolor (usually black-ish strokes not common in these sprites, but handle)
  out = out.replace(/stroke="#2c2019"/ig, `stroke="${line}"`);
  out = out.replace(/stroke="#000000"/ig, `stroke="${line}"`);
  return out;
}

function applyFill(svgText, color){
  return svgText.replace(/fill="__FILL__"/g, `fill="${color}"`).replace(/fill="#ffffff"/ig, `fill="${color}"`);
}

function frameFor(base){
  const frames = artFrames(state[base]);
  if(!frames.length) return null;
  // eyes/mouth have expression frames. others usually 1-3.
  if(base === 'mouth') return frames[clamp(state.exprFrame-1,0,frames.length-1)];
  if(base === 'eye') {
    // 1..5 map: 1 normal,2 half,3 closed,4 look,5 squint-ish; blink uses closed/half
    const idx = state.blinking ? 2 : 0; // 3rd frame closed, 1st normal
    return frames[clamp(idx,0,frames.length-1)];
  }
  return frames[0];
}

async function render(){
  avatar.innerHTML = '';
  const skin = state.skinColor;
  const hair = state.hairColor;
  const line = state.lineColor;

  const order = [
    ['hair_back', hair],
    ['cranium', skin],
    ['jaw', skin],
    ['ear', skin],
    ['forehead', skin],
    ['cheek', skin],
    ['nose', skin],
    ['mouth', '#c96a6a'],
    ['eye', '#ffffff'],
    ['pupil', '#4b7ab8'],
    ['brow', hair],
    ['eyelash', line],
    ['beard', hair],
    ['moustache', hair],
    ['goatee', hair],
    ['hair_front', hair],
    ['detail_L', line],
    ['detail_T', line],
    ['glasses', '#7aa7c7'],
    ['hat', '#55606f'],
  ];

  // base container positioning: exported sprites are cropped; we approximate by centering on a common canvas.
  // We'll stack SVGs using their own viewBox sizes and position by a simple anchor box.
  const box = document.createElement('div');
  box.style.position='absolute'; box.style.left='0'; box.style.top='0'; box.style.width='100%'; box.style.height='100%';
  avatar.appendChild(box);

  for(const [base, color] of order){
    if(!(base in state) && !['ear','pupil','brow','eyelash','cheek','goatee'].includes(base)) continue;
    let art = state[base];
    // optional categories: skip if null
    if(art === null) continue;
    // categories not in selects: try defaults
    if(!art && ['ear','pupil','brow','eyelash','cheek','goatee'].includes(base)){
      // pick art1 if exists
      const n = artName(base,1);
      if(artFrames(n).length) art = n; else continue;
    }
    if(!art) continue;
    const url = frameFor(base) || (artFrames(art)[0] || null);
    if(!url) continue;
    try{
      let svg = await loadText(url);
      svg = colorizeSvg(svg,{skin,hair,line});
      svg = applyFill(svg, color);
      // normalize svg to fill container
      svg = svg.replace(/<svg([^>]*)>/i, (m,attrs)=>{
        // force width/height 100%
        let a = attrs.replace(/\swidth="[^"]+"/i,'').replace(/\sheight="[^"]+"/i,'');
        if(!/preserveAspectRatio=/.test(a)) a += ' preserveAspectRatio="xMidYMid meet"';
        return `<svg${a} width="100%" height="100%">`;
      });
      const wrap = document.createElement('div');
      wrap.className='layer';
      wrap.dataset.layer=base;
      wrap.innerHTML = svg;
      // small manual offsets for better composition
      const offsets = {
        hair_back:[0,-10], cranium:[0,20], jaw:[0,70], nose:[0,58], mouth:[0,95], eye:[0,45], hair_front:[0,0], beard:[0,78], moustache:[0,82], glasses:[0,42], hat:[0,-20], forehead:[0,18], detail_L:[0,40]
      };
      const o = offsets[base] || [0,0];
      wrap.style.transform = `translate(${o[0]}px, ${o[1]}px)`;
      box.appendChild(wrap);
    }catch(e){ console.warn('layer fail', base, url, e); }
  }

  jsonOut.textContent = JSON.stringify({
    source:'native-html5-preview',
    note:'preview; not full SWF parity yet',
    state
  }, null, 2);
  statusEl.textContent = 'Renderizado. Camadas: ' + box.children.length + ' | assets: ' + Object.keys(manifest.arts).length + ' artes.';
}

function fillSelect(id, base, allowNone=false){
  const sel=$(id); if(!sel) return;
  sel.innerHTML='';
  if(allowNone){ const o=document.createElement('option'); o.value=''; o.textContent='(nenhum)'; sel.appendChild(o); }
  const n = artCount(base);
  for(let i=1;i<=n;i++){
    const o=document.createElement('option'); o.value=artName(base,i); o.textContent=base+' '+i; sel.appendChild(o);
  }
  sel.value = state[base] || '';
  sel.addEventListener('change', ()=>{ state[base]=sel.value||null; render(); });
}

function randomPick(base, allowNone=false){
  const n=artCount(base); if(!n) return null;
  if(allowNone && Math.random()<0.25) return null;
  return artName(base, 1+Math.floor(Math.random()*n));
}

function wire(){
  fillSelect('cranium','cranium');
  fillSelect('jaw','jaw');
  fillSelect('eye','eye');
  fillSelect('mouth','mouth');
  fillSelect('nose','nose');
  fillSelect('hair_front','hair_front');
  fillSelect('hair_back','hair_back');
  fillSelect('beard','beard',true);
  fillSelect('moustache','moustache',true);
  fillSelect('glasses','glasses',true);
  fillSelect('hat','hat',true);
  fillSelect('forehead','forehead',true);
  fillSelect('detail_L','detail_L',true);
  $('skinColor').addEventListener('input',e=>{state.skinColor=e.target.value;render();});
  $('hairColor').addEventListener('input',e=>{state.hairColor=e.target.value;render();});
  $('lineColor').addEventListener('input',e=>{state.lineColor=e.target.value;render();});
  $('exprFrame').addEventListener('input',e=>{state.exprFrame=+e.target.value;$('exprVal').textContent=String(state.exprFrame);render();});
  $('autoBlink').addEventListener('change',e=>{state.autoBlink=e.target.checked;});
  $('btnRandom').addEventListener('click',()=>{ for(const b of CATS){ state[b]=randomPick(b, ['beard','moustache','glasses','hat','forehead','detail_L'].includes(b)); const sel=$(b); if(sel) sel.value=state[b]||''; } render(); });
  $('btnBlink').addEventListener('click', async ()=>{ state.blinking=true; await render(); setTimeout(async()=>{state.blinking=false; await render();}, 140); });
  $('btnExport').addEventListener('click',()=>{ navigator.clipboard?.writeText(jsonOut.textContent); statusEl.textContent='JSON copiado para a área de transferência.'; });
  $('btnReset').addEventListener('click',()=>{ Object.assign(state,{cranium:'cranium_art1',jaw:'jaw_art1',eye:'eye_art1',mouth:'mouth_art1',nose:'nose_art1',hair_front:'hair_front_art1',hair_back:'hair_back_art1',beard:null,moustache:null,glasses:null,hat:null,forehead:null,detail_L:null,skinColor:'#f6c9a4',hairColor:'#6d442a',lineColor:'#2c2019',exprFrame:1,autoBlink:true,blinking:false}); syncInputs(); render(); });
}

function syncInputs(){
  for(const b of CATS){ const sel=$(b); if(sel) sel.value=state[b]||''; }
  $('skinColor').value=state.skinColor; $('hairColor').value=state.hairColor; $('lineColor').value=state.lineColor; $('exprFrame').value=state.exprFrame; $('exprVal').textContent=String(state.exprFrame); $('autoBlink').checked=state.autoBlink;
}

function startBlinkLoop(){
  async function loop(){
    if(state.autoBlink && !state.blinking){
      state.blinking=true; await render();
      setTimeout(async()=>{ state.blinking=false; await render(); }, 120);
    }
    const next = 1800 + Math.random()*2600;
    setTimeout(loop, next);
  }
  setTimeout(loop, 1800);
}

async function main(){
  try{
    const r = await fetch(MANIFEST_URL,{cache:'no-store'});
    manifest = await r.json();
    wire(); syncInputs(); await render(); startBlinkLoop();
  }catch(e){
    statusEl.textContent = 'Falha ao carregar manifesto: ' + e;
    console.error(e);
  }
}
main();
"""
Path('migration/charbuilder/native/app.js').write_text(js, encoding='utf-8', newline='\n')
print('ok')
