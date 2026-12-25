(() => {
  'use strict';

  const AFRO_SKIN_PALETTE = ['#5c3419', '#754422', '#8d5524', '#a66a3d', '#c68356', '#e4a77d', '#f6c9a4', '#ffe1c4'];
  const HAIR_PALETTE = ['#1c1c1c', '#2c1e16', '#4a2e1b', '#6d442a', '#9c6230', '#d6a856', '#a33b2b', '#4d6ea8'];
  const EYE_PALETTE = ['#4f311c', '#241710', '#8c4c24', '#2e6f9e', '#3a7d56', '#5e6b78'];
  const SHIRT_PALETTE = ['#3b6cb7', '#10b981', '#e11d48', '#d97706', '#7c3aed', '#1e293b', '#e2e8f0'];
  const PANTS_PALETTE = ['#2f3e56', '#1e2430', '#475569', '#5a4031', '#374c45', '#7f8ea3'];
  const SHOES_PALETTE = ['#5a4031', '#22262e', '#3b6cb7', '#b93838', '#e2e8f0'];
  const GLASSES_PALETTE = ['#2c2019', '#4a2e1b', '#2b528c', '#8c2d3b', '#94a3b8'];

  const CATEGORIES = [
    { id: 'skin', icon: 'skin', zoom: 'face', colors: ['skin'] },
    { id: 'cranium', icon: 'cranium', zoom: 'face', colors: ['skin'] },
    { id: 'jaw', icon: 'jaw', zoom: 'face', colors: ['skin'] },
    { id: 'hair', icon: 'hair', zoom: 'face', colors: ['hair'] },
    { id: 'brow', icon: 'brow', zoom: 'face', colors: ['brow', 'hair'] },
    { id: 'eye', icon: 'eye', zoom: 'face', colors: ['pupil'] },
    { id: 'pupil', icon: 'pupil', zoom: 'face', colors: ['pupil'] },
    { id: 'nose', icon: 'nose', zoom: 'face', colors: ['skin'] },
    { id: 'mouth', icon: 'mouth', zoom: 'face', colors: [] },
    { id: 'beard', icon: 'beard', zoom: 'face', colors: ['hair'] },
    { id: 'ear', icon: 'ear', zoom: 'face', colors: ['skin'] },
    { id: 'glasses', icon: 'glasses', zoom: 'face', colors: ['glasses'] },
    { id: 'hat', icon: 'hat', zoom: 'face', colors: ['shirt'] },
    { id: 'body', icon: 'body', zoom: 'full', colors: ['skin'] },
    { id: 'pose', icon: 'pose', zoom: 'full', colors: [] },
    { id: 'shirt', icon: 'shirt', zoom: 'full', colors: ['shirt'] },
    { id: 'pants', icon: 'pants', zoom: 'full', colors: ['pants'] },
    { id: 'shoes', icon: 'shoes', zoom: 'full', colors: ['shoes'] }
  ];

  const AFRO_DEFAULTS = {
    name: 'Avatar',
    sex: 1,
    body_type: 0,
    body_height: 0,
    breast_type: 3,
    cranium: 'cranium_art1',
    jaw: 'jaw_art1',
    eye: 'eye_art1',
    pupil: 'pupil_art1',
    eyelid: 'eyelid_art1',
    eyelash: null,
    brow: 'brow_art1',
    ear: 'ear_art1',
    nose: 'nose_art4',
    mouth: 'mouth_art1',
    hair_front: 'hair_front_art30',
    hair_back: 'hair_back_art1',
    beard: null,
    goatee: null,
    moustache: null,
    glasses: null,
    hat: null,
    forehead: 'forehead_art1',
    cheek: null,
    detail_L: null,
    detail_T: null,
    detail_E: null,
    chin: null,
    shirt: 'shirt02',
    pants: 'pants05',
    shoes: 'shoe01',
    skinColor: '#8d5524',
    hairColor: '#1c1c1c',
    browColor: '#1c1c1c',
    pupilColor: '#4f311c',
    shirtColor: '#3b6cb7',
    pantsColor: '#2f3e56',
    shoesColor: '#5a4031',
    glassesColor: '#2c2019',
    poseId: 'neutral',
    gesture: 1,
    stance: 1,
    exprFrame: 2,
    autoBlink: true,
    blinking: false
  };

  const state = { ...AFRO_DEFAULTS };
  let activeCat = 'hair';
  let zoomMode = 'full';
  let manualZoom = false;

  const $ = (id) => document.getElementById(id);
  const t = (path, fb) => (window.StudioI18n ? window.StudioI18n.t(path, fb) : (fb || path));
  const icon = (name, size = 18) => (window.StudioIcons ? window.StudioIcons.iconSvg(name, size) : '');

  function normalizeHex(v) {
    if (typeof v === 'number') return '#' + (v & 0xffffff).toString(16).padStart(6, '0').toLowerCase();
    let s = String(v || '').trim();
    if (/^\d+$/.test(s)) return '#' + (Number(s) & 0xffffff).toString(16).padStart(6, '0').toLowerCase();
    if (s.startsWith('0x')) s = '#' + s.slice(2);
    if (/^[0-9a-fA-F]{6}$/.test(s)) s = '#' + s;
    return /^#[0-9a-fA-F]{6}$/.test(s) ? s.toLowerCase() : null;
  }

  function hexInt(hex) {
    return parseInt(String(hex || '#000000').replace('#', ''), 16) || 0;
  }

  function buildCharData() {
    const clothes = [state.pants, state.shirt, state.shoes].filter((x) => x && x !== 'bare');
    const pd = {
      cranium: ['cranium', 'cranium', state.cranium],
      jaw: ['jaw', 'jaw', state.jaw],
      forehead: ['forehead', 'forehead', state.forehead || 'forehead_art1'],
      eye_L: ['eye_L', 'eye', state.eye],
      eye_R: ['eye_R', 'eye', state.eye],
      pupil_L: ['pupil_L', 'pupil', state.pupil],
      pupil_R: ['pupil_R', 'pupil', state.pupil],
      eyelid_L: ['eyelid_L', 'eyelid', state.eyelid || 'eyelid_art1'],
      eyelid_R: ['eyelid_R', 'eyelid', state.eyelid || 'eyelid_art1'],
      brow_L: ['brow_L', 'brow', state.brow],
      brow_R: ['brow_R', 'brow', state.brow],
      ear_L: ['ear_L', 'ear', state.ear],
      ear_R: ['ear_R', 'ear', state.ear],
      nose: ['nose', 'nose', state.nose],
      mouth: ['mouth', 'mouth', state.mouth || 'mouth_art1'],
      hair_front: ['hair_front', 'hair_front', state.hair_front || '_blank'],
      hair_back: ['hair_back', 'hair_back', state.hair_back || '_blank'],
      beard: ['beard', 'beard', state.beard || '_blank'],
      goatee: ['goatee', 'goatee', state.goatee || '_blank'],
      moustache: ['moustache', 'moustache', state.moustache || '_blank'],
      glasses: ['glasses', 'glasses', state.glasses || '_blank'],
      hat: ['hat', 'hat', state.hat || '_blank'],
      eyelash_L: ['eyelash_L', 'eyelash', state.eyelash || '_blank'],
      eyelash_R: ['eyelash_R', 'eyelash', state.eyelash || '_blank']
    };

    const hairNum = parseInt(String(state.hair_front || '').match(/(\d+)/)?.[1] || '1', 10) || 1;
    const cols = {
      ffcc99: hexInt(state.skinColor),
      '926715': hexInt(state.hairColor),
      '2c222b': hexInt(state.hairColor),
      '4f453e': hexInt(state.browColor),
      '36a7e9': hexInt(state.pupilColor),
      fffffe: hexInt(state.shirtColor),
      f5f5f5: hexInt(state.pantsColor),
      '422828': hexInt(state.shoesColor),
      '63300e': hexInt(state.shoesColor)
    };

    return {
      name: state.name || 'Avatar',
      head_type: 'Buddy',
      ratio: 1,
      piece_data: pd,
      mod: { hair_front: Array.from({ length: 8 }, () => ({ xs: 1, ys: 1, x: 0, y: 0 })) },
      hairstyle: state.hair_front ? (state.hairstyle ?? 1) : 0,
      beardstyle: state.beard ? (state.beardstyle ?? 1) : 0,
      backstyle: state.hair_back ? 1 : 0,
      head: {
        cranium: state.cranium, jaw: state.jaw, eye: state.eye, pupil: state.pupil,
        eyelid: state.eyelid, eyelash: state.eyelash, brow: state.brow, ear: state.ear,
        nose: state.nose, mouth: state.mouth, hair_front: state.hair_front, hair_back: state.hair_back,
        beard: state.beard, moustache: state.moustache, glasses: state.glasses, hat: state.hat,
        expression: state.exprFrame
      },
      body: {
        sex: state.sex,
        body_type: state.body_type,
        body_height: state.body_height,
        breast_type: state.breast_type,
        clothes,
        shirt: state.shirt,
        pants: state.pants,
        shoes: state.shoes
      },
      clothes,
      colours: cols,
      colors: {
        ffcc99: state.skinColor,
        '926715': state.hairColor,
        '4f453e': state.browColor,
        '36a7e9': state.pupilColor,
        fffffe: state.shirtColor,
        f5f5f5: state.pantsColor,
        '63300e': state.shoesColor
      },
      state: {
        pose_id: state.poseId || 'neutral',
        mode: 0,
        master_rotation: 0,
        action: 0,
        head_angle: 0,
        gesture: Number(state.gesture ?? 1),
        stance: Number(state.stance ?? 1),
        hand_info: [{ frame: 5, rot: 1 }, { frame: 5, rot: 1 }],
        head: {
          pupils: [{ width: 0.25, x: 0, y: 0 }, { width: 0.25, x: 0, y: 0 }],
          expression: Number(state.exprFrame) || 1,
          lids: [1, 1],
          lipsync: 1,
          h_rot: 0,
          mouth_expression: (Number(state.exprFrame) || 1) >= 2 ? 2 : 1
        }
      },
      expression: state.exprFrame,
      meta: { saved_at: new Date().toISOString(), engine: 'bitstrips-native-svg' }
    };
  }

  function applyCharData(data) {
    if (!data || typeof data !== 'object') return;
    const head = data.head || data;
    const body = data.body || {};
    const pd = head.piece_data || data.piece_data || {};
    const colors = data.colours || data.colors || {};
    if (data.name) state.name = String(data.name);

    const sx = Number(body.sex ?? data.sex);
    if (sx === 1 || sx === 2) state.sex = sx;
    if (body.body_type !== undefined) state.body_type = Number(body.body_type) || 0;
    if (body.body_height !== undefined) state.body_height = Number(body.body_height) || 0;
    if (body.breast_type !== undefined) state.breast_type = Number(body.breast_type) || 3;

    const mapFromPd = {
      cranium: 'cranium', jaw: 'jaw', eye: 'eye_L', pupil: 'pupil_L', eyelid: 'eyelid_L',
      eyelash: 'eyelash_L', brow: 'brow_L', ear: 'ear_L', nose: 'nose', mouth: 'mouth',
      hair_front: 'hair_front', hair_back: 'hair_back', beard: 'beard', goatee: 'goatee',
      moustache: 'moustache', glasses: 'glasses', hat: 'hat', forehead: 'forehead'
    };
    for (const [k, pdKey] of Object.entries(mapFromPd)) {
      if (head[k] !== undefined) {
        state[k] = head[k] && head[k] !== '_blank' ? head[k] : null;
      } else if (Array.isArray(pd[pdKey]) && pd[pdKey][2]) {
        const val = pd[pdKey][2];
        state[k] = val && val !== '_blank' ? val : null;
      }
    }

    const clothes = Array.isArray(body.clothes) ? body.clothes : (Array.isArray(data.clothes) ? data.clothes : []);
    for (const cl of clothes) {
      if (/^(shirt|sweater|jacket)/i.test(cl)) state.shirt = cl;
      else if (/^(pants|skirt)/i.test(cl)) state.pants = cl;
      else if (/^shoe/i.test(cl)) state.shoes = cl;
    }
    if (body.shirt) state.shirt = body.shirt;
    if (body.pants) state.pants = body.pants;
    if (body.shoes) state.shoes = body.shoes;

    const cSkin = normalizeHex(colors.ffcc99 || colors.skin);
    const cHair = normalizeHex(colors['926715'] || colors['2c222b'] || colors.hair);
    const cBrow = normalizeHex(colors['4f453e']);
    const cEye = normalizeHex(colors['36a7e9']);
    const cShirt = normalizeHex(colors.fffffe || colors['4c7a4a']);
    const cPants = normalizeHex(colors.f5f5f5 || colors['333f4f']);
    const cShoes = normalizeHex(colors['63300e'] || colors['422828']);
    if (cSkin) state.skinColor = cSkin;
    if (cHair) state.hairColor = cHair;
    if (cBrow) state.browColor = cBrow;
    if (cEye) state.pupilColor = cEye;
    if (cShirt) state.shirtColor = cShirt;
    if (cPants) state.pantsColor = cPants;
    if (cShoes) state.shoesColor = cShoes;

    const expr = data.state?.expression ?? data.expression ?? head.expression;
    if (expr) state.exprFrame = Math.min(8, Math.max(1, Number(expr) || 1));
    if (data.state?.pose_id) state.poseId = String(data.state.pose_id);
    if (data.state?.gesture !== undefined) state.gesture = Number(data.state.gesture) || 1;
    if (data.state?.stance !== undefined) state.stance = Number(data.state.stance) || 1;
  }

  function renderStage() {
    const mount = $('stStageViewport');
    if (!mount || !window.StudioRenderer) return;
    mount.innerHTML = window.StudioRenderer.renderAvatarSvg(state, zoomMode);
    renderStageBar();
  }

  function renderHeaderLabels() {
    $('stTitleText').textContent = t('appTitle');
    const nameIn = $('stNameInput');
    if (nameIn) {
      nameIn.placeholder = t('namePlaceholder');
      if (document.activeElement !== nameIn) nameIn.value = state.name || '';
    }
    $('stBtnRandom').innerHTML = `${icon('shuffle', 16)}<span>${t('randomize')}</span>`;
    $('stBtnZoom').innerHTML = `${icon('zoom', 16)}<span>${zoomMode === 'face' ? t('zoomFull') : t('zoomFace')}</span>`;
    $('stBtnSwf').innerHTML = `${icon('swf', 16)}<span>${t('modeSwf')}</span>`;
    $('stBtnSave').innerHTML = `${icon('save', 16)}<span>${t('save')}</span>`;
    const langSel = $('stLangSelect');
    if (langSel && window.StudioI18n) langSel.value = window.StudioI18n.getLang();
  }

  function renderStageBar() {
    const bar = $('stStageBar');
    if (!bar) return;
    const exprIds = [2, 1, 3, 4, 5, 6];
    let html = exprIds.map((id) =>
      `<button type="button" class="st-mini-pill ${state.exprFrame === id ? 'is-active' : ''}" data-expr="${id}">${t('expressions.' + id)}</button>`
    ).join('');
    html += `<button type="button" class="st-mini-pill ${state.autoBlink ? 'is-active' : ''}" data-toggle-blink="1">${icon('blink', 14)}<span>${t('autoBlink')}</span></button>`;
    html += `<button type="button" class="st-mini-pill" data-afro-preset="1">${t('afroPreset')}</button>`;
    bar.innerHTML = html;
  }

  function renderCatRail() {
    const rail = $('stCatRail');
    if (!rail) return;
    rail.innerHTML = CATEGORIES.map((c) => (
      `<button type="button" class="st-cat-tab ${activeCat === c.id ? 'is-active' : ''}" data-cat="${c.id}" title="${t('cats.' + c.id)}">
        ${icon(c.icon, 20)}
        <span>${t('cats.' + c.id)}</span>
      </button>`
    )).join('');
  }

  function partGridHtml(catKey, stateSlot, optional = false) {
    const ids = window.StudioRenderer.listCategoryIds(catKey);
    let html = '<div class="st-thumb-grid">';
    if (optional) {
      html += `<button type="button" class="st-thumb-card ${!state[stateSlot] ? 'is-active' : ''}" data-pick-slot="${stateSlot}" data-pick-val="" title="${t('none')}">
        ${icon('none', 26)}
      </button>`;
    }
    for (const id of ids) {
      const thumb = window.StudioRenderer.renderPartThumbSvg(catKey, id, state);
      if (!thumb) continue;
      html += `<button type="button" class="st-thumb-card ${state[stateSlot] === id ? 'is-active' : ''}" data-pick-slot="${stateSlot}" data-pick-val="${id}" title="${id}">
        ${thumb}
      </button>`;
    }
    html += '</div>';
    return html;
  }

  function renderOptions() {
    const box = $('stOptionsScroll');
    if (!box) return;

    if (activeCat === 'skin') {
      box.innerHTML = `<h3 class="st-section-head">${t('colors.skin')}</h3>
        <div class="st-choice-row">
          ${AFRO_SKIN_PALETTE.map((hex) => `
            <button type="button" class="st-choice-pill ${state.skinColor === hex ? 'is-active' : ''}" data-color-slot="skinColor" data-color-val="${hex}">
              <span class="st-swatch" style="background:${hex};width:20px;height:20px;pointer-events:none"></span>
              <span>${hex.toUpperCase()}</span>
            </button>`).join('')}
        </div>
        <h3 class="st-section-head">${t('cats.cranium')}</h3>
        ${partGridHtml('cranium', 'cranium', false)}`;
      return;
    }

    if (activeCat === 'hair') {
      box.innerHTML = `<h3 class="st-section-head">${t('cats.hair')}</h3>
        ${partGridHtml('hair_front', 'hair_front', true)}
        <h3 class="st-section-head">${t('labels.hairBackSection')}</h3>
        ${partGridHtml('hair_back', 'hair_back', true)}`;
      return;
    }

    if (activeCat === 'eye') {
      box.innerHTML = `<h3 class="st-section-head">${t('cats.eye')}</h3>
        ${partGridHtml('eye', 'eye', false)}
        <h3 class="st-section-head">${t('labels.eyelashSection')}</h3>
        ${partGridHtml('eyelash', 'eyelash', true)}`;
      return;
    }

    if (activeCat === 'beard') {
      box.innerHTML = `<h3 class="st-section-head">${t('labels.beardSection')}</h3>
        ${partGridHtml('beard', 'beard', true)}
        <h3 class="st-section-head">${t('labels.mustacheSection')}</h3>
        ${partGridHtml('moustache', 'moustache', true)}`;
      return;
    }

    if (activeCat === 'body') {
      const sexKey = state.sex === 2 ? 'female' : 'male';
      const builds = window.StudioRenderer.BODY_BUILD_PRESETS[sexKey];
      const heights = [[4, 'XS'], [3, 'S'], [0, 'M'], [1, 'L'], [2, 'XL']];
      box.innerHTML = `<h3 class="st-section-head">${t('labels.biotype')}</h3>
        <div class="st-choice-row">
          <button type="button" class="st-choice-pill ${state.sex === 1 ? 'is-active' : ''}" data-sex="1">${t('biotypes.male')}</button>
          <button type="button" class="st-choice-pill ${state.sex === 2 ? 'is-active' : ''}" data-sex="2">${t('biotypes.female')}</button>
        </div>
        <div class="st-choice-row">
          ${builds.map((b) => `<button type="button" class="st-choice-pill ${Number(state.body_type) === b.id ? 'is-active' : ''}" data-body-type="${b.id}">${t('biotypes.' + b.key, b.key)}</button>`).join('')}
        </div>
        <h3 class="st-section-head">Altura (SkeletonBuddy)</h3>
        <div class="st-choice-row">
          ${heights.map(([hid, lbl]) => `<button type="button" class="st-choice-pill ${Number(state.body_height) === hid ? 'is-active' : ''}" data-body-height="${hid}">${lbl}</button>`).join('')}
        </div>`;
      return;
    }

    if (activeCat === 'pose') {
      const poses = window.StudioRenderer.POSE_CATALOG || [];
      box.innerHTML = `<h3 class="st-section-head">${t('labels.pose')}</h3>
        <div class="st-choice-row">
          ${poses.map((p) => `<button type="button" class="st-choice-pill ${state.poseId === p.id ? 'is-active' : ''}" data-pose-id="${p.id}">
            ${icon('pose', 15)}<span>${t('poses.' + p.id, p.id)}</span>
          </button>`).join('')}
        </div>`;
      return;
    }

    if (activeCat === 'shirt' || activeCat === 'pants' || activeCat === 'shoes') {
      const catKey = activeCat === 'shirt' ? 'shirts' : (activeCat === 'pants' ? 'pants' : 'shoes');
      const items = window.StudioRenderer.WARDROBE_CATALOG[catKey] || [];
      box.innerHTML = `<h3 class="st-section-head">${t('cats.' + activeCat)}</h3>
        <div class="st-choice-row">
          ${items.map((item) => `<button type="button" class="st-choice-pill ${state[activeCat] === item ? 'is-active' : ''}" data-ward-slot="${activeCat}" data-ward-val="${item}">${item}</button>`).join('')}
        </div>`;
      return;
    }

    const optMap = {
      cranium: ['cranium', false], jaw: ['jaw', false], brow: ['brow', false],
      pupil: ['pupil', false], nose: ['nose', false], mouth: ['mouth', false],
      ear: ['ear', false], glasses: ['glasses', true], hat: ['hat', true]
    };
    const [slot, opt] = optMap[activeCat] || [activeCat, true];
    box.innerHTML = `<h3 class="st-section-head">${t('cats.' + activeCat)}</h3>${partGridHtml(slot, slot, opt)}`;
  }

  function renderColorDock() {
    const dock = $('stColorDock');
    if (!dock) return;
    const cat = CATEGORIES.find((c) => c.id === activeCat);
    const slots = (cat && cat.colors.length) ? cat.colors : ['skin'];
    const paletteMap = {
      skin: { stateKey: 'skinColor', label: t('colors.skin'), list: AFRO_SKIN_PALETTE },
      hair: { stateKey: 'hairColor', label: t('colors.hair'), list: HAIR_PALETTE },
      brow: { stateKey: 'browColor', label: t('colors.brow'), list: HAIR_PALETTE },
      pupil: { stateKey: 'pupilColor', label: t('colors.pupil'), list: EYE_PALETTE },
      shirt: { stateKey: 'shirtColor', label: t('colors.shirt'), list: SHIRT_PALETTE },
      pants: { stateKey: 'pantsColor', label: t('colors.pants'), list: PANTS_PALETTE },
      shoes: { stateKey: 'shoesColor', label: t('colors.shoes'), list: SHOES_PALETTE },
      glasses: { stateKey: 'glassesColor', label: t('colors.glasses'), list: GLASSES_PALETTE }
    };

    dock.innerHTML = slots.map((sl) => {
      const cfg = paletteMap[sl];
      if (!cfg) return '';
      const cur = (state[cfg.stateKey] || '').toLowerCase();
      return `<div class="st-swatch-row">
        <span class="st-swatch-lbl">${cfg.label}</span>
        ${cfg.list.map((col) => `<button type="button" class="st-swatch ${cur === col.toLowerCase() ? 'is-active' : ''}" data-color-slot="${cfg.stateKey}" data-color-val="${col}" style="background:${col}" title="${col}"></button>`).join('')}
        <input type="color" class="st-color-custom" data-color-input="${cfg.stateKey}" value="${cur}" aria-label="${cfg.label}">
      </div>`;
    }).join('');
  }

  function renderAll() {
    renderHeaderLabels();
    renderCatRail();
    renderOptions();
    renderColorDock();
    renderStage();
  }

  function applyAfroPreset() {
    Object.assign(state, {
      skinColor: '#8d5524',
      hairColor: '#1c1c1c',
      browColor: '#1c1c1c',
      pupilColor: '#4f311c',
      hair_front: 'hair_front_art30',
      hair_back: 'hair_back_art1',
      nose: 'nose_art4',
      mouth: 'mouth_art1'
    });
    renderAll();
  }

  async function randomizeAvatar() {
    const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
    const rPart = (cat) => {
      const list = window.StudioRenderer.listCategoryIds(cat);
      return list.length ? pick(list) : state[cat];
    };
    state.skinColor = pick(AFRO_SKIN_PALETTE.slice(0, 5));
    state.hairColor = pick(HAIR_PALETTE.slice(0, 4));
    state.browColor = state.hairColor;
    state.pupilColor = pick(EYE_PALETTE);
    state.shirtColor = pick(SHIRT_PALETTE);
    state.pantsColor = pick(PANTS_PALETTE);
    state.shoesColor = pick(SHOES_PALETTE);
    state.cranium = rPart('cranium');
    state.jaw = rPart('jaw');
    state.hair_front = rPart('hair_front');
    state.nose = rPart('nose');
    state.mouth = rPart('mouth');
    state.eye = rPart('eye');
    state.brow = rPart('brow');
    state.shirt = pick(['shirt01', 'shirt02', 'shirt03', 'shirt04', 'shirt05', 'sweater01', 'jacket01']);
    state.pants = pick(['pants01', 'pants02', 'pants03', 'pants05', 'pants06']);
    state.shoes = pick(['shoe01', 'shoe02', 'shoe03', 'shoe05']);
    await Promise.all([state.shirt, state.pants, state.shoes].map(window.StudioRenderer.loadWardrobeItem));
    renderAll();
  }

  async function saveAvatar() {
    const host = window.BitstripsHost;
    const data = buildCharData();
    try { localStorage.setItem('bs_studio_saved', JSON.stringify(data)); } catch (_) {}
    if (host && typeof host.setStatus === 'function') host.setStatus(t('saving'), true);

    const user = host ? host.getCurrentUser() : null;
    if (user && Number(user.user_id) > 0) {
      try {
        let thumbB64 = '';
        try { thumbB64 = await window.StudioRenderer.renderPngBase64(state, 300, 420); } catch (_) {}
        const form = new URLSearchParams({
          action: 'save',
          user_id: String(user.user_id),
          head_id: String(user.head_id || user.user_id),
          name: state.name || 'Avatar',
          char_data: JSON.stringify(data),
          thumb_png_b64: thumbB64
        });
        const resp = await fetch('/api/bitstrips_avatar.php?action=save&format=json', {
          method: 'POST',
          credentials: 'include',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: form.toString()
        });
        if (resp.ok) {
          const json = await resp.json().catch(() => ({}));
          if (json && json.ok) {
            const savedId = json.head_id || json.id || user.user_id;
            if (window.bitstrips_avatar_saved) window.bitstrips_avatar_saved(savedId);
            if (host) host.setStatus(t('savedOk') + ' (ID ' + savedId + ')', true);
            return;
          }
        }
      } catch (_) {}
    }

    if (host && typeof host.bitstripsRequireLogin === 'function') {
      host.bitstripsRequireLogin(state.name, t('savedLocal'));
    }
  }

  function wireEvents() {
    const shell = $('studioShell');
    if (!shell) return;

    shell.addEventListener('click', async (e) => {
      const catBtn = e.target.closest('[data-cat]');
      if (catBtn) {
        activeCat = catBtn.dataset.cat;
        const cfg = CATEGORIES.find((c) => c.id === activeCat);
        if (!manualZoom && cfg) zoomMode = cfg.zoom;
        renderCatRail();
        renderOptions();
        renderColorDock();
        renderHeaderLabels();
        renderStage();
        return;
      }

      const partBtn = e.target.closest('[data-pick-slot]');
      if (partBtn) {
        const sl = partBtn.dataset.pickSlot;
        state[sl] = partBtn.dataset.pickVal || null;
        renderOptions();
        renderStage();
        return;
      }

      const colBtn = e.target.closest('[data-color-slot]');
      if (colBtn) {
        const sl = colBtn.dataset.colorSlot;
        state[sl] = colBtn.dataset.colorVal;
        if (sl === 'hairColor') state.browColor = state.hairColor;
        renderColorDock();
        renderOptions();
        renderStage();
        return;
      }

      const sexBtn = e.target.closest('[data-sex]');
      if (sexBtn) {
        state.sex = Number(sexBtn.dataset.sex) || 1;
        state.body_type = state.sex === 2 ? 7 : 0;
        renderOptions();
        renderStage();
        return;
      }

      const btBtn = e.target.closest('[data-body-type]');
      if (btBtn) {
        state.body_type = Number(btBtn.dataset.bodyType) || 0;
        renderOptions();
        renderStage();
        return;
      }

      const bhBtn = e.target.closest('[data-body-height]');
      if (bhBtn) {
        state.body_height = Number(bhBtn.dataset.bodyHeight) || 0;
        renderOptions();
        renderStage();
        return;
      }

      const wardBtn = e.target.closest('[data-ward-slot]');
      if (wardBtn) {
        const sl = wardBtn.dataset.wardSlot;
        const val = wardBtn.dataset.wardVal;
        state[sl] = val;
        await window.StudioRenderer.loadWardrobeItem(val);
        renderOptions();
        renderStage();
        return;
      }

      const exprBtn = e.target.closest('[data-expr]');
      if (exprBtn) {
        state.exprFrame = Number(exprBtn.dataset.expr) || 1;
        renderStage();
        return;
      }

      const poseBtn = e.target.closest('[data-pose-id]');
      if (poseBtn) {
        const spec = window.StudioRenderer.getPoseSpec(poseBtn.dataset.poseId);
        state.poseId = spec.id;
        state.gesture = spec.gesture;
        state.stance = spec.stance;
        if (spec.expr) state.exprFrame = spec.expr;
        zoomMode = 'full';
        manualZoom = false;
        renderHeaderLabels();
        renderOptions();
        renderStage();
        return;
      }

      if (e.target.closest('[data-toggle-blink]')) {
        state.autoBlink = !state.autoBlink;
        renderStage();
        return;
      }

      if (e.target.closest('[data-afro-preset]')) {
        applyAfroPreset();
      }
    });

    shell.addEventListener('input', (e) => {
      if (e.target.matches('[data-color-input]')) {
        const sl = e.target.dataset.colorInput;
        state[sl] = e.target.value;
        if (sl === 'hairColor') state.browColor = state.hairColor;
        renderColorDock();
        renderStage();
      }
    });

    $('stNameInput').addEventListener('input', (e) => {
      state.name = e.target.value;
    });

    $('stLangSelect').addEventListener('change', (e) => {
      if (window.StudioI18n) window.StudioI18n.setLang(e.target.value);
      renderAll();
    });

    $('stBtnRandom').addEventListener('click', randomizeAvatar);
    $('stBtnZoom').addEventListener('click', () => {
      manualZoom = true;
      zoomMode = zoomMode === 'face' ? 'full' : 'face';
      renderHeaderLabels();
      renderStage();
    });
    $('stBtnSave').addEventListener('click', saveAvatar);
    $('stBtnSwf').addEventListener('click', () => {
      if (window.BitstripsHost) window.BitstripsHost.openSwfMode('Builds/CharBuilder.swf');
    });
  }

  async function initStudio(initialUser) {
    if (initialUser && initialUser.username) state.name = initialUser.username;
    if (initialUser && initialUser.char_data) {
      try {
        const parsed = typeof initialUser.char_data === 'string'
          ? JSON.parse(initialUser.char_data)
          : initialUser.char_data;
        applyCharData(parsed);
      } catch (_) {}
    } else {
      try {
        const cached = JSON.parse(localStorage.getItem('bs_studio_saved') || 'null');
        if (cached && (cached.head || cached.piece_data)) applyCharData(cached);
      } catch (_) {}
    }
    await window.StudioRenderer.ensureLoaded(state);
    wireEvents();
    renderAll();
  }

  window.StudioApp = { initStudio, renderAll, applyCharData, buildCharData };
})();
