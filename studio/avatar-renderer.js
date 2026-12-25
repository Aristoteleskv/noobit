(() => {
  'use strict';

  const RAW_CAT_FILES = [
    'cranium_raw', 'jaw_raw', 'eye', 'pupil', 'eyebrow', 'eyelid', 'eyelash',
    'ear', 'nose', 'mouth', 'hair', 'hair_back', 'beard', 'mustache',
    'glasses', 'hat', 'facedecoration'
  ];

  const RAW_UI_CAT = {
    brow: 'eyebrow', eyebrow: 'eyebrow', moustache: 'mustache', mustache: 'mustache',
    hair_front: 'hair_front', hair_back: 'hair_back', cranium: 'cranium', jaw: 'jaw',
    eye: 'eye', pupil: 'pupil', eyelash: 'eyelash', eyelid: 'eyelid', ear: 'ear', nose: 'nose',
    mouth: 'mouth', beard: 'beard', glasses: 'glasses', hat: 'hat', forehead: 'forehead',
    cheek: 'cheek', detail_L: 'detail_L', detail_T: 'detail_T', detail_E: 'detail_E'
  };

  // Exact PieceData.fvl order (back -> front, matching bitstrips_welcome_svg.php)
  const HEAD_SPECS = [
    ['jaw',       32, 'skin',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['beard',     31, 'hair',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['ear_R',     30, 'skin',   true,  false,  5.1, 0.0, 0.9,  1.0],
    ['ear_L',     28, 'skin',   false, false, -5.1, 0.0, 0.9,  1.0],
    ['cranium',   26, 'hair',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['forehead',  24, 'skin',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['cheek_R',   23, 'detail', true,  false,  0.0, 0.0, 1.0,  1.0],
    ['cheek_L',   22, 'detail', false, false,  0.0, 0.0, 1.0,  1.0],
    ['chin',      21, 'line',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['goatee',    20, 'hair',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['detail_T',  19, 'detail', false, false,  0.0, 0.0, 1.0,  1.0],
    ['detail_R',  18, 'detail', true,  false,  0.0, 0.0, 1.0,  1.0],
    ['detail_L',  17, 'detail', false, false,  0.0, 0.0, 1.0,  1.0],
    ['mouth',     16, 'mouth',  false, false,  0.0, 0.0, 1.0,  1.0],
    ['moustache', 15, 'hair',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['eye_R',     14, 'eye',    true,  true,   0.0, 0.0, 1.0,  1.0],
    ['pupil_R',   13, 'detail', false, false, 20.5, 0.0, 0.90, 0.90],
    ['eyelash_R', 11, 'detail', true,  false,  0.0, 0.0, 1.0,  1.0],
    ['eye_L',     10, 'eye',    false, true,   0.0, 0.0, 1.0,  1.0],
    ['pupil_L',    9, 'detail', false, false,-20.5, 0.0, 0.90, 0.90],
    ['eyelash_L',  7, 'detail', false, false,  0.0, 0.0, 1.0,  1.0],
    ['nose',       6, 'skin',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['brow_R',     5, 'hair',   true,  false,  0.0, 0.0, 1.0,  1.0],
    ['brow_L',     4, 'hair',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['hair_front', 3, 'hair',   false, false,  0.0, 0.0, 1.0,  1.0],
    ['glasses',    2, 'detail', false, false,  0.0, 0.0, 1.0,  1.0],
    ['hat',        1, 'detail', false, false,  0.0, 0.0, 1.0,  1.0]
  ];

  const WARDROBE_CATALOG = {
    shirts: ['shirt01', 'shirt02', 'shirt03', 'shirt04', 'shirt05', 'shirt06', 'shirt07', 'shirt08', 'shirt09', 'sweater01', 'jacket01', 'jacket02', 'bare'],
    pants:  ['pants01', 'pants02', 'pants03', 'pants04', 'pants05', 'pants06', 'skirt01', 'skirt02', 'skirt03', 'bare'],
    shoes:  ['shoe01', 'shoe02', 'shoe03', 'shoe04', 'shoe05', 'bare']
  };

  const BODY_BUILD_PRESETS = {
    male:     [
      { id: 3, key: 'slim' },
      { id: 0, key: 'regular' },
      { id: 1, key: 'athletic' },
      { id: 5, key: 'heavy' }
    ],
    female:   [
      { id: 9,  key: 'slim' },
      { id: 7,  key: 'regular' },
      { id: 8,  key: 'athletic' },
      { id: 10, key: 'heavy' }
    ]
  };

  const rawDataCache = new Map();
  const wardrobeCache = new Map();
  let bodyNative = {};
  let headNative = {};
  let rawIndex = {};
  let loadPromise = null;

  const POSE_CATALOG = [
    { id: 'neutral',   gesture: 1,  stance: 1, expr: 1, armL: 4,   armR: -4,   bodyRot: 0,  headRot: 0,  legL: 0,   legR: 0,  ty: 0 },
    { id: 'wave',      gesture: 9,  stance: 1, expr: 2, armL: 6,   armR: -134, bodyRot: -2, headRot: -5, legL: 0,   legR: 0,  ty: 0 },
    { id: 'happy',     gesture: 6,  stance: 1, expr: 2, armL: 24,  armR: -24,  bodyRot: 0,  headRot: -3, legL: -3,  legR: 3,  ty: 0 },
    { id: 'laugh',     gesture: 6,  stance: 1, expr: 3, armL: 34,  armR: -34,  bodyRot: -3, headRot: -6, legL: -4,  legR: 4,  ty: -2 },
    { id: 'surprised', gesture: 8,  stance: 1, expr: 4, armL: 46,  armR: -46,  bodyRot: 0,  headRot: -4, legL: -5,  legR: 5,  ty: -3 },
    { id: 'thinking',  gesture: 7,  stance: 1, expr: 1, armL: 4,   armR: -70,  bodyRot: 2,  headRot: 6,  legL: 0,   legR: 0,  ty: 0 },
    { id: 'cool',      gesture: 2,  stance: 2, expr: 3, armL: 16,  armR: -10,  bodyRot: -3, headRot: -5, legL: -4,  legR: 4,  ty: 0 },
    { id: 'sad',       gesture: 1,  stance: 3, expr: 5, armL: 2,   armR: -2,   bodyRot: 3,  headRot: 7,  legL: 0,   legR: 0,  ty: 3 },
    { id: 'angry',     gesture: 5,  stance: 1, expr: 6, armL: 22,  armR: -22,  bodyRot: 2,  headRot: 4,  legL: -4,  legR: 4,  ty: 0 },
    { id: 'walk',      gesture: 14, stance: 4, expr: 2, armL: 24,  armR: -24,  bodyRot: -2, headRot: -2, legL: -14, legR: 14, ty: -3 },
    { id: 'run',       gesture: 15, stance: 4, expr: 2, armL: 48,  armR: -44,  bodyRot: -6, headRot: -4, legL: -24, legR: 22, ty: -6 },
    { id: 'sit',       gesture: 1,  stance: 6, expr: 1, armL: 14,  armR: -14,  bodyRot: 2,  headRot: 2,  legL: -26, legR: 26, ty: 24 },
    { id: 'dance',     gesture: 17, stance: 4, expr: 2, armL: 96,  armR: -38,  bodyRot: -4, headRot: -6, legL: -10, legR: 12, ty: -4 },
    { id: 'celebrate', gesture: 18, stance: 5, expr: 3, armL: 138, armR: -138, bodyRot: 0,  headRot: -5, legL: -8,  legR: 8,  ty: -8 }
  ];

  function getPoseSpec(poseId) {
    return POSE_CATALOG.find((p) => p.id === poseId) || POSE_CATALOG[0];
  }

  function clamp(v, a, b) {
    const n = Number(v);
    return Number.isFinite(n) ? Math.min(b, Math.max(a, n)) : a;
  }

  function hexToRgb(hex) {
    const m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '').trim());
    if (!m) return { r: 141, g: 85, b: 36 };
    const n = parseInt(m[1], 16);
    return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
  }

  function rgbToHex(r, g, b) {
    const c = (x) => clamp(Math.round(x), 0, 255).toString(16).padStart(2, '0');
    return `#${c(r)}${c(g)}${c(b)}`;
  }

  function warmShade(hex, delta) {
    const { r, g, b } = hexToRgb(hex);
    if (delta >= 0) {
      return rgbToHex(r + (255 - r) * delta, g + (248 - g) * delta, b + (238 - b) * delta);
    }
    const k = 1 + delta;
    return rgbToHex(r * Math.min(1, k + 0.05), g * k, b * Math.max(0.25, k - 0.06));
  }

  function naturalSort(arr) {
    return arr.slice().sort((a, b) => {
      const na = (String(a).match(/(\d+)/g) || []).map(Number);
      const nb = (String(b).match(/(\d+)/g) || []).map(Number);
      for (let i = 0; i < Math.max(na.length, nb.length); i++) {
        const da = na[i] ?? -1;
        const db = nb[i] ?? -1;
        if (da !== db) return da - db;
      }
      return String(a).localeCompare(String(b));
    });
  }

  async function loadWardrobeItem(name) {
    if (!name || name === 'bare') return null;
    if (wardrobeCache.has(name)) return wardrobeCache.get(name);
    try {
      const r = await fetch(`raw_parts/wardrobe/${encodeURIComponent(name)}.json`, { cache: 'no-store' });
      const data = r.ok ? await r.json() : {};
      wardrobeCache.set(name, data);
      return data;
    } catch (_) {
      wardrobeCache.set(name, {});
      return {};
    }
  }

  async function ensureLoaded(state) {
    if (!loadPromise) {
      loadPromise = (async () => {
        try {
          const r = await fetch('charbuilder/raw_parts_ui.json', { cache: 'no-store' });
          if (r.ok) rawIndex = await r.json();
        } catch (_) {}
        if (rawIndex.beard && !rawIndex.goatee) {
          rawIndex.goatee = rawIndex.beard.filter((id) => /^goatee/i.test(id));
          rawIndex.beard = rawIndex.beard.filter((id) => /^beard/i.test(id));
        }
        if (rawIndex.eyebrow && !rawIndex.brow) rawIndex.brow = rawIndex.eyebrow.slice();
        if (rawIndex.mustache && !rawIndex.moustache) rawIndex.moustache = rawIndex.mustache.slice();
        for (const k of Object.keys(rawIndex)) {
          if (Array.isArray(rawIndex[k])) rawIndex[k] = naturalSort(rawIndex[k]);
        }

        await Promise.all([
          ...RAW_CAT_FILES.map(async (cat) => {
            try {
              const r = await fetch(`raw_parts/${cat}.json`, { cache: 'force-cache' });
              if (r.ok) rawDataCache.set(cat, await r.json());
            } catch (_) {}
          }),
          fetch('raw_parts/body_native.json', { cache: 'no-store' })
            .then((r) => (r.ok ? r.json() : {}))
            .then((d) => { bodyNative = d; })
            .catch(() => {}),
          fetch('raw_parts/head_native.json', { cache: 'no-store' })
            .then((r) => (r.ok ? r.json() : {}))
            .then((d) => { headNative = d; })
            .catch(() => {})
        ]);
      })();
    }
    await loadPromise;
    const toLoad = [state?.shirt, state?.pants, state?.shoes].filter((x) => x && x !== 'bare');
    if (toLoad.length) {
      await Promise.all(toLoad.map(loadWardrobeItem));
    }
  }

  function listCategoryIds(cat) {
    const rk = RAW_UI_CAT[cat] || cat;
    if (rawIndex[rk] && rawIndex[rk].length) return rawIndex[rk];
    const fileMap = {
      cranium: 'cranium_raw', jaw: 'jaw_raw', hair_front: 'hair', hair_back: 'hair_back',
      brow: 'eyebrow', eyebrow: 'eyebrow', moustache: 'mustache', beard: 'beard',
      goatee: 'beard', eye: 'eye', pupil: 'pupil', eyelash: 'eyelash', eyelid: 'eyelid',
      ear: 'ear', nose: 'nose', mouth: 'mouth', glasses: 'glasses', hat: 'hat'
    };
    const d = rawDataCache.get(fileMap[cat] || cat);
    return d ? naturalSort(Object.keys(d)) : [];
  }

  function rawBBox(snippet) {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    const re = /<g[^>]*transform="matrix\(([^)]+)\)"[^>]*>|<path[^>]*d="([^"]+)"[^>]*>/g;
    let m, cur = [1, 0, 0, 1, 0, 0];
    while ((m = re.exec(String(snippet)))) {
      if (m[1]) {
        cur = m[1].split(',').map(Number);
      } else if (m[2]) {
        const vals = (m[2].match(/[-+]?\d*\.?\d+/g) || []).map(Number);
        for (let i = 0; i + 1 < vals.length; i += 2) {
          const x = vals[i], y = vals[i + 1];
          const X = cur[0] * x + cur[2] * y + cur[4];
          const Y = cur[1] * x + cur[3] * y + cur[5];
          if (X < minX) minX = X;
          if (X > maxX) maxX = X;
          if (Y < minY) minY = Y;
          if (Y > maxY) maxY = Y;
        }
      }
    }
    return isFinite(minX)
      ? { minX, maxX, minY, maxY, w: maxX - minX, h: maxY - minY, cx: (minX + maxX) / 2, cy: (minY + maxY) / 2 }
      : null;
  }

  // Matches bs_welcome_skeleton_anchors in bitstrips_welcome_svg.php
  function skeletonAnchors(bodyType = 0, bodyHeight = 0) {
    const bt = clamp(bodyType, 0, 10);
    const bh = clamp(bodyHeight, 0, 4);
    const lenMap = [40.0, 44.0, 48.0, 36.0, 32.0];
    const spine2Map = [50.0, 55.0, 60.0, 45.0, 40.0];
    const neckMap = [20.0, 22.0, 24.0, 18.0, 16.0];
    const baseYMap = [-93.85, -101.85, -109.85, -86.125, -78.375];

    const thighLen = lenMap[bh];
    const shinLen = lenMap[bh];
    const bicepLen = lenMap[bh];
    const foreLen = lenMap[bh];
    const spine1Len = lenMap[bh];
    const spine2Len = spine2Map[bh];
    const neckLen = neckMap[bh];
    const spineBaseY = baseYMap[bh];
    const spineTopY = spineBaseY - spine1Len - spine2Len;

    const hipLX = [-15.0, -16.125, -19.275, -11.325, -6.375, -14.225, -10.85, -14.675, -15.8, -11.175, -14.125][bt];
    const hipRX = [15.0, 16.1, 19.275, 11.25, 6.15, 14.25, 10.9, 14.659, 15.8, 11.159, 14.125][bt];
    const shLX  = [-31.9, -31.557, -32.6, -26.6, -21.85, -36.6, -52.1, -26.55, -29.7, -22.975, -30.45][bt];
    const shRX  = [31.85, 31.5, 32.05, 26.9, 22.525, 36.6, 52.475, 26.8, 29.65, 23.25, 30.425][bt];

    const shY = spineTopY + 10.0;
    const elbowY = shY + bicepLen;
    const wristY = elbowY + foreLen;
    const kneeY = spineBaseY + thighLen;
    const ankleY = kneeY + shinLen;
    const headY = spineTopY - neckLen - 30.0;

    return {
      neck:         [0.0, spineTopY, 1.0, 1.0],
      torso_nude:   [0.0, spineBaseY, 1.0, 1.0],
      torso_top:    [0.0, spineBaseY, 1.0, 1.0],
      tucked:       [0.0, spineBaseY, 1.0, 1.0],
      untucked:     [0.0, spineBaseY, 1.0, 1.0],
      pelvis:       [0.0, spineBaseY, 1.0, 1.0],
      pelvis_patch: [0.0, spineBaseY, 1.0, 1.0],
      breasts:      [0.0, spineBaseY - spine1Len, 1.0, 1.0],
      thigh_L:      [hipLX, spineBaseY, 1.0, 1.0],
      thigh_R:      [hipRX, spineBaseY, -1.0, 1.0],
      hipA_L:       [hipLX, spineBaseY, 1.0, 1.0],
      hipA_R:       [hipRX, spineBaseY, -1.0, 1.0],
      hipB_L:       [hipLX, spineBaseY, 1.0, 1.0],
      hipB_R:       [hipRX, spineBaseY, -1.0, 1.0],
      shin_L:       [hipLX, kneeY, 1.0, 1.0],
      shin_R:       [hipRX, kneeY, -1.0, 1.0],
      foot_L:       [hipLX, ankleY, 1.0, 1.0],
      foot_R:       [hipRX, ankleY, -1.0, 1.0],
      bicep_L:      [shLX, shY, 1.0, 1.0],
      bicep_R:      [shRX, shY, -1.0, 1.0],
      shoulderA_L:  [shLX, shY, 1.0, 1.0],
      shoulderA_R:  [shRX, shY, -1.0, 1.0],
      shoulderB_L:  [shLX, shY, 1.0, 1.0],
      shoulderB_R:  [shRX, shY, -1.0, 1.0],
      fore_L:       [shLX, elbowY, 1.0, 1.0],
      fore_R:       [shRX, elbowY, -1.0, 1.0],
      hand_L:       [shLX, wristY, 1.0, 1.0],
      hand_R:       [shRX, wristY, -1.0, 1.0],
      head:         [0.0, headY, 0.82, 0.82],
      pivot_sh_L:   [shLX, shY],
      pivot_sh_R:   [shRX, shY],
      pivot_neck:   [0.0, spineTopY],
      pivot_waist:  [0.0, spineBaseY]
    };
  }

  function exprMapping(expr) {
    const e = clamp(Number(expr) || 1, 1, 8);
    switch (e) {
      case 1: return { e: 1, m: 5, directMouth: true };
      case 2: return { e: 2, m: 6, directMouth: true };
      case 3: return { e: 3, m: 6, directMouth: true };
      case 4: return { e: 4, m: 2 };
      case 5: return { e: 4, m: 1 };
      case 6: return { e: 4, m: 3 };
      case 7: return { e: 3, m: 6, directMouth: true };
      case 8: return { e: 8, m: 4 };
      default: return { e: 1, m: 5, directMouth: true };
    }
  }

  function pickHeadFrame1Based(key, state) {
    const ex = exprMapping(state.exprFrame);
    const e = ex.e;
    const hairstyle = state.hair_front ? clamp(state.hairstyle ?? 1, 0, 2) : 0;
    const beardstyle = state.beard ? clamp(state.beardstyle ?? 0, 0, 2) : 0;
    const backstyle = state.hair_back ? 1 : 0;

    if (key === 'cranium') return hairstyle * 3 + 1;
    if (key === 'beard') return beardstyle * 3 + 1;
    if (key === 'hair_back') return backstyle * 3 + 1;
    if (key === 'eye_L' || key === 'eye_R' || key === 'brow_L' || key === 'brow_R') return e;
    if (key === 'eyelash_L' || key === 'eyelash_R') {
      if (e === 8) return 4;
      return e > 2 ? e - 1 : 1;
    }
    if (key === 'eyelid_L' || key === 'eyelid_R') return state.blinking ? 5 : 1;
    if (key === 'mouth') return ex.directMouth ? ex.m : Math.max(1, (ex.m - 1) * 4 + 1);
    return 1;
  }

  // SVG <clipPath> rejects <g> wrappers in Chromium/Blink: extract flat <path transform="..."> geometry only.
  function extractClipPaths(rawSnip, flipX = false) {
    const src = String(rawSnip || '');
    if (!src) return '';
    const shapes = [];
    const gRe = /<g\b([^>]*)>([\s\S]*?)<\/g>/gi;
    let gm;
    while ((gm = gRe.exec(src))) {
      const tMatch = /transform="([^"]+)"/i.exec(gm[1]);
      const baseTr = tMatch ? tMatch[1] : '';
      const combinedTr = flipX
        ? (baseTr ? `scale(-1,1) ${baseTr}` : 'scale(-1,1)')
        : baseTr;
      const pRe = /<path\b[^>]*\bd="([^"]+)"[^>]*>/gi;
      let pm;
      while ((pm = pRe.exec(gm[2]))) {
        if (/fill="none"/i.test(pm[0])) continue;
        shapes.push(`<path d="${pm[1]}"${combinedTr ? ` transform="${combinedTr}"` : ''}/>`);
        break;
      }
      if (shapes.length) break;
    }
    if (!shapes.length) {
      const pOnly = /<path\b[^>]*\bd="([^"]+)"[^>]*>/i.exec(src);
      if (pOnly) {
        shapes.push(`<path d="${pOnly[1]}"${flipX ? ' transform="scale(-1,1)"' : ''}/>`);
      }
    }
    return shapes.join('');
  }

  function styleNativeSvg(snippet, fill, zones = null, strokePx = 2.0) {
    let out = String(snippet || '');
    if (!out) return '';

    if (zones) {
      for (const [zName, zHex] of Object.entries(zones)) {
        if (!zHex) continue;
        const zRe = new RegExp(`(<g\\b[^>]*data-zone="${zName}"[^>]*>.*?fill=")#ffffff(".*?</g>)`, 'gi');
        out = out.replace(zRe, `$1${zHex}$2`);
      }
    }

    if (fill) {
      out = out.replace(/fill="#ffffff"/gi, `fill="${fill}"`);
      out = out.replace(/fill="#fafafa"/gi, `fill="${fill}"`);
    }
    out = out.replace(/stroke="#(?:000000|111111|222222|333333)"/gi, 'stroke="#2c2019"');
    out = out.replace(/stroke-width="[^"]+"/gi, `stroke-width="${strokePx.toFixed(2)}"`);
    return out;
  }

  function getHeadRawSnippet(key, artId, frame1Based) {
    const fileMap = {
      cranium: 'cranium_raw', jaw: 'jaw_raw', hair_front: 'hair', hair_back: 'hair_back',
      brow_L: 'eyebrow', brow_R: 'eyebrow', brow: 'eyebrow',
      moustache: 'mustache', beard: 'beard', goatee: 'beard',
      eye_L: 'eye', eye_R: 'eye', eye: 'eye',
      pupil_L: 'pupil', pupil_R: 'pupil', pupil: 'pupil',
      eyelash_L: 'eyelash', eyelash_R: 'eyelash', eyelash: 'eyelash',
      eyelid_L: 'eyelid', eyelid_R: 'eyelid', eyelid: 'eyelid',
      ear_L: 'ear', ear_R: 'ear', ear: 'ear',
      nose: 'nose', mouth: 'mouth', glasses: 'glasses', hat: 'hat',
      forehead: 'facedecoration', cheek_L: 'facedecoration', cheek_R: 'facedecoration',
      chin: 'facedecoration', detail_L: 'facedecoration', detail_R: 'facedecoration', detail_T: 'facedecoration'
    };
    const file = fileMap[key];
    const data = file ? rawDataCache.get(file) : null;
    if (!data || !artId || !data[artId]) return '';
    const frames = data[artId].frames || [];
    if (!frames.length) return '';
    const idx = clamp(frame1Based - 1, 0, frames.length - 1);
    return frames[idx] || frames[0] || '';
  }

  function getSpriteFrameSvg(dict, symName, frame1) {
    if (!dict || !symName || !dict[symName]) return '';
    const fMap = dict[symName];
    if (fMap[String(frame1)]) return fMap[String(frame1)];
    if (fMap['1']) return fMap['1'];
    const keys = Object.keys(fMap);
    return keys.length ? fMap[keys[0]] : '';
  }

  function resolveWardrobeFrame(baseNames, preferredItems, frame1) {
    for (const item of preferredItems) {
      if (!item || item === 'bare') continue;
      const wDict = wardrobeCache.get(item);
      if (!wDict) continue;
      for (const bName of baseNames) {
        const candidates = [`${bName}_${item}`, `${bName}${item}`, bName];
        for (const cand of candidates) {
          const svg = getSpriteFrameSvg(wDict, cand, frame1);
          if (svg) return { svg, item, sym: cand };
        }
      }
    }
    return null;
  }

  function resolveHeadNativeEntry(artId) {
    if (!artId) return null;
    if (headNative[artId]) return headNative[artId];
    for (const suf of ['_1', '_2', '_3']) {
      if (headNative[artId + suf]) return headNative[artId + suf];
    }
    for (const k of Object.keys(headNative)) {
      if (k.startsWith(artId + '_')) return headNative[k];
    }
    return null;
  }

  function getHeadNativeFrame(artId, frame1Based) {
    const fMap = resolveHeadNativeEntry(artId);
    if (!fMap) return '';
    if (fMap[String(frame1Based)]) return fMap[String(frame1Based)];
    const nums = Object.keys(fMap).map(Number).filter(Number.isFinite).sort((a, b) => a - b);
    if (!nums.length) return '';
    let best = nums[0];
    for (const n of nums) {
      if (n <= frame1Based) best = n;
    }
    return fMap[String(best)] || fMap[String(nums[0])] || '';
  }

  function extractStrokeOnlyPaths(rawSnip) {
    if (!rawSnip) return '';
    // Keep only outline strokes when original sprite fill shapes come from head_native.json
    const cleaned = String(rawSnip).replace(/<g\b[^>]*>[\s\S]*?<\/g>/gi, '');
    return cleaned.trim();
  }

  function getCombinedHeadSnippet(key, artId, frame1Based) {
    const sprite = getHeadNativeFrame(artId, frame1Based);
    const raw = getHeadRawSnippet(key, artId, frame1Based);
    if (sprite && raw) {
      return sprite + extractStrokeOnlyPaths(raw);
    }
    return sprite || raw || '';
  }

  function renderPartThumbSvg(cat, artId, state) {
    const fillMap = {
      cranium: state.skinColor, jaw: state.skinColor, ear: state.skinColor, nose: state.skinColor,
      hair_front: state.hairColor, hair_back: state.hairColor, beard: state.hairColor,
      goatee: state.hairColor, moustache: state.hairColor, brow: state.browColor,
      pupil: state.pupilColor, eye: '#ffffff', mouth: '#ffffff',
      glasses: state.glassesColor || '#2c2019', hat: state.shirtColor || '#3b6cb7'
    };
    const snippet = getCombinedHeadSnippet(cat, artId, 1);
    if (!snippet) return '';
    const zones = (cat === 'mouth') ? { c_fafafa: '#ffffff' } : (cat === 'eye' ? { c_ffffff: '#ffffff' } : null);
    const styled = styleNativeSvg(snippet, fillMap[cat] || state.skinColor, zones, 2.0);
    const b = rawBBox(styled) || { cx: 0, cy: 0, w: 90, h: 110 };
    const pad = Math.max(10, Math.max(b.w, b.h) * 0.22);
    const side = Math.max(b.w, b.h) + pad * 2;
    return `<svg class="thumb-svg" viewBox="${(b.cx - side / 2).toFixed(1)} ${(b.cy - side / 2).toFixed(1)} ${side.toFixed(1)} ${side.toFixed(1)}">${styled}</svg>`;
  }

  function renderHeadLayers(state) {
    const skin = state.skinColor;
    const hair = state.hairColor;
    const brow = state.browColor || hair;
    const iris = state.pupilColor;
    const hairNum = parseInt(String(state.hair_front || '').match(/(\d+)/)?.[1] || '1', 10) || 1;
    const hairstyle = state.hair_front ? Math.max(1, hairNum) : 0;

    // Back hair placed behind body (SkeletonBuddy pose_defaults.skin_stack[0])
    let backHtml = '';
    if (state.hair_back && state.hair_back !== '_blank') {
      const hbSnip = getCombinedHeadSnippet('hair_back', state.hair_back, pickHeadFrame1Based('hair_back', state));
      if (hbSnip) {
        backHtml = `<g data-piece="hair_back">${styleNativeSvg(hbSnip, hair, null, 2.0)}</g>`;
      }
    }

    const pieceKeyVal = (key) => {
      if (key === 'ear_L' || key === 'ear_R') return state.ear;
      if (key === 'cheek_L' || key === 'cheek_R') return state.cheek;
      if (key === 'detail_L' || key === 'detail_R') return state.detail_L;
      if (key === 'eye_L' || key === 'eye_R') return state.eye;
      if (key === 'pupil_L' || key === 'pupil_R') return state.pupil;
      if (key === 'eyelash_L' || key === 'eyelash_R') return state.eyelash;
      if (key === 'brow_L' || key === 'brow_R') return state.brow;
      return state[key];
    };

    const out = [];
    let eyeRawL = '';
    let eyeRawR = '';
    const pScale = clamp((21.15 * Number(state.pupilWidth ?? 0.25)) / 3.8, 1.05, 1.85);

    for (const spec of HEAD_SPECS) {
      let [key, , , flip, keepWhite, tx, ty, xs, ys] = spec;
      const artId = pieceKeyVal(key);
      if (!artId || artId === '_blank') continue;

      if (key === 'pupil_L' || key === 'pupil_R') {
        xs = pScale;
        ys = pScale;
      }

      const frame = pickHeadFrame1Based(key, state);
      const rawSnip = getCombinedHeadSnippet(key, artId, frame);
      if (!rawSnip) continue;

      let fill = skin;
      if (key === 'cranium') fill = hairstyle === 0 ? skin : hair;
      else if (key === 'jaw' || key === 'forehead' || key === 'ear_L' || key === 'ear_R' || key === 'nose') fill = skin;
      else if (key === 'hair_front' || key === 'beard' || key === 'goatee' || key === 'moustache') fill = hair;
      else if (key === 'brow_L' || key === 'brow_R') fill = brow;
      else if (key === 'pupil_L' || key === 'pupil_R') fill = iris;
      else if (key === 'mouth') fill = '#ffffff';
      else if (key === 'glasses') fill = state.glassesColor || '#2c2019';
      else if (key === 'hat') fill = state.shirtColor || '#3b6cb7';
      else if (keepWhite) fill = '#ffffff';

      const zones = (key === 'mouth')
        ? { c_fafafa: '#ffffff' }
        : ((key === 'eye_L' || key === 'eye_R') ? { c_ffffff: '#ffffff' } : (key === 'glasses' ? { c_513737: state.glassesColor || '#2c2019' } : null));
      let styled = styleNativeSvg(rawSnip, fill, zones, 2.0);
      if (key === 'mouth' && state.beard && !/#ffffff/i.test(rawSnip)) {
        // Ensure closed mouth line stays crisp over dark beard/stubble
        const halo = rawSnip
          .replace(/stroke="[^"]+"/gi, `stroke="${warmShade(skin, 0.06)}"`)
          .replace(/stroke-width="[^"]+"/gi, 'stroke-width="4.20"');
        styled = halo + styled;
      }

      if (key === 'eye_L') {
        eyeRawL = rawSnip;
      } else if (key === 'eye_R') {
        eyeRawR = rawSnip;
      }

      if (flip) {
        styled = `<g transform="scale(-1,1)">${styled}</g>`;
      }
      if (tx !== 0 || ty !== 0 || xs !== 1 || ys !== 1) {
        const parts = [];
        if (tx !== 0 || ty !== 0) parts.push(`translate(${tx},${ty})`);
        if (xs !== 1 || ys !== 1) parts.push(`scale(${xs},${ys})`);
        styled = `<g transform="${parts.join(' ')}">${styled}</g>`;
      }

      const clipAttr = (key === 'pupil_L') ? ' clip-path="url(#st-eye-clip-l)"' : (key === 'pupil_R' ? ' clip-path="url(#st-eye-clip-r)"' : '');
      out.push(`<g data-piece="${key}"${clipAttr}>${styled}</g>`);
    }

    // Native eyelid blink frame 5 clipped strictly to eye contours (matching bitstrips_welcome_svg.php)
    const lidSnip = getCombinedHeadSnippet('eyelid_L', state.eyelid || 'eyelid_art1', 5);
    let blinkHtml = '';
    if (lidSnip) {
      const lidStyled = styleNativeSvg(lidSnip, skin, null, 2.0);
      const blinkCls = state.autoBlink === false ? 'ga-wb-eyelids is-off' : (state.blinking ? 'ga-wb-eyelids' : 'ga-wb-eyelids');
      blinkHtml = `<g class="${blinkCls}" style="${state.blinking ? 'opacity:1;animation:none' : ''}">
        <g clip-path="url(#st-eye-clip-l)">${lidStyled}</g>
        <g clip-path="url(#st-eye-clip-r)"><g transform="scale(-1,1)">${lidStyled}</g></g>
      </g>`;
    }

    const headDefs = `
      <clipPath id="st-eye-clip-l">${extractClipPaths(eyeRawL, false)}</clipPath>
      <clipPath id="st-eye-clip-r">${extractClipPaths(eyeRawR || eyeRawL, true)}</clipPath>
    `;

    return {
      headHtml: `<g id="bs-head-native">${out.join('')}${blinkHtml}</g>`,
      backHtml,
      headDefs
    };
  }

  function renderBodyPiece(key, state, anchors) {
    const bt = clamp(state.body_type ?? (state.sex === 2 ? 7 : 0), 0, 10);
    const bh = clamp(state.body_height ?? 0, 0, 4);
    const brt = clamp(state.breast_type ?? 3, 0, 3);

    const frame = (key === 'hand_L' || key === 'hand_R')
      ? 11
      : (key === 'breasts' ? (1 + bh * 15 + bt * 75 + brt) : (1 + bh * 15 + bt * 75));

    const baseMap = {
      torso_nude: ['torso_nude'],
      torso_top: ['torso_top', 'shirtfront', 'breasts_top'],
      tucked: ['tucked'],
      untucked: ['untucked', 'accfront'],
      pelvis: ['pelvis', 'skirt_pelvis'],
      pelvis_patch: ['pelvis_patch', 'skirt_base'],
      thigh_L: ['thigh', 'skirt_thigh_OL'],
      thigh_R: ['thigh', 'skirt_thigh_OL'],
      hipA_L: ['hipA'],
      hipA_R: ['hipA'],
      hipB_L: ['hipB'],
      hipB_R: ['hipB'],
      shin_L: ['shin', 'skirt_shin_OL'],
      shin_R: ['shin', 'skirt_shin_OL'],
      foot_L: ['foot'],
      foot_R: ['foot'],
      bicep_L: ['bicep'],
      bicep_R: ['bicep'],
      fore_L: ['fore', 'cuff'],
      fore_R: ['fore', 'cuff'],
      hand_L: ['hand'],
      hand_R: ['hand'],
      shoulderA_L: ['shoulderA'],
      shoulderA_R: ['shoulderA'],
      shoulderB_L: ['shoulderB'],
      shoulderB_R: ['shoulderB'],
      neck: ['neck'],
      breasts: ['breasts', 'breasts_top']
    };

    const candidates = baseMap[key] || [key];
    const shirt = state.shirt || 'shirt02';
    const pants = state.pants || 'pants05';
    const shoes = state.shoes || 'shoe01';

    let preferred = [shirt, pants, shoes];
    let fill = state.skinColor;
    if (['torso_top', 'tucked', 'untucked', 'bicep_L', 'bicep_R', 'shoulderA_L', 'shoulderA_R', 'shoulderB_L', 'shoulderB_R', 'breasts'].includes(key)) {
      preferred = [shirt];
      fill = state.shirtColor;
    } else if (['pelvis', 'pelvis_patch', 'thigh_L', 'thigh_R', 'hipA_L', 'hipA_R', 'hipB_L', 'hipB_R'].includes(key)) {
      preferred = [pants];
      fill = state.pantsColor;
    } else if (key === 'foot_L' || key === 'foot_R') {
      preferred = [shoes];
      fill = state.shoesColor || '#5a4031';
    }

    const bareKeyBase = key.replace(/_[RL]$/, '') + '_bare';
    const layeredBare = ['thigh_L', 'thigh_R', 'shin_L', 'shin_R', 'bicep_L', 'bicep_R', 'fore_L', 'fore_R'].includes(key);
    let bareSvg = '';
    if (layeredBare) {
      const rawBare = getSpriteFrameSvg(bodyNative, bareKeyBase, frame);
      if (rawBare) bareSvg = styleNativeSvg(rawBare, state.skinColor, null, 2.0);
    }

    let wardSvg = '';
    if (!['torso_nude', 'neck', 'hand_L', 'hand_R'].includes(key)) {
      const wHit = resolveWardrobeFrame(candidates, preferred, frame);
      if (wHit && wHit.svg) {
        const zones = (key === 'foot_L' || key === 'foot_R')
          ? { c_a67408: '#e2e8f0', c_63300e: state.shoesColor || '#5a4031' }
          : null;
        wardSvg = styleNativeSvg(wHit.svg, fill, zones, 2.0);
      }
    }

    let markup = bareSvg + wardSvg;
    if (!markup && !['torso_top', 'tucked', 'untucked'].includes(key)) {
      const rawBare = getSpriteFrameSvg(bodyNative, bareKeyBase, frame);
      if (rawBare) {
        const fallbackFill = ['shoulderA_L', 'shoulderA_R', 'shoulderB_L', 'shoulderB_R'].includes(key)
          ? state.shirtColor
          : state.skinColor;
        markup = styleNativeSvg(rawBare, fallbackFill, null, 2.0);
      }
    }

    if (!markup) return '';
    const lay = anchors[key];
    return lay
      ? `<g transform="translate(${lay[0]},${lay[1]}) scale(${lay[2]},${lay[3]})" data-piece="${key}">${markup}</g>`
      : `<g data-piece="${key}">${markup}</g>`;
  }

  function renderAvatarSvg(state, zoom = 'full') {
    const sex = Number(state.sex) || 1;
    const bt = clamp(state.body_type ?? (sex === 2 ? 7 : 0), 0, 10);
    const bh = clamp(state.body_height ?? 0, 0, 4);
    const brt = clamp(state.breast_type ?? 3, 0, 3);
    const anchors = skeletonAnchors(bt, bh);

    const underHtml = ['torso_nude', 'pelvis', 'pelvis_patch', 'neck']
      .map((k) => renderBodyPiece(k, state, anchors)).join('');
    const torsoKeys = ['tucked', 'torso_top', 'untucked'];
    if (sex === 2 && brt < 3) torsoKeys.push('breasts');
    const torsoHtml = torsoKeys.map((k) => renderBodyPiece(k, state, anchors)).join('');
    const armLHtml = ['bicep_L', 'shoulderA_L', 'shoulderB_L', 'fore_L', 'hand_L']
      .map((k) => renderBodyPiece(k, state, anchors)).join('');
    const armRHtml = ['bicep_R', 'shoulderA_R', 'shoulderB_R', 'fore_R', 'hand_R']
      .map((k) => renderBodyPiece(k, state, anchors)).join('');

    const head = renderHeadLayers(state);
    const pose = zoom === 'face' ? getPoseSpec('neutral') : getPoseSpec(state.poseId || 'neutral');
    const [hx, hy, hsx, hsy] = anchors.head;
    const [shLX, shLY] = anchors.pivot_sh_L;
    const [shRX, shRY] = anchors.pivot_sh_R;
    const [neckX, neckY] = anchors.pivot_neck;
    const [hipX, hipY] = anchors.pivot_waist;
    const legLHtml = ['hipA_L', 'thigh_L', 'shin_L', 'foot_L'].map((k) => renderBodyPiece(k, state, anchors)).join('');
    const legRHtml = ['hipA_R', 'thigh_R', 'shin_R', 'foot_R'].map((k) => renderBodyPiece(k, state, anchors)).join('');

    const headShell = `<g id="welcome-head-shell" transform="translate(${hx},${hy}) scale(${hsx},${hsy}) rotate(${pose.headRot},0,18)">${head.headHtml}</g>`;
    const backShell = head.backHtml
      ? `<g id="bs-head-back" transform="translate(${hx},${hy}) scale(${hsx},${hsy}) rotate(${pose.headRot},0,18)">${head.backHtml}</g>`
      : '';

    const headWorldY = 552 + hy * 1.90;
    const vb = zoom === 'face'
      ? `34 ${Math.max(4, headWorldY - 102).toFixed(1)} 188 188`
      : '0 0 256 600';

    return `<svg id="studioAvatarSvg" class="studio-avatar-svg ${zoom === 'face' ? 'is-face' : 'is-full'}" viewBox="${vb}" overflow="hidden" xmlns="http://www.w3.org/2000/svg" shape-rendering="geometricPrecision">
      <defs>
        ${head.headDefs}
      </defs>
      <g class="ga-wb-figure">
        <g class="avatar-breathe">
          <g id="ga-character-body" transform="translate(128, ${(552 + (pose.ty || 0)).toFixed(1)}) scale(1.90, 1.90) rotate(${pose.bodyRot}, ${hipX}, ${hipY})">
            ${backShell}
            <g id="ga-layer-lower">
              <g id="bs-leg-right" transform="rotate(${pose.legR}, ${hipX + 12}, ${hipY})">${legRHtml}</g>
              <g id="bs-leg-left" transform="rotate(${pose.legL}, ${hipX - 12}, ${hipY})">${legLHtml}</g>
            </g>
            <g id="bs-body-under">${underHtml}</g>
            <g id="ga-layer-hands">
              <g id="bs-arm-left" transform="rotate(${pose.armL}, ${shLX}, ${shLY})">${armLHtml}</g>
              <g id="bs-arm-right" transform="rotate(${pose.armR}, ${shRX}, ${shRY})">${armRHtml}</g>
            </g>
            <g id="bs-body-core" transform="rotate(${(pose.bodyRot * 0.4).toFixed(1)}, ${neckX}, ${hipY})">${torsoHtml}</g>
            ${headShell}
          </g>
        </g>
      </g>
    </svg>`;
  }

  async function renderPngBase64(state, width = 300, height = 420) {
    const svgMarkup = renderAvatarSvg(state, 'full');
    const blob = new Blob([svgMarkup], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    try {
      const img = await new Promise((resolve, reject) => {
        const i = new Image();
        i.onload = () => resolve(i);
        i.onerror = reject;
        i.src = url;
      });
      const canvas = document.createElement('canvas');
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, width, height);
      return canvas.toDataURL('image/png').replace(/^data:image\/png;base64,/, '');
    } finally {
      URL.revokeObjectURL(url);
    }
  }

  window.StudioRenderer = {
    ensureLoaded,
    loadWardrobeItem,
    listCategoryIds,
    renderPartThumbSvg,
    renderAvatarSvg,
    renderPngBase64,
    WARDROBE_CATALOG,
    BODY_BUILD_PRESETS,
    POSE_CATALOG,
    getPoseSpec
  };
})();
