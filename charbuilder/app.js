/* CharBuilder HTML5 port - uses original extracted SWF assets.
   - UI layout: original builderUI/wizardUI PNGs exported from CharBuilder.swf
   - Head art: original SVG sprite frames exported from head_new.swf (manifest-driven)
   - Behavior: wizard + advanced editing, colors, expression/blink, random/reset, save/load
*/
const $ = (id) => document.getElementById(id);
const statusEl = $('status');
const avatarMount = $('avatarMount');
const jsonOut = $('jsonOut');

const MANIFEST_URL = '../migration/charbuilder/native/manifest.json';

// Paletas exatas de ColourBoxes.as (5 boxes + caixa de gradiente).
const DEFAULTS = {
  skinColor: '#ffcc99',
  hairColor: '#926715',
  lineColor: '#4f453e',
  pupilColor: '#36a7e9',
  browColor: '#4f453e',
  shirtColor: '#fffffe',
  pantsColor: '#f5f5f5'
};

const SKIN_SWATCHES = ['#f3e1de','#ffcc99','#dcc29f','#cc9667','#895b3d'];
const HAIR_SWATCHES = ['#dfd1d0','#ece7a2','#926715','#b6523a','#3b302a'];
const BROW_SWATCHES = ['#666666','#84621a','#5a3425','#803928','#4f453e'];
const PUPIL_SWATCHES = ['#0099cc','#339966','#b07700','#6c3f20','#999999'];
const SHIRT_SWATCHES = ['#fffffe','#99ccff','#e1e100','#cc0033','#ff9999'];
const PANTS_SWATCHES = ['#f5f5f5','#3399cc','#006699','#828200','#66380f'];

const CATS = ['cranium','jaw','eye','pupil','eyebrow','eyelash','eyelid','ear','nose','mouth','hair_front','hair_back','beard','moustache','glasses','hat','forehead','cheek','detail_L','detail_T','detail_E'];
const EDITABLE = ['cranium','jaw','eye','pupil','eyebrow','mouth','nose','hair_front','hair_back','beard','moustache','glasses','hat','forehead','cheek','detail_L','detail_T','detail_E','eyelash','eyelid','ear'];

// Wizard steps mirror BodyBuilderWizard labels/order (simplified but faithful)
const WIZ_STEPS = [
  {id:'gender', label:'GENDER', type:'gender'},
  {id:'skin', label:'SKIN TONE', type:'color-skin'},
  {id:'head', label:'HEAD', type:'part', cat:'cranium'},
  {id:'hair', label:'HAIR', type:'part', cat:'hair_front'},
  {id:'brows', label:'BROWS', type:'part', cat:'brow'},
  {id:'eyes', label:'EYES', type:'part', cat:'eye'},
  {id:'nose', label:'NOSE', type:'part', cat:'nose'},
  {id:'mouth', label:'MOUTH', type:'part', cat:'mouth'},
  {id:'facial', label:'FACIAL HAIR', type:'part', cat:'beard'},
  {id:'extras', label:'EXTRAS', type:'part', cat:'glasses'},
  {id:'clothes', label:'CLOTHING', type:'clothes'},
  {id:'ready', label:'READY', type:'ready'}
];

// twips/20 placements from the original SWF (sprite 132/325).
const CAT_X = [9.7,71.05,132.7,194.2,255.7,317.2,378.7,440.15,501.65,563.15,624.6,686.0];
const WIZ_X = [69.2,114.7,160.2,205.75,251.25,296.8,342.3,387.8,433.35,478.85,524.35,570.45];

let manifest = {categories:{}, arts:{}};
let rawIndex = {}; // raw_parts_ui.json: category -> ordered art ids
// Map UI/state category -> raw_parts_ui.json key
const RAW_UI_CAT = {
  brow:'eyebrow', eyebrow:'eyebrow', moustache:'moustache', mustache:'moustache',
  hair_front:'hair_front', hair_back:'hair_back', cranium:'cranium', jaw:'jaw',
  eye:'eye', pupil:'pupil', eyelash:'eyelash', eyelid:'eyelid', ear:'ear', nose:'nose',
  mouth:'mouth', beard:'beard', glasses:'glasses', hat:'hat', forehead:'forehead',
  cheek:'cheek', detail_L:'detail_L', detail_T:'detail_T', detail_E:'detail_E'
};
function setStatus(msg, err=false){ statusEl.textContent = msg; statusEl.className = 'status' + (err?' err':''); }


const rawDataCache = new Map();
let renderSeq = 0;
let mode = 'wizard';
let wizIndex = 0;

const state = {
  name: 'Name',
  sex: 1, // 1 male, 2 female
  build: 1,
  height: 1,
  cranium:'cranium_art1', jaw:'jaw_art1', eye:'eye_art1', mouth:'mouth_art1', nose:'nose_art1',
  hair_front:'hair_front_art1', hair_back:'hair_back_art1',
  beard:null, moustache:null, glasses:null, hat:null, forehead:null,
  detail_L:null, detail_T:null, detail_E:null, cheek:null,
  brow:'brow_art1', pupil:'pupil_art1', eyelid:'eyelid_art1', eyelash:null, ear:'ear_art1', goatee:null, chin:null,
  shirt:'shirt02', pants:'pants05',
  skinColor:DEFAULTS.skinColor, hairColor:DEFAULTS.hairColor, lineColor:DEFAULTS.lineColor,
  pupilColor:DEFAULTS.pupilColor, browColor:DEFAULTS.browColor,
  shirtColor:DEFAULTS.shirtColor, pantsColor:DEFAULTS.pantsColor,
  exprFrame:1, autoBlink:true, blinking:false
};

function clamp(n,a,b){ return Math.max(a, Math.min(b,n)); }
function artFrames(name){ return manifest.arts[name] || []; }
function artCount(base){
  // Prefer raw parts index (complete semantic head pieces). Fallback to old manifest.
  const rk = RAW_UI_CAT[base] || base;
  if(rawIndex[rk] && rawIndex[rk].length) return rawIndex[rk].length;
  return manifest.categories[base] || 0;
}
function artName(base,n){
  const rk = RAW_UI_CAT[base] || base;
  if(rawIndex[rk] && rawIndex[rk].length) return rawIndex[rk][n-1] || rawIndex[rk][rawIndex[rk].length-1];
  return base + '_art' + n;
}
function naturalArtSort(arr){
  return arr.slice().sort((a,b)=>{
    const na=(String(a).match(/(\d+)/g)||[]).map(Number);
    const nb=(String(b).match(/(\d+)/g)||[]).map(Number);
    for(let i=0;i<Math.max(na.length,nb.length);i++){
      const da=na[i]??-1, db=nb[i]??-1;
      if(da!==db) return da-db;
    }
    return String(a).localeCompare(String(b));
  });
}
function artNames(base){
  const rk = RAW_UI_CAT[base] || base;
  if(rawIndex[rk] && rawIndex[rk].length) return naturalArtSort(rawIndex[rk]);
  const n = manifest.categories[base] || 0;
  const out=[]; for(let i=1;i<=n;i++) out.push(base+'_art'+i); return out;
}
function hasCat(base){ return artNames(base).length > 0 || Object.keys(manifest.arts).some(k=>k.startsWith(base+'_art')); }

const svgCache = new Map();
async function loadText(url){
  if(svgCache.has(url)) return svgCache.get(url);
  const r = await fetch(url, {cache:'force-cache'});
  if(!r.ok) throw new Error('Asset não encontrado: '+url);
  const t = await r.text();
  svgCache.set(url,t);
  return t;
}

async function loadRawCategory(cat){
  if(rawDataCache.has(cat)) return rawDataCache.get(cat);
  const r = await fetch(`../raw_parts/${cat}.json`, {cache:'force-cache'});
  if(!r.ok) throw new Error(`raw_parts/${cat}.json não encontrado`);
  const d = await r.json();
  rawDataCache.set(cat, d);
  return d;
}

function rawIds(cat){
  const rk = RAW_UI_CAT[cat] || cat;
  return rawIndex[rk] || rawIndex[cat] || [];
}
function rawFrames(cat, id){
  const d = rawDataCache.get(cat);
  return (d && d[id] && d[id].frames) || [];
}

function colorizeSvg(svgText, fillColor){
  let out = svgText;
  // Original exported shapes are white-filled; recolor to role color.
  out = out.replace(/fill="#ffffff"/ig, `fill="${fillColor}"`);
  out = out.replace(/fill="#FFFFFF"/g, `fill="${fillColor}"`);
  out = out.replace(/fill="__FILL__"/g, `fill="${fillColor}"`);
  // soften pure black strokes to line color when present
  out = out.replace(/stroke="#000000"/ig, `stroke="${state.lineColor}"`);
  return out;
}

// SVGs exported by ffdec have width/height but no viewBox, and a registration
// transform in the first <g>. Keep both so every part can be aligned by its
// original registration point instead of by the top-left of its own bounds.
function svgMeta(svg){
  const open = (svg.match(/<svg[^>]*>/i) || [''])[0];
  const w = parseFloat((open.match(/\bwidth="([\d.]+)/i) || [])[1]) || 100;
  const h = parseFloat((open.match(/\bheight="([\d.]+)/i) || [])[1]) || 100;
  const g = (svg.match(/<g[^>]*transform="matrix\(([^)]+)\)"/i) || [])[1];
  const p = g ? g.split(',').map(Number) : [1,0,0,1,0,0];
  return {w, h, tx:p[4] || 0, ty:p[5] || 0};
}

function normalizeSvg(svg){
  const m = svgMeta(svg);
  return svg.replace(/<svg([^>]*)>/i, (all, attrs) => {
    let a = attrs
      .replace(/\swidth="[^"]+"/i,'')
      .replace(/\sheight="[^"]+"/i,'');
    if(!/viewBox=/i.test(a)) a += ` viewBox="0 0 ${m.w} ${m.h}"`;
    if(!/preserveAspectRatio=/i.test(a)) a += ' preserveAspectRatio="xMidYMid meet"';
    return `<svg${a} width="100%" height="100%">`;
  });
}

function frameFor(base){
  const val = state[base];
  const name = (typeof val === 'string' && val) ? val : null;
  const frames = name ? artFrames(name) : [];
  if(!frames.length) return null;
  // Expression frames: mouth/eye/brow/eyelid use frame ranges; others default to frame 1
  if(base === 'mouth') {
    const idx = clamp(state.exprFrame-1, 0, frames.length-1);
    return frames[idx];
  }
  if(base === 'eye') {
    // blink uses closed-ish frame when available; frame 1 normal, frame 3 often closed
    const idx = state.blinking ? clamp(2,0,frames.length-1) : 0;
    return frames[idx];
  }
  if(base === 'brow_L' || base === 'brow_R' || base === 'brow') {
    const idx = clamp(Math.floor((state.exprFrame-1)/2), 0, frames.length-1);
    return frames[idx];
  }
  return frames[0];
}

function resolveArt(base){
  // direct selected
  if(state[base]) return state[base];
  // paired fallbacks
  if(base === 'brow_L' || base === 'brow_R') return state.brow || (artCount('brow') ? artName('brow',1) : null);
  if(base === 'pupil_L' || base === 'pupil_R') return artCount('pupil') ? artName('pupil',1) : null;
  if(base === 'eyelid_L' || base === 'eyelid_R') return artCount('eyelid') ? artName('eyelid',1) : null;
  if(base === 'eyelash_L' || base === 'eyelash_R') return artCount('eyelash') ? artName('eyelash',1) : null;
  if(base === 'ear_L' || base === 'ear_R') return artCount('ear') ? artName('ear',1) : null;
  if(base === 'cheek_L' || base === 'cheek_R') return artCount('cheek') ? artName('cheek',1) : null;
  if(base === 'detail_R') return state.detail_L;
  return null;
}

function frameForResolved(base){
  const art = resolveArt(base);
  if(!art) return null;
  const frames = artFrames(art);
  if(!frames.length) return null;
  if(base === 'mouth') return frames[clamp(state.exprFrame-1,0,frames.length-1)];
  if(base === 'eye' || base === 'eye_L' || base === 'eye_R') return frames[state.blinking ? clamp(2,0,frames.length-1) : 0];
  if(base.startsWith('brow')) return frames[clamp(Math.floor((state.exprFrame-1)/2),0,frames.length-1)];
  if(base.startsWith('eyelid')) return frames[state.blinking ? clamp(1,0,frames.length-1) : 0];
  return frames[0];
}

// Recolor an exported raw-parts snippet. Raw art uses #ffffff for the fill of
// the role group and #2c2019 for the original ink lines.
function recolorRaw(snippet, fill, line){
  return String(snippet)
    .replace(/fill="#ffffff"/gi, `fill="${fill}"`)
    .replace(/fill="#fafafa"/gi, `fill="${fill}"`)
    .replace(/stroke="#2c2019"/gi, `stroke="${line}"`);
}

function exprMapping(expr){
  // Mirrors Head.as set_expression (1-8). Returns 1-based expression/mouth_expression.
  const e = clamp(Number(expr)||1, 1, 8);
  switch(e){
    case 1: return {e:1, m:1};
    case 2: return {e:2, m:2};
    case 3: return {e:3, m:2};
    case 4: return {e:4, m:2};
    case 5: return {e:4, m:1};
    case 6: return {e:4, m:3};
    case 7: return {e:3, m:3};
    case 8: return {e:8, m:4}; // original clamps to 8 then sets 8/4
    default: return {e:1, m:1};
  }
}

function pickFrameForRaw(cat, n, artNameStr){
  if(!n) return 0;
  const ex = exprMapping(state.exprFrame);
  const e = ex.e; // 1-based
  const m = ex.m; // 1-based mouth expression
  const lipsync = 1;
  if(cat === 'mouth') {
    // PPData.get_frame: (mouth_expression-1)*4 + lipsync  (1-based)
    const fr = (m-1)*4 + lipsync;
    return clamp(fr-1, 0, n-1);
  }
  if(cat === 'cranium' || cat === 'hair_back' || cat === 'beard') {
    // Original: cranium frame = hairstyle*3 + expression (1-based in display list)
    // beard frame = beardstyle*3 + expression
    // hair_back frame = backstyle*3 + expression
    // Our raw exports store 12 frames (4*3) for cranium/hair_back and 9 for beards.
    const hairNum = parseInt(String(state.hair_front||'').match(/(\d+)/)?.[1]||'1',10) || 1;
    const beardNum = parseInt(String(state.beard||state.goatee||'').match(/(\d+)/)?.[1]||'1',10) || 1;
    const styleIdx = (cat==='beard') ? ((beardNum-1) % Math.max(1, Math.floor(n/3))) : ((hairNum-1) % Math.max(1, Math.floor(n/3)));
    const exprIdx = clamp(e-1, 0, 2); // 3 expression slots
    const fr = styleIdx*3 + exprIdx;
    return clamp(fr, 0, n-1);
  }
  if(cat === 'eye') {
    // PPData.get_frame returns expression for eye. Blink uses lids -> eyelid frames.
    // Eye art has 5 frames; expression 8 should clamp.
    if(state.blinking) return clamp(3, 0, n-1);
    return clamp(e-1, 0, n-1);
  }
  if(cat === 'eyelid') {
    // 4 frames: [1(open), ?, closed-ish, ...] use blink
    return state.blinking ? clamp(2, 0, n-1) : 0;
  }
  if(cat === 'eyelash') {
    // 10 frames. PPData: starts at 1, if expr>2 use expr-1, expr==8->4, lids override.
    let fr = 1;
    if(e > 2) fr = e - 1;
    if(e === 8) fr = 4;
    if(state.blinking) fr = 5; // lid closed variant
    return clamp(fr-1, 0, n-1);
  }
  if(cat === 'brow') {
    // 5 frames, driven by expression
    return clamp(e-1, 0, n-1);
  }
  // jaw/nose/hair_front/moustache/glasses/hat/forehead/ear/cheek/details: static by default
  return 0;
}

function defaultArtFor(cat){
  const ids = artNames(cat);
  return ids.length ? ids[0] : null;
}

function rawBBox(snippet){
  let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity;
  const re = /<g[^>]*transform="matrix\(([^)]+)\)"[^>]*>|<path[^>]*d="([^"]+)"[^>]*>/g;
  let m, cur=[1,0,0,1,0,0];
  while((m=re.exec(String(snippet)))){
    if(m[1]){ cur = m[1].split(',').map(Number); }
    else if(m[2]){
      const vals = (m[2].match(/[-+]?\d*\.?\d+/g)||[]).map(Number);
      for(let i=0;i+1<vals.length;i+=2){
        const x=vals[i], y=vals[i+1];
        const X = cur[0]*x + cur[2]*y + cur[4];
        const Y = cur[1]*x + cur[3]*y + cur[5];
        if(X<minX)minX=X; if(X>maxX)maxX=X; if(Y<minY)minY=Y; if(Y>maxY)maxY=Y;
      }
    }
  }
  return isFinite(minX) ? {minX,maxX,minY,maxY,w:maxX-minX,h:maxY-minY,cx:(minX+maxX)/2,cy:(minY+maxY)/2} : null;
}

function shouldPair(snippet){
  const b = rawBBox(snippet);
  if(!b) return false;
  // Left-only art (mostly negative x) should be mirrored. Centered/full art should not.
  return b.maxX < 5 && b.minX < -5;
}


async function rawLayerMarkup(cat, file, art, fill, opts={}){
  const required = !!opts.required;
  if((art === null || art === undefined) && !required) return null;
  const data = await loadRawCategory(file);
  const ids = rawIds(cat);
  const useArt = (art && data[art]) ? art : (required ? (ids[0] || Object.keys(data)[0]) : null);
  if(!useArt || !data[useArt]) return null;
  const frames = data[useArt].frames || [];
  const snippet = frames[pickFrameForRaw(cat, frames.length, useArt)] || frames[0] || '';
  if(!snippet) return null;
  return { cat, useArt, snippet: recolorRaw(snippet, fill, state.lineColor), opts };
}

function wrapPart(cat, snippet, transform){
  return `<g class="part part-${cat}"${transform?` transform="${transform}"`:''}>${snippet}</g>`;
}

async function renderRawHead(){
  const skin=state.skinColor, hair=state.hairColor, line=state.lineColor, brow=state.browColor, iris=state.pupilColor;
  function pick(cat, required=false){
    const v = state[cat];
    if (v === null) return null; // explicit none
    if (v === undefined || v === '') return required ? defaultArtFor(cat) : null;
    return v;
  }
  const browArt = pick('brow', true);
  const lashArt = pick('eyelash', false);
  const pupilArt = pick('pupil', true);
  const eyelidArt = pick('eyelid', true);
  const earArt = pick('ear', true);
  const cheekArt = pick('cheek', false);
  const detailL = pick('detail_L', false);
  const detailT = pick('detail_T', false);
  const detailE = pick('detail_E', false);

  // Load key layers first so we can position pupils relative to eyes.
  const [hairBack, jaw, beard, goatee, ear, cranium, forehead, cheek, detailEly, chin, detailTly, detailLly,
         mouth, moustache, eye, eyelid, pupil, eyelash, nose, browL, hairFront, glasses, hat] = await Promise.all([
    rawLayerMarkup('hair_back','hair_back', state.hair_back, hair, {required:true}),
    rawLayerMarkup('jaw','jaw_raw', state.jaw, skin, {required:true}),
    rawLayerMarkup('beard','beard', state.beard, hair, {}),
    rawLayerMarkup('goatee','beard', state.goatee, hair, {}),
    rawLayerMarkup('ear','ear', earArt, skin, {pair:'auto', required:!!earArt}),
    rawLayerMarkup('cranium','cranium_raw', state.cranium, skin, {required:true}),
    rawLayerMarkup('forehead','facedecoration', state.forehead, skin, {}),
    rawLayerMarkup('cheek','facedecoration', cheekArt, skin, {pair:'auto'}),
    rawLayerMarkup('detail_E','facedecoration', detailE, line, {pair:'auto'}),
    rawLayerMarkup('chin','facedecoration', state.chin, skin, {}),
    rawLayerMarkup('detail_T','facedecoration', detailT, line, {}),
    rawLayerMarkup('detail_L','facedecoration', detailL, line, {pair:'auto'}),
    rawLayerMarkup('mouth','mouth', state.mouth, '#fffffe', {required:true}),
    rawLayerMarkup('moustache','mustache', state.moustache, hair, {}),
    rawLayerMarkup('eye','eye', state.eye, '#fffffe', {pair:'auto', required:true}),
    rawLayerMarkup('eyelid','eyelid', eyelidArt, skin, {pair:'auto', required:!!eyelidArt}),
    rawLayerMarkup('pupil','pupil', pupilArt, iris, {required:!!pupilArt}),
    rawLayerMarkup('eyelash','eyelash', lashArt, line, {pair:'auto'}),
    rawLayerMarkup('nose','nose', state.nose, skin, {required:true}),
    rawLayerMarkup('brow','eyebrow', browArt, brow, {pair:'auto', required:!!browArt}),
    rawLayerMarkup('hair_front','hair', state.hair_front, hair, {required:true}),
    rawLayerMarkup('glasses','glasses', state.glasses, line, {}),
    rawLayerMarkup('hat','hat', state.hat, hair, {}),
  ]);

  const parts = [];
  const push = (item, optsOverride) => {
    if(!item) return;
    const opts = Object.assign({}, item.opts||{}, optsOverride||{});
    const tx = Number(opts.tx||0), ty = Number(opts.ty||0);
    const sx = (opts.sx===undefined?1:Number(opts.sx)), sy = (opts.sy===undefined?1:Number(opts.sy));
    const baseT = [ (tx||ty)?`translate(${tx} ${ty})`:'' , (sx!==1||sy!==1)?`scale(${sx} ${sy})`:'' ].filter(Boolean).join(' ');
    parts.push(wrapPart(item.cat, item.snippet, baseT));
    const doPair = opts.pair === true || (opts.pair === 'auto' && shouldPair(item.snippet));
    if(doPair){
      const rightT = [ (tx||ty)?`translate(${-tx} ${ty})`:'' , `scale(${-(sx)} ${sy})` ].filter(Boolean).join(' ');
      parts.push(wrapPart(item.cat+'-R', item.snippet, rightT));
    }
  };

  // Compute pupil placement from actual eye bbox (raw coords are shared).
  let pupilTx = 0, pupilTy = 0;
  let pupilNeedsPlacement = false;
  if(eye && pupil){
    const eb = rawBBox(eye.snippet);
    const pb = rawBBox(pupil.snippet);
    if(eb && pb){
      // Some pupil arts are centered near origin (art1-5,7) and need to be moved into the eye.
      // Others may already be authored in-place (art6) and should not be shifted.
      const pupilCentered = Math.abs(pb.cx) < 10 && Math.abs(pb.cy) < 10 && pb.w < 30 && pb.h < 30;
      if(pupilCentered){
        pupilNeedsPlacement = true;
        pupilTx = eb.cx - pb.cx;
        pupilTy = eb.cy - pb.cy;
      }
    }
  }

  // Visual back -> front (SVG painter's algorithm).
  push(hairBack);
  push(jaw);
  push(beard);
  push(goatee);
  push(ear);
  push(cranium);
  push(forehead);
  push(cheek);
  push(chin);
  push(mouth);
  push(moustache);
  push(nose);
  push(eye);
  push(pupil, {pair:true, tx:pupilNeedsPlacement ? pupilTx : 0, ty:pupilNeedsPlacement ? pupilTy : 0});
  push(eyelid);
  push(eyelash);
  push(browL);
  push(detailEly);
  push(detailLly);
  push(detailTly);
  push(hairFront);
  push(glasses);
  push(hat);

  return parts.filter(Boolean).join('');
}

async function renderAvatar(silent=false){
  const seq = ++renderSeq;
  avatarMount.innerHTML = '';
  if(!Object.keys(rawIndex).length){
    try{
      const r = await fetch('raw_parts_ui.json', {cache:'no-store'});
      if(r.ok) rawIndex = await r.json();
    }catch(_){ }
  }

  const root = document.createElement('div');
  root.style.position='absolute'; root.style.inset='0';
  avatarMount.appendChild(root);

  // Original body silhouette is procedural; head uses true SWF-extracted art.
  root.appendChild(makeBodyPreview(state.shirtColor, state.pantsColor, state.skinColor));

  const head = document.createElement('div');
  head.className='raw-head';
  head.style.cssText='position:absolute;left:15px;top:-22px;width:270px;height:270px;pointer-events:none;z-index:2';
  let markup = '';
  try{ markup = await renderRawHead(); }
  catch(e){ console.warn('raw head',e); }
  if(seq !== renderSeq) return;
  head.innerHTML = `<svg viewBox="-70 -80 140 160" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet" style="overflow:visible">${markup}</svg>`;
  root.appendChild(head);

  syncJson();
  const pieces = head.querySelectorAll('.part').length;
  if(!silent) setStatus(`Renderizado com ${pieces} peças originais (head_new.swf) | modo ${mode.toUpperCase()}.`);
}

function makeBodyPreview(shirt, pants, skin){
  const wrap = document.createElement('div');
  wrap.style.position='absolute'; wrap.style.left='50%'; wrap.style.top='210px';
  wrap.style.transform='translateX(-50%)'; wrap.style.width='260px'; wrap.style.height='300px'; wrap.style.pointerEvents='none';
  const h = state.height; const b = state.build;
  const scaleY = 0.92 + h*0.06;
  const scaleX = 0.92 + b*0.05;
  const neckY = 26; const torsoH = 95 + h*8; const legH = 110 + h*10;
  wrap.innerHTML = `
  <svg viewBox="0 0 260 320" width="260" height="320" xmlns="http://www.w3.org/2000/svg">
    <g transform="translate(130 10) scale(${scaleX} ${scaleY}) translate(-130 -10)">
      <rect x="118" y="${neckY}" width="24" height="18" rx="6" fill="${skin}" stroke="${state.lineColor}" stroke-width="2"/>
      <path d="M78 52 C78 38 182 38 182 52 L190 138 C190 150 175 154 160 154 L100 154 C85 154 70 150 70 138 Z" fill="${shirt}" stroke="${state.lineColor}" stroke-width="2.2"/>
      <path d="M58 70 C40 78 34 118 44 142 L64 136 C60 116 64 92 78 82 Z" fill="${shirt}" stroke="${state.lineColor}" stroke-width="2"/>
      <path d="M202 70 C220 78 226 118 216 142 L196 136 C200 116 196 92 182 82 Z" fill="${shirt}" stroke="${state.lineColor}" stroke-width="2"/>
      <ellipse cx="52" cy="146" rx="14" ry="10" fill="${skin}" stroke="${state.lineColor}" stroke-width="2"/>
      <ellipse cx="208" cy="146" rx="14" ry="10" fill="${skin}" stroke="${state.lineColor}" stroke-width="2"/>
      <path d="M92 150 L168 150 L176 252 C176 266 156 272 146 272 L114 272 C104 272 84 266 84 252 Z" fill="${pants}" stroke="${state.lineColor}" stroke-width="2.2"/>
      <rect x="104" y="252" width="20" height="${Math.max(30,legH-120)}" rx="6" fill="${pants}" stroke="${state.lineColor}" stroke-width="2"/>
      <rect x="136" y="252" width="20" height="${Math.max(30,legH-120)}" rx="6" fill="${pants}" stroke="${state.lineColor}" stroke-width="2"/>
      <path d="M98 286 L130 286 L132 300 C132 308 120 312 108 312 C96 312 90 306 94 296 Z" fill="#5a4a42" stroke="${state.lineColor}" stroke-width="2"/>
      <path d="M162 286 L130 286 L128 300 C128 308 140 312 152 312 C164 312 170 306 166 296 Z" fill="#5a4a42" stroke="${state.lineColor}" stroke-width="2"/>
    </g>
  </svg>`;
  return wrap;
}

function syncJson(){
  const data = buildCharData();
  jsonOut.textContent = JSON.stringify(data, null, 2);
  return data;
}

function buildCharData(){
  // Structure intentionally explicit/compatible-ish with old project usage (head/body/colors/name/sex)
  return {
    source: 'charbuilder-html5',
    version: 2,
    name: state.name,
    sex: state.sex,
    build: state.build,
    height: state.height,
    head: {
      cranium: state.cranium,
      jaw: state.jaw,
      eye: state.eye,
      pupil: state.pupil,
      eyelid: state.eyelid,
      eyelash: state.eyelash,
      brow: state.brow,
      ear: state.ear,
      nose: state.nose,
      mouth: state.mouth,
      hair_front: state.hair_front,
      hair_back: state.hair_back,
      beard: state.beard,
      moustache: state.moustache,
      glasses: state.glasses,
      hat: state.hat,
      forehead: state.forehead,
      cheek: state.cheek,
      detail_L: state.detail_L,
      detail_T: state.detail_T,
      detail_E: state.detail_E,
      chin: state.chin,
      goatee: state.goatee
    },
    body: {
      sex: state.sex,
      build: state.build,
      height: state.height,
      shirt: state.shirt,
      pants: state.pants
    },
    colors: {
      ffcc99: state.skinColor,
      '926715': state.hairColor,
      '4f453e': state.lineColor,
      '36a7e9': state.pupilColor,
      fffffe: state.shirtColor,
      f5f5f5: state.pantsColor
    },
    expression: state.exprFrame,
    meta: { saved_at: new Date().toISOString() }
  };
}

function applyCharData(data){
  if(!data) return;
  const head = data.head || data;
  const body = data.body || data;
  const colors = data.colors || data.colours || {};
  state.name = data.name || state.name;
  state.sex = +(data.sex ?? body.sex ?? state.sex) || 1;
  state.build = +(body.build ?? data.build ?? state.build) || 0;
  state.height = +(body.height ?? data.height ?? state.height) || 0;
  for(const k of ['cranium','jaw','eye','pupil','eyelid','eyelash','brow','ear','mouth','nose','hair_front','hair_back','beard','moustache','glasses','hat','forehead','cheek','detail_L','detail_T','detail_E','chin','goatee']){
    if(head[k] !== undefined) state[k] = head[k] || null;
  }
  if(body.shirt) state.shirt = body.shirt;
  if(body.pants) state.pants = body.pants;
  if(colors.ffcc99) state.skinColor = normalizeHex(colors.ffcc99);
  if(colors['926715']) state.hairColor = normalizeHex(colors['926715']);
  const lineHex = colors.line || colors['4f453e'];
  if(lineHex){ state.lineColor = normalizeHex(lineHex); state.browColor = state.lineColor; }
  if(colors['36a7e9']) state.pupilColor = normalizeHex(colors['36a7e9']);
  if(colors.fffffe) state.shirtColor = normalizeHex(colors.fffffe);
  if(colors.f5f5f5) state.pantsColor = normalizeHex(colors.f5f5f5);
  if(data.expression) state.exprFrame = clamp(+data.expression||1,1,8);
  syncInputs();
  renderAvatar();
}

function normalizeHex(v){
  if(typeof v === 'number') return '#'+v.toString(16).padStart(6,'0');
  let s = String(v).trim();
  if(s.startsWith('0x')) s = '#'+s.slice(2);
  if(/^[0-9a-fA-F]{6}$/.test(s)) s = '#'+s;
  return s;
}

function hexToIntString(hex){ return String(parseInt(hex.replace('#',''),16)); }

function fillSelect(id, base, allowNone=false){
  const sel = $(id); if(!sel) return;
  sel.innerHTML = '';
  if(allowNone){
    const o=document.createElement('option'); o.value=''; o.textContent='(none)'; sel.appendChild(o);
  }
  const names = artNames(base);
  names.forEach((name, idx)=>{
    const o=document.createElement('option'); o.value=name;
    const short = name.replace(base+'_','').replace('_art',' ');
    o.textContent = `${base} ${short || (idx+1)}`;
    sel.appendChild(o);
  });
  // also include current value if missing
  if(state[base] && ![...sel.options].some(o=>o.value===state[base])){
    const o=document.createElement('option'); o.value=state[base]; o.textContent=state[base]; sel.appendChild(o);
  }
  sel.value = state[base] || '';
  // if state is explicitly null and there is a none option, select it
  if(state[base] === null && allowNone) sel.value = '';
  sel.onchange = () => { state[base] = sel.value || null; renderAvatar(); syncJson(); };
}

function populateSelectors(){
  fillSelect('sel_cranium','cranium');
  fillSelect('sel_jaw','jaw');
  fillSelect('sel_eye','eye');
  fillSelect('sel_mouth','mouth');
  fillSelect('sel_nose','nose');
  fillSelect('sel_hair_front','hair_front');
  fillSelect('sel_hair_back','hair_back');
  fillSelect('sel_beard','beard',true);
  fillSelect('sel_moustache','moustache',true);
  fillSelect('sel_glasses','glasses',true);
  fillSelect('sel_hat','hat',true);
  fillSelect('sel_forehead','forehead',true);
  fillSelect('sel_detail_L','detail_L',true);
  fillSelect('sel_pupil','pupil',true);
  fillSelect('sel_ear','ear',true);
  fillSelect('sel_eyelid','eyelid',true);
  fillSelect('sel_eyelash','eyelash',true);
  fillSelect('sel_cheek','cheek',true);
  fillSelect('sel_detail_T','detail_T',true);
  fillSelect('sel_detail_E','detail_E',true);
  fillSelect('sel_chin','chin',true);
  fillSelect('sel_goatee','goatee',true);
  fillSelect('sel_brow','brow',false);
  const chinSel = $('sel_chin');
  if(chinSel && chinSel.options.length <= 1){ chinSel.disabled = true; chinSel.title = 'Sem assets de queixo no raw_parts'; }
}

function syncInputs(){
  const map = {
    sel_cranium:'cranium', sel_jaw:'jaw', sel_eye:'eye', sel_mouth:'mouth', sel_nose:'nose',
    sel_hair_front:'hair_front', sel_hair_back:'hair_back', sel_beard:'beard', sel_moustache:'moustache',
    sel_glasses:'glasses', sel_hat:'hat', sel_forehead:'forehead', sel_detail_L:'detail_L',
    sel_pupil:'pupil', sel_ear:'ear', sel_eyelid:'eyelid', sel_eyelash:'eyelash',
    sel_cheek:'cheek', sel_detail_T:'detail_T', sel_detail_E:'detail_E', sel_chin:'chin', sel_goatee:'goatee'
  };
  for(const [id,key] of Object.entries(map)){ const el=$(id); if(el) el.value = state[key] || ''; }
  const browSel=$('sel_brow'); if(browSel) browSel.value = state.brow || '';
  $('sel_sex').value = String(state.sex);
  $('sel_build').value = String(state.build);
  $('sel_height').value = String(state.height);
  $('sel_shirt').value = state.shirt;
  $('sel_pants').value = state.pants;
  $('charName').value = state.name || '';
  $('color_skin').value = state.skinColor;
  $('color_hair').value = state.hairColor;
  $('color_brow').value = state.browColor;
  $('color_pupil').value = state.pupilColor;
  $('color_shirt').value = state.shirtColor;
  $('color_pants').value = state.pantsColor;
  const ex=$('exprFrame'); if(ex){ ex.value = String(clamp(state.exprFrame||1,1,8)); }
  const exv=$('exprVal'); if(exv){ exv.textContent = String(clamp(state.exprFrame||1,1,8)); }
  const blink=$('chkBlink'); if(blink) blink.checked = !!state.autoBlink;
  $('exprFrame').value = String(state.exprFrame);
  $('exprVal').textContent = String(state.exprFrame);
  $('autoBlink').checked = !!state.autoBlink;
}

function wireInputs(){
  $('charName').addEventListener('input', e=>{ state.name = e.target.value; syncJson(); });
  $('sel_sex').addEventListener('change', e=>{ state.sex = +e.target.value; renderAvatar(); syncJson(); });
  $('sel_build').addEventListener('change', e=>{ state.build = +e.target.value; renderAvatar(); syncJson(); });
  $('sel_height').addEventListener('change', e=>{ state.height = +e.target.value; renderAvatar(); syncJson(); });
  $('sel_shirt').addEventListener('change', e=>{ state.shirt = e.target.value; renderAvatar(); syncJson(); });
  $('sel_pants').addEventListener('change', e=>{ state.pants = e.target.value; renderAvatar(); syncJson(); });

  $('color_skin').addEventListener('input', e=>{ state.skinColor=e.target.value; renderAvatar(); syncJson(); });
  $('color_hair').addEventListener('input', e=>{ state.hairColor=e.target.value; renderAvatar(); syncJson(); });
  $('color_brow').addEventListener('input', e=>{ state.browColor=state.lineColor=e.target.value; renderAvatar(); syncJson(); });
  $('color_pupil').addEventListener('input', e=>{ state.pupilColor=e.target.value; renderAvatar(); syncJson(); });
  $('color_shirt').addEventListener('input', e=>{ state.shirtColor=e.target.value; renderAvatar(); syncJson(); });
  $('color_pants').addEventListener('input', e=>{ state.pantsColor=e.target.value; renderAvatar(); syncJson(); });

  $('exprFrame').addEventListener('input', e=>{ state.exprFrame = clamp(+e.target.value||1,1,8); $('exprVal').textContent=String(state.exprFrame); renderAvatar(); syncJson(); });
  $('autoBlink').addEventListener('change', e=>{ state.autoBlink = e.target.checked; });

  $('btnBlink').addEventListener('click', async ()=>{ state.blinking=true; await renderAvatar(true); setTimeout(async()=>{ state.blinking=false; await renderAvatar(true); }, 140); });
  $('btnRandom').addEventListener('click', ()=>{ randomize(); });
  $('btnReset').addEventListener('click', ()=>{ resetAll(); });

  $('tabFace').addEventListener('click', ()=> showPanel('face'));
  $('tabBody').addEventListener('click', ()=> showPanel('body'));
  $('tabEasy').addEventListener('click', ()=> setMode('wizard'));

  $('btnSave').addEventListener('click', saveCharacter);
  $('btnExportJson').addEventListener('click', exportJson);
  $('btnLoadJson').addEventListener('click', ()=> $('fileJson').click());
  $('fileJson').addEventListener('change', loadJsonFile);

  $('btnCompare').addEventListener('click', ()=>{ loadSwfFrame(); });
  $('btnLoadSwf').addEventListener('click', ()=> loadSwfFrame());
  $('btnHideSwf').addEventListener('click', ()=> { $('swfFrame').src='about:blank'; });
}

function showPanel(which){
  $('facePanel').classList.toggle('hidden', which!=='face');
  $('bodyPanel').classList.toggle('hidden', which!=='body');
  $('tabFace').classList.toggle('active', which==='face');
  $('tabBody').classList.toggle('active', which==='body');
}

function makeSwatches(containerId, colors, onPick){
  const el=$(containerId); if(!el) return;
  el.innerHTML='';
  for(const c of colors){
    const b=document.createElement('button');
    b.type='button'; b.className='swatch'; b.style.background=c; b.title=c;
    b.addEventListener('click', ()=>onPick(c));
    el.appendChild(b);
  }
}

function setupSwatches(){
  makeSwatches('sw_skin', SKIN_SWATCHES, c=>{ state.skinColor=c; syncInputs(); renderAvatar(); syncJson(); });
  makeSwatches('sw_hair', HAIR_SWATCHES, c=>{ state.hairColor=c; syncInputs(); renderAvatar(); syncJson(); });
  makeSwatches('sw_brow', BROW_SWATCHES, c=>{ state.browColor=state.lineColor=c; syncInputs(); renderAvatar(); syncJson(); });
  makeSwatches('sw_pupil', PUPIL_SWATCHES, c=>{ state.pupilColor=c; syncInputs(); renderAvatar(); syncJson(); });
  makeSwatches('sw_shirt', SHIRT_SWATCHES, c=>{ state.shirtColor=c; syncInputs(); renderAvatar(); syncJson(); });
  makeSwatches('sw_pants', PANTS_SWATCHES, c=>{ state.pantsColor=c; syncInputs(); renderAvatar(); syncJson(); });
}

function randomPick(base, allowNone=false){
  const names = artNames(base); if(!names.length) return allowNone ? null : state[base];
  if(allowNone && Math.random()<0.22) return null;
  return names[Math.floor(Math.random()*names.length)];
}

function randomize(){
  for(const b of ['cranium','jaw','eye','mouth','nose','hair_front','hair_back','brow','pupil','ear']){
    const v = randomPick(b,false); if(v) state[b]=v;
  }
  for(const b of ['beard','moustache','glasses','hat','forehead','detail_L','detail_T','detail_E','cheek','eyelash','chin','goatee']){
    state[b] = randomPick(b,true);
  }
  if(artCount('eyelid')) state.eyelid = artName('eyelid',1);
  state.skinColor = SKIN_SWATCHES[Math.floor(Math.random()*SKIN_SWATCHES.length)];
  state.hairColor = HAIR_SWATCHES[Math.floor(Math.random()*HAIR_SWATCHES.length)];
  state.browColor = state.lineColor = BROW_SWATCHES[Math.floor(Math.random()*BROW_SWATCHES.length)];
  state.pupilColor = PUPIL_SWATCHES[Math.floor(Math.random()*PUPIL_SWATCHES.length)];
  state.shirtColor = SHIRT_SWATCHES[Math.floor(Math.random()*SHIRT_SWATCHES.length)];
  state.pantsColor = PANTS_SWATCHES[Math.floor(Math.random()*PANTS_SWATCHES.length)];
  syncInputs(); renderAvatar(); syncJson();
}

function resetAll(){
  Object.assign(state, {
    name:'Name', sex:1, build:1, height:1,
    cranium:'cranium_art1', jaw:'jaw_art1', eye:'eye_art1', mouth:'mouth_art1', nose:'nose_art1',
    hair_front:'hair_front_art1', hair_back:'hair_back_art1',
    beard:null, moustache:null, glasses:null, hat:null, forehead:null,
    detail_L:null, detail_T:null, detail_E:null, cheek:null, chin:null, goatee:null,
    brow: artName('brow',1) || 'brow_art1',
    pupil: artName('pupil',1) || 'pupil_art1',
    eyelid: artName('eyelid',1) || 'eyelid_art1',
    eyelash: null,
    ear: artName('ear',1) || 'ear_art1',
    shirt:'shirt02', pants:'pants05',
    skinColor:DEFAULTS.skinColor, hairColor:DEFAULTS.hairColor, lineColor:DEFAULTS.lineColor,
    pupilColor:DEFAULTS.pupilColor, browColor:DEFAULTS.browColor,
    shirtColor:DEFAULTS.shirtColor, pantsColor:DEFAULTS.pantsColor,
    exprFrame:1, autoBlink:true, blinking:false
  });
  wizIndex = 0;
  syncInputs(); renderWizard(); renderAvatar(); syncJson();
}
function setMode(next){
  mode = next;
  const shell = $('builderShell');
  shell.classList.toggle('mode-wizard', mode==='wizard');
  shell.classList.toggle('mode-advanced', mode==='advanced');
  $('stageLabel').textContent = mode==='wizard' ? 'EASY / WIZARD' : 'ADVANCED';
  renderWizard();
  renderCatStrip();
}

// hb_0..hb_11 at x=9.7+~61.5*i, y=130.1, each 53x35 px.
function renderCatStrip(){
  const strip = $('catStrip'); if(!strip) return;
  strip.innerHTML='';
  WIZ_STEPS.forEach((s,i)=>{
    const b=document.createElement('button');
    b.type='button'; b.className='cat-btn' + (i===wizIndex?' active':'');
    b.style.left = CAT_X[i]+'px'; b.style.top='130.1px';
    b.textContent=String(i+1); b.title=s.label;
    b.addEventListener('click', ()=>{
      wizIndex=i;
      if(mode !== 'wizard') setMode('wizard');
      renderCatStrip();
      renderWizard();
      const step=WIZ_STEPS[i];
      if(mode === 'advanced' && step.cat && state[step.cat]!==undefined){
        const el=$('sel_'+step.cat); if(el){ el.scrollIntoView({block:'nearest'}); el.focus({preventScroll:true}); }
      }
      setStatus(`Categoria: ${s.label}`);
    });
    strip.appendChild(b);
  });
}

function renderWizard(){
  const steps = $('wizSteps');
  const opts = $('wizOptions');
  const colors = $('wizColors');
  const title = $('wizTitle');
  if(!steps || !opts) return;
  steps.innerHTML=''; opts.innerHTML=''; colors.innerHTML='';

  WIZ_STEPS.forEach((s,i)=>{
    const b=document.createElement('button');
    b.type='button'; b.className='wiz-step' + (i===wizIndex?' active':'') + (i<wizIndex?' done':'');
    b.style.left = WIZ_X[i]+'px'; b.style.top='514.15px';
    b.textContent = String(i+1); b.title = s.label;
    b.addEventListener('click', ()=>{ wizIndex=i; renderWizard(); renderCatStrip(); });
    steps.appendChild(b);
  });

  const step = WIZ_STEPS[wizIndex] || WIZ_STEPS[0];
  title.textContent = step.label;
  $('wizBack').disabled = wizIndex===0;
  $('wizNext').textContent = wizIndex >= WIZ_STEPS.length-1 ? 'Finish (Advanced)' : 'Next';

  if(step.type==='gender'){
    addChoice(opts, 'Male', state.sex===1, ()=>{ state.sex=1; syncInputs(); renderAvatar(); renderWizard(); }, null);
    addChoice(opts, 'Female', state.sex===2, ()=>{ state.sex=2; syncInputs(); renderAvatar(); renderWizard(); }, null);
  } else if(step.type==='color-skin'){
    for(const c of SKIN_SWATCHES){ addSwatchChoice(opts,c,state.skinColor===c,()=>{ state.skinColor=c; syncInputs(); renderAvatar(); renderWizard(); }); }
  } else if(step.type==='build'){
    [['Slim',0],['Regular',1],['Athletic',2],['Heavy',3]].forEach(([label,val])=>{
      addChoice(opts,label,state.build===val,()=>{ state.build=val; syncInputs(); renderAvatar(); renderWizard(); });
    });
  } else if(step.type==='height'){
    [['Short',0],['Medium',1],['Tall',2]].forEach(([label,val])=>{
      addChoice(opts,label,state.height===val,()=>{ state.height=val; syncInputs(); renderAvatar(); renderWizard(); });
    });
  } else if(step.type==='part'){
    const cat = step.cat;
    const names = artNames(cat);
    const optional = ['beard','moustache','glasses','hat','forehead','detail_L','detail_T','detail_E','cheek','eyelash','chin','goatee','hair_back'];

    if(step.id === 'facial'){
      makeMiniSwatches(colors,'Facial hair',HAIR_SWATCHES,c=>{ state.hairColor=c; syncInputs(); renderAvatar(); });
      const sub = state._wizFacial || 'beard';
      [['Beard','beard'],['Goatee','goatee'],['Moustache','moustache']].forEach(([label,sc])=>{
        addChoice(opts,label, sub===sc, ()=>{ state._wizFacial=sc; renderWizard(); });
      });
      const sc = state._wizFacial || 'beard';
      const names2 = artNames(sc);
      addChoice(opts,'None', !state[sc], ()=>{ state[sc]=null; populateSelectors(); syncInputs(); renderAvatar(); renderWizard(); });
      for(let i=0;i<names2.length;i++){
        const name = names2[i];
        addChoice(opts, `${sc.replace('_',' ')} ${i+1}`, state[sc]===name, ()=>{ state[sc]=name; populateSelectors(); syncInputs(); renderAvatar(); renderWizard(); }, thumbFor(name));
      }
      return;
    }
    if(step.id === 'extras'){
      const sub = state._wizExtra || 'glasses';
      [['Glasses','glasses'],['Hat','hat'],['Forehead','forehead'],['Cheek','cheek'],['Detail L','detail_L'],['Detail T','detail_T'],['Detail E','detail_E'],['Eyelash','eyelash']].forEach(([label,sc])=>{
        addChoice(opts,label, sub===sc, ()=>{ state._wizExtra=sc; renderWizard(); });
      });
      const sc = state._wizExtra || 'glasses';
      const names2 = artNames(sc);
      addChoice(opts,'None', !state[sc], ()=>{ state[sc]=null; populateSelectors(); syncInputs(); renderAvatar(); renderWizard(); });
      for(let i=0;i<names2.length;i++){
        const name = names2[i];
        addChoice(opts, `${sc.replace('_',' ')} ${i+1}`, state[sc]===name, ()=>{ state[sc]=name; populateSelectors(); syncInputs(); renderAvatar(); renderWizard(); }, thumbFor(name));
      }
      return;
    }

    if(optional.includes(cat)){
      addChoice(opts,'None', !state[cat], ()=>{ state[cat]=null; populateSelectors(); syncInputs(); renderAvatar(); renderWizard(); });
    }
    if(cat==='hair_front' || cat==='hair_back' || cat==='beard' || cat==='moustache'){
      makeMiniSwatches(colors,'Hair',HAIR_SWATCHES,c=>{ state.hairColor=c; syncInputs(); renderAvatar(); });
    }
    if(cat==='cranium' || cat==='jaw' || cat==='nose' || cat==='ear'){
      makeMiniSwatches(colors,'Skin',SKIN_SWATCHES,c=>{ state.skinColor=c; syncInputs(); renderAvatar(); });
    }
    if(cat==='brow'){
      makeMiniSwatches(colors,'Brows/Lines',BROW_SWATCHES,c=>{ state.browColor=state.lineColor=c; syncInputs(); renderAvatar(); });
    }
    if(cat==='eye' || cat==='pupil'){
      makeMiniSwatches(colors,'Pupils',PUPIL_SWATCHES,c=>{ state.pupilColor=c; syncInputs(); renderAvatar(); });
    }
    for(let i=0;i<names.length;i++){
      const name = names[i];
      const thumb = thumbFor(name);
      addChoice(opts, `${cat.replace('_',' ')} ${i+1}`, state[cat]===name, ()=>{ state[cat]=name; populateSelectors(); syncInputs(); renderAvatar(); renderWizard(); }, thumb);
    }
  } else if(step.type==='clothes'){
    const shirts=['shirt01','shirt02','shirt03'];
    const pants=['pants02','pants03','pants05','pants06'];
    shirts.forEach(s=> addChoice(opts,s,state.shirt===s,()=>{ state.shirt=s; syncInputs(); renderAvatar(); renderWizard(); }));
    pants.forEach(p=> addChoice(opts,p,state.pants===p,()=>{ state.pants=p; syncInputs(); renderAvatar(); renderWizard(); }));
    // color swatches below
    makeMiniSwatches(colors,'Skin',SKIN_SWATCHES,c=>{state.skinColor=c; syncInputs(); renderAvatar();});
    makeMiniSwatches(colors,'Hair',HAIR_SWATCHES,c=>{state.hairColor=c; syncInputs(); renderAvatar();});
    makeMiniSwatches(colors,'Brows',BROW_SWATCHES,c=>{state.browColor=state.lineColor=c; syncInputs(); renderAvatar();});
    makeMiniSwatches(colors,'Eyes',PUPIL_SWATCHES,c=>{state.pupilColor=c; syncInputs(); renderAvatar();});
    makeMiniSwatches(colors,'Shirt',SHIRT_SWATCHES,c=>{state.shirtColor=c; syncInputs(); renderAvatar();});
    makeMiniSwatches(colors,'Pants',PANTS_SWATCHES,c=>{state.pantsColor=c; syncInputs(); renderAvatar();});
  } else if(step.type==='ready'){
    addChoice(opts,'Edit in ADVANCED', false, ()=> setMode('advanced'));
    addChoice(opts,'Randomize', false, ()=> { randomize(); renderWizard(); });
    addChoice(opts,'Save', false, ()=> saveCharacter());
    const p=document.createElement('div'); p.className='small-note'; p.style.gridColumn='1/-1';
    p.textContent='O avatar está pronto. Você pode voltar para ajustar peças/cores ou abrir o modo ADVANCED para edição detalhada (igual ao builder original).';
    opts.appendChild(p);
  }
}

function addChoice(container, label, selected, onClick, thumbUrl){
  const b=document.createElement('button'); b.type='button'; b.className='wiz-opt' + (selected?' selected':'');
  b.addEventListener('click', onClick);
  if(thumbUrl){
    const img=document.createElement('img'); img.className='opt-thumb'; img.loading='lazy'; img.src=thumbUrl; img.alt=label; b.appendChild(img);
    const l=document.createElement('div'); l.className='opt-label'; l.textContent=label; b.appendChild(l);
  } else {
    const t=document.createElement('div'); t.style.fontWeight='700'; t.style.color='#3e5e7d'; t.style.fontSize='13px'; t.textContent=label; b.appendChild(t);
  }
  container.appendChild(b);
}
function addSwatchChoice(container, color, selected, onClick){
  const b=document.createElement('button'); b.type='button'; b.className='wiz-opt' + (selected?' selected':'');
  b.style.minHeight='70px';
  b.addEventListener('click', onClick);
  const s=document.createElement('div'); s.className='opt-swatch'; s.style.background=color; b.appendChild(s);
  const l=document.createElement('div'); l.className='opt-label'; l.textContent=color; b.appendChild(l);
  container.appendChild(b);
}

function makeMiniSwatches(container, label, colors, onPick){
  const wrap=document.createElement('div'); wrap.style.display='flex'; wrap.style.alignItems='center'; wrap.style.gap='4px';
  const lab=document.createElement('span'); lab.className='small-note'; lab.style.minWidth='34px'; lab.textContent=label; wrap.appendChild(lab);
  const row=document.createElement('div'); row.className='swatches';
  colors.forEach(c=>{ const b=document.createElement('button'); b.type='button'; b.className='swatch'; b.style.background=c; b.onclick=()=>onPick(c); row.appendChild(b); });
  wrap.appendChild(row); container.appendChild(wrap);
}

function thumbFor(artNameStr){
  const frames = artFrames(artNameStr);
  if(frames && frames.length) return frames[0];
  return null; // raw_parts thumbnails not pre-rendered; wizard shows label
}

function wireWizardNav(){
  $('wizBack').addEventListener('click', ()=>{ wizIndex = Math.max(0, wizIndex-1); renderWizard(); });
  $('wizNext').addEventListener('click', ()=>{
    if(wizIndex >= WIZ_STEPS.length-1){ setMode('advanced'); return; }
    wizIndex++; renderWizard(); renderCatStrip();
  });
}

async function saveCharacter(){
  const data = buildCharData();
  syncJson();
  setStatus('Salvando...');
  // Try local bridge endpoints used by the project (same-origin)
  const payload = {
    action: 'save_char_v2',
    name: state.name || 'Name',
    sex: String(state.sex),
    head_id: String(getQueryParam('char_id') || getQueryParam('head_id') || '-1'),
    user_id: String(getQueryParam('user_id') || getQueryParam('uid') || ''),
    charData: JSON.stringify(data),
    data: JSON.stringify(data)
  };
  const body = new URLSearchParams(payload).toString();
  // Only hit the PHP bridge when embedded with a real user (otherwise the
  // backend rejects the anonymous payload with 400 and pollutes the console).
  if(payload.user_id && payload.user_id !== '0'){
    const endpoints = [
      '/api/bitstrips_avatar.php',
      '/rede-social-dev/api/bitstrips_avatar.php'
    ];
    for(const ep of endpoints){
      try{
        const r = await fetch(ep, {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body});
        const txt = await r.text();
        let json = null; try{ json = JSON.parse(txt); }catch(_){ }
        if(r.ok && (!json || json.error === undefined || json.error === null || json.error === false)){
          const savedId = (json && (json.head_id || json.char_id || json.id)) || null;
          localStorage.setItem('charbuilder_saved', JSON.stringify(data));
          setStatus('Salvo com sucesso' + (savedId ? ` (id: ${savedId})` : '') + '.');
          try { window.parent && window.parent !== window && window.parent.postMessage({type:'bitstrips_avatar_saved', id:savedId, charData:data}, '*'); } catch(_){}
          try { if(window.bitstrips_avatar_saved) window.bitstrips_avatar_saved(savedId); } catch(_){}
          return;
        }
      }catch(e){ /* try next */ }
    }
  }
  // Fallback: local save
  localStorage.setItem('charbuilder_saved', JSON.stringify(data));
  downloadText('bitstrips-character.json', JSON.stringify(data, null, 2));
  setStatus('Salvo no navegador e JSON baixado (sem usuário/backend).', false);
}

function exportJson(){
  const data = buildCharData();
  downloadText((slug(state.name||'character')) + '.json', JSON.stringify(data, null, 2));
  setStatus('JSON exportado.');
}

function loadJsonFile(e){
  const f = e.target.files && e.target.files[0];
  if(!f) return;
  const reader = new FileReader();
  reader.onload = () => {
    try{
      const data = JSON.parse(String(reader.result||'{}'));
      applyCharData(data);
      setStatus('JSON carregado.');
    }catch(err){ setStatus('JSON inválido: '+err.message, true); }
  };
  reader.readAsText(f);
  e.target.value = '';
}

function downloadText(name, text){
  const a=document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], {type:'application/json'}));
  a.download = name; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href), 1000);
}
function slug(s){ return String(s||'character').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'') || 'character'; }
function getQueryParam(name){ return new URLSearchParams(location.search).get(name); }

function loadSwfFrame(){
  const params = new URLSearchParams(location.search);
  const charId = params.get('char_id') || params.get('head_id') || '-1';
  const userId = params.get('user_id') || params.get('uid') || '0';
  const name = params.get('name') || state.name || 'Name';
  const sex = params.get('sex') || params.get('gender') || String(state.sex||1);
  // Use local launcher page with charbuilder context
  const url = `../index.html?builder=char&user_id=${encodeURIComponent(userId)}&char_id=${encodeURIComponent(charId)}&name=${encodeURIComponent(name)}&sex=${encodeURIComponent(sex)}`;
  $('swfFrame').src = url;
}

async function tryLoadFromBridge(){
  const params = new URLSearchParams(location.search);
  const charId = params.get('char_id') || params.get('head_id');
  if(!charId || charId === '-1') return false;
  const endpoints = [
    `/api/bitstrips_avatar.php?action=get_my_char&char_id=${encodeURIComponent(charId)}`,
    `/rede-social-dev/api/bitstrips_avatar.php?action=get_my_char&char_id=${encodeURIComponent(charId)}`
  ];
  for(const ep of endpoints){
    try{
      const r = await fetch(ep, {cache:'no-store'});
      const txt = await r.text();
      let json=null; try{ json=JSON.parse(txt); }catch(_){}
      const payload = (json && (json.data || json.charData || json.character || json.result)) || null;
      if(payload){
        const data = typeof payload === 'string' ? JSON.parse(payload) : payload;
        applyCharData(data);
        setStatus('Avatar carregado do servidor.');
        return true;
      }
    }catch(_){ }
  }
  return false;
}

function loadFromLocal(){
  try{
    const raw = localStorage.getItem('charbuilder_saved');
    if(!raw) return false;
    applyCharData(JSON.parse(raw));
    setStatus('Avatar carregado do armazenamento local.');
    return true;
  }catch(_){ return false; }
}

function startBlinkLoop(){
  async function loop(){
    if(state.autoBlink && !state.blinking && mode){
      state.blinking = true;
      await renderAvatar(true);
      setTimeout(async()=>{ state.blinking=false; await renderAvatar(true); }, 120);
    }
    setTimeout(loop, 1800 + Math.random()*2600);
  }
  setTimeout(loop, 1600);
}

async function init(){
  try{
    setStatus('Carregando manifesto e índice de peças originais...');
    const r = await fetch(MANIFEST_URL, {cache:'no-store'});
    if(!r.ok) throw new Error('manifest não encontrado: '+MANIFEST_URL);
    manifest = await r.json();
    try{
      const rr = await fetch('raw_parts_ui.json', {cache:'no-store'});
      if(rr.ok) rawIndex = await rr.json();
    }catch(e){ console.warn('raw_parts_ui.json', e); }
    // Normalize raw index: split beard/goatee, ensure aliases
    if(rawIndex.beard && !rawIndex.goatee){
      rawIndex.goatee = rawIndex.beard.filter(id=>/^goatee/i.test(id));
      rawIndex.beard  = rawIndex.beard.filter(id=>/^beard/i.test(id));
    }
    if(rawIndex.eyebrow && !rawIndex.brow) rawIndex.brow = rawIndex.eyebrow.slice();
    if(rawIndex.mustache && !rawIndex.moustache) rawIndex.moustache = rawIndex.mustache.slice();
    for(const k of Object.keys(rawIndex)){ if(Array.isArray(rawIndex[k])) rawIndex[k]=naturalArtSort(rawIndex[k]); }

    // sanity defaults
    if(!state.cranium && artCount('cranium')) state.cranium = artName('cranium',1);
    if(!state.jaw && artCount('jaw')) state.jaw = artName('jaw',1);
    if(!state.eye && artCount('eye')) state.eye = artName('eye',1);
    if(!state.mouth && artCount('mouth')) state.mouth = artName('mouth',1);
    if(!state.nose && artCount('nose')) state.nose = artName('nose',1);
    if(!state.hair_front && artCount('hair_front')) state.hair_front = artName('hair_front',1);
    if(!state.hair_back && artCount('hair_back')) state.hair_back = artName('hair_back',1);
    if(!state.brow && artCount('brow')) state.brow = artName('brow',1);
    if(!state.pupil && artCount('pupil')) state.pupil = artName('pupil',1);
    if((state.eyelid === undefined || state.eyelid === null) && artCount('eyelid')) state.eyelid = artName('eyelid',1);
    if(state.eyelash === undefined) state.eyelash = null;
    if(!state.ear && artCount('ear')) state.ear = artName('ear',1);
    if(state.cheek === undefined) state.cheek = null;
    if(state.detail_E === undefined) state.detail_E = null;

    // Preload core raw categories used on first paint.
    await Promise.all(['cranium_raw','jaw_raw','eye','pupil','eyebrow','eyelid','nose','mouth','hair','hair_back','ear'].map(c=>loadRawCategory(c).catch(()=>null)));

    // URL overrides
    const params = new URLSearchParams(location.search);
    if(params.get('name')) state.name = params.get('name');
    if(params.get('sex') || params.get('gender')) state.sex = +(params.get('sex') || params.get('gender')) || state.sex;
    if(params.get('mode') === 'advanced') mode = 'advanced';

    setupSwatches();
    populateSelectors();
    wireInputs();
    wireWizardNav();
    $('builderShell').classList.add(mode==='wizard' ? 'mode-wizard' : 'mode-advanced');
    syncInputs();
    renderWizard();
    renderCatStrip();

    // load existing data (bridge first, then local)
    const loaded = await tryLoadFromBridge();
    if(!loaded) loadFromLocal();

    await renderAvatar();
    startBlinkLoop();
  }catch(err){
    console.error(err);
    setStatus('Erro ao iniciar: ' + err.message, true);
    avatarMount.innerHTML = '<div style="padding:20px;color:#b23a3a;font:12px Arial">Falha ao carregar assets. Rode via <code>python serve.py</code> e abra <code>/charbuilder/</code>.</div>';
  }
}

init();
