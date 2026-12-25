(() => {
  'use strict';

  const STRINGS = {
    pt: {
      appTitle: 'Bitstrips Studio',
      classicTitle: 'Bitstrips Clássico',
      charMode: 'Personagem',
      comicMode: 'Banda Desenhada',
      reloadSwf: 'Recarregar',
      fullscreen: 'Ecrã inteiro',
      namePlaceholder: 'Nome do avatar',
      modeStudio: 'Studio SVG',
      modeSwf: 'Modo Clássico (SWF)',
      randomize: 'Aleatório',
      zoomFace: 'Rosto',
      zoomFull: 'Corpo',
      save: 'Guardar',
      saving: 'A guardar...',
      savedOk: 'Avatar guardado com sucesso',
      savedLocal: 'Guardado localmente (sem sessão ativa no rede-social-dev).',
      loginHint: 'Sem sessão ativa no rede-social-dev: inicia sessão ou usa o registo.',
      loginLink: 'Entrar na conta',
      none: 'Nenhum',
      autoBlink: 'Piscar',
      afroPreset: 'Padrão Afro',
      cats: {
        skin: 'Pele',
        cranium: 'Rosto',
        jaw: 'Maxilar',
        hair: 'Cabelo',
        brow: 'Sobrancelhas',
        eye: 'Olhos',
        pupil: 'Íris',
        nose: 'Nariz',
        mouth: 'Boca',
        beard: 'Barba',
        ear: 'Orelhas',
        glasses: 'Óculos',
        hat: 'Chapéu',
        body: 'Corpo',
        pose: 'Poses',
        shirt: 'Camisa',
        pants: 'Calça',
        shoes: 'Calçado'
      },
      colors: {
        skin: 'Tom de pele',
        hair: 'Cor do cabelo',
        brow: 'Cor das sobrancelhas',
        pupil: 'Cor dos olhos',
        shirt: 'Cor da camisa',
        pants: 'Cor da calça',
        shoes: 'Cor do calçado',
        glasses: 'Cor da armação',
        lips: 'Tom labial'
      },
      expressions: {
        1: 'Neutro',
        2: 'Feliz',
        3: 'Sorridente',
        4: 'Surpreso',
        5: 'Triste',
        6: 'Sério'
      },
      biotypes: {
        male: 'Masculino',
        female: 'Feminino',
        athletic: 'Atlético',
        heavy: 'Robusto'
      },
      poses: {
        neutral: 'Neutro',
        wave: 'Acenar',
        happy: 'Feliz',
        laugh: 'Rir',
        surprised: 'Surpreso',
        thinking: 'Pensar',
        cool: 'Fixe',
        sad: 'Triste',
        angry: 'Zangado',
        walk: 'Andar',
        run: 'Correr',
        sit: 'Sentado',
        dance: 'Dançar',
        celebrate: 'Celebrar'
      },
      clothes: {
        crew: 'Camiseta',
        collar: 'Camisa Polo',
        hoodie: 'Moletom',
        jacket: 'Jaqueta',
        jeans: 'Calça Jeans',
        chinos: 'Calça Social',
        shorts: 'Bermuda',
        sneaker: 'Tênis',
        boot: 'Bota',
        loafer: 'Sapato'
      },
      labels: {
        biotype: 'Biótipo & Anatomia',
        pose: 'Pose do Avatar',
        shirtStyle: 'Modelo da Parte Superior',
        pantsStyle: 'Modelo da Parte Inferior',
        shoeStyle: 'Modelo do Calçado',
        beardSection: 'Barba & Cavaignac',
        mustacheSection: 'Bigode',
        hairBackSection: 'Camada Traseira',
        eyelashSection: 'Cílios',
        textureToggle: 'Textura & Dobras 3D'
      }
    },
    en: {
      appTitle: 'Bitstrips Studio',
      classicTitle: 'Bitstrips Classic',
      charMode: 'Character',
      comicMode: 'Comic',
      reloadSwf: 'Reload',
      fullscreen: 'Fullscreen',
      namePlaceholder: 'Nome do avatar',
      modeStudio: 'SVG Studio',
      modeSwf: 'Classic Mode (SWF)',
      randomize: 'Randomize',
      zoomFace: 'Face',
      zoomFull: 'Full Body',
      save: 'Save',
      saving: 'Saving...',
      savedOk: 'Avatar saved successfully',
      savedLocal: 'Saved locally (no active rede-social-dev session).',
      loginHint: 'Not signed in on rede-social-dev: sign in to sync your profile.',
      loginLink: 'Sign in',
      none: 'None',
      autoBlink: 'Blink',
      afroPreset: 'Afro Preset',
      cats: {
        skin: 'Skin',
        cranium: 'Face Shape',
        jaw: 'Jawline',
        hair: 'Hair',
        brow: 'Eyebrows',
        eye: 'Eyes',
        pupil: 'Iris',
        nose: 'Nose',
        mouth: 'Mouth',
        beard: 'Facial Hair',
        ear: 'Ears',
        glasses: 'Glasses',
        hat: 'Hat',
        body: 'Body',
        pose: 'Poses',
        shirt: 'Tops',
        pants: 'Bottoms',
        shoes: 'Footwear'
      },
      colors: {
        skin: 'Skin tone',
        hair: 'Hair color',
        brow: 'Brow color',
        pupil: 'Eye color',
        shirt: 'Top color',
        pants: 'Bottom color',
        shoes: 'Shoe color',
        glasses: 'Frame color',
        lips: 'Lip tone'
      },
      expressions: {
        1: 'Neutral',
        2: 'Happy',
        3: 'Cheerful',
        4: 'Surprised',
        5: 'Sad',
        6: 'Focused'
      },
      biotypes: {
        male: 'Masculine',
        female: 'Feminine',
        athletic: 'Athletic',
        heavy: 'Broad'
      },
      poses: {
        relaxed: 'Relaxed',
        confident: 'Confident',
        wave: 'Waving',
        explaining: 'Dynamic'
      },
      clothes: {
        crew: 'T-Shirt',
        collar: 'Polo Shirt',
        hoodie: 'Hoodie',
        jacket: 'Jacket',
        jeans: 'Jeans',
        chinos: 'Chinos',
        shorts: 'Shorts',
        sneaker: 'Sneakers',
        boot: 'Boots',
        loafer: 'Loafers'
      },
      labels: {
        biotype: 'Body Type & Anatomy',
        pose: 'Avatar Pose',
        shirtStyle: 'Top Style',
        pantsStyle: 'Bottom Style',
        shoeStyle: 'Footwear Style',
        beardSection: 'Beard & Goatee',
        mustacheSection: 'Mustache',
        hairBackSection: 'Back Hair Layer',
        eyelashSection: 'Eyelashes',
        textureToggle: 'Fabric Folds & Texture'
      }
    },
    es: {
      appTitle: 'Bitstrips Studio',
      classicTitle: 'Bitstrips Clásico',
      charMode: 'Personaje',
      comicMode: 'Cómic',
      reloadSwf: 'Recargar',
      fullscreen: 'Pantalla completa',
      namePlaceholder: 'Nombre del avatar',
      modeStudio: 'Estudio SVG',
      modeSwf: 'Modo Clásico (SWF)',
      randomize: 'Aleatorio',
      zoomFace: 'Rostro',
      zoomFull: 'Cuerpo',
      save: 'Guardar',
      saving: 'Guardando...',
      savedOk: 'Avatar guardado correctamente',
      savedLocal: 'Guardado localmente (sin sesión activa en rede-social-dev).',
      loginHint: 'Sin sesión en rede-social-dev: inicia sesión para sincronizar.',
      loginLink: 'Iniciar sesión',
      none: 'Ninguno',
      autoBlink: 'Parpadeo',
      afroPreset: 'Estilo Afro',
      cats: {
        skin: 'Piel',
        cranium: 'Rostro',
        jaw: 'Mandíbula',
        hair: 'Cabello',
        brow: 'Cejas',
        eye: 'Ojos',
        pupil: 'Iris',
        nose: 'Nariz',
        mouth: 'Boca',
        beard: 'Barba',
        ear: 'Orejas',
        glasses: 'Gafas',
        hat: 'Sombrero',
        body: 'Cuerpo',
        pose: 'Poses',
        shirt: 'Camisa',
        pants: 'Pantalón',
        shoes: 'Calzado'
      },
      colors: {
        skin: 'Tono de piel',
        hair: 'Color de cabello',
        brow: 'Color de cejas',
        pupil: 'Color de ojos',
        shirt: 'Color superior',
        pants: 'Color inferior',
        shoes: 'Color calzado',
        glasses: 'Color montura',
        lips: 'Tono labios'
      },
      expressions: {
        1: 'Neutral',
        2: 'Feliz',
        3: 'Sonriente',
        4: 'Sorpresa',
        5: 'Triste',
        6: 'Serio'
      },
      biotypes: {
        male: 'Masculino',
        female: 'Femenino',
        athletic: 'Atlético',
        heavy: 'Robusto'
      },
      poses: {
        neutral: 'Neutral',
        wave: 'Saludar',
        happy: 'Feliz',
        laugh: 'Reír',
        surprised: 'Sorpresa',
        thinking: 'Pensar',
        cool: 'Genial',
        sad: 'Triste',
        angry: 'Enojado',
        walk: 'Caminar',
        run: 'Correr',
        sit: 'Sentado',
        dance: 'Bailar',
        celebrate: 'Celebrar'
      },
      clothes: {
        crew: 'Camiseta',
        collar: 'Camisa Polo',
        hoodie: 'Sudadera',
        jacket: 'Chaqueta',
        jeans: 'Vaqueros',
        chinos: 'Pantalón Formal',
        shorts: 'Bermudas',
        sneaker: 'Zapatillas',
        boot: 'Botas',
        loafer: 'Zapatos'
      },
      labels: {
        biotype: 'Biotipo y Anatomía',
        pose: 'Pose del Avatar',
        shirtStyle: 'Estilo Superior',
        pantsStyle: 'Estilo Inferior',
        shoeStyle: 'Estilo de Calzado',
        beardSection: 'Barba y Perilla',
        mustacheSection: 'Bigote',
        hairBackSection: 'Capa Trasera',
        eyelashSection: 'Pestañas',
        textureToggle: 'Pliegues y Textura'
      }
    },
    fr: {
      appTitle: 'Bitstrips Studio',
      classicTitle: 'Bitstrips Classique',
      charMode: 'Personnage',
      comicMode: 'Bande Dessinée',
      reloadSwf: 'Recharger',
      fullscreen: 'Plein écran',
      namePlaceholder: "Nom de l'avatar",
      modeStudio: 'Studio SVG',
      modeSwf: 'Mode Classique (SWF)',
      randomize: 'Aléatoire',
      zoomFace: 'Visage',
      zoomFull: 'Corps',
      save: 'Enregistrer',
      saving: 'Enregistrement...',
      savedOk: 'Avatar enregistré avec succès',
      savedLocal: 'Enregistré localement (aucune session rede-social-dev).',
      loginHint: 'Non connecté à rede-social-dev : connectez-vous pour synchroniser.',
      loginLink: 'Se connecter',
      none: 'Aucun',
      autoBlink: 'Cligner',
      afroPreset: 'Style Afro',
      cats: {
        skin: 'Peau',
        cranium: 'Visage',
        jaw: 'Mâchoire',
        hair: 'Cheveux',
        brow: 'Sourcils',
        eye: 'Yeux',
        pupil: 'Iris',
        nose: 'Nez',
        mouth: 'Bouche',
        beard: 'Barbe',
        ear: 'Oreilles',
        glasses: 'Lunettes',
        hat: 'Chapeau',
        body: 'Corps',
        pose: 'Poses',
        shirt: 'Haut',
        pants: 'Bas',
        shoes: 'Chaussures'
      },
      colors: {
        skin: 'Teint de peau',
        hair: 'Couleur des cheveux',
        brow: 'Couleur des sourcils',
        pupil: 'Couleur des yeux',
        shirt: 'Couleur du haut',
        pants: 'Couleur du bas',
        shoes: 'Couleur chaussures',
        glasses: 'Couleur monture',
        lips: 'Teinte des lèvres'
      },
      expressions: {
        1: 'Neutre',
        2: 'Heureux',
        3: 'Souriant',
        4: 'Surpris',
        5: 'Triste',
        6: 'Sérieux'
      },
      biotypes: {
        male: 'Masculin',
        female: 'Féminin',
        athletic: 'Athlétique',
        heavy: 'Robuste'
      },
      poses: {
        neutral: 'Neutre',
        wave: 'Saluer',
        happy: 'Heureux',
        laugh: 'Rire',
        surprised: 'Surpris',
        thinking: 'Réfléchir',
        cool: 'Cool',
        sad: 'Triste',
        angry: 'Fâché',
        walk: 'Marcher',
        run: 'Courir',
        sit: 'Assis',
        dance: 'Danser',
        celebrate: 'Célébrer'
      },
      clothes: {
        crew: 'T-Shirt',
        collar: 'Polo',
        hoodie: 'Sweat',
        jacket: 'Veste',
        jeans: 'Jean',
        chinos: 'Pantalon',
        shorts: 'Short',
        sneaker: 'Baskets',
        boot: 'Bottes',
        loafer: 'Chaussures'
      },
      labels: {
        biotype: 'Morphologie & Anatomie',
        pose: "Pose de l'Avatar",
        shirtStyle: 'Style du Haut',
        pantsStyle: 'Style du Bas',
        shoeStyle: 'Chaussures',
        beardSection: 'Barbe & Bouc',
        mustacheSection: 'Moustache',
        hairBackSection: 'Arrière des Cheveux',
        eyelashSection: 'Cils',
        textureToggle: 'Plis & Texture'
      }
    }
  };

  let currentLang = (() => {
    try {
      const q = new URLSearchParams(location.search).get('lang');
      const stored = localStorage.getItem('bs_studio_lang');
      const cand = (q || stored || 'pt').toLowerCase().slice(0, 2);
      return STRINGS[cand] ? cand : 'pt';
    } catch (_) {
      return 'pt';
    }
  })();

  function getLang() {
    return currentLang;
  }

  function setLang(lang) {
    const k = String(lang || 'pt').toLowerCase().slice(0, 2);
    if (!STRINGS[k]) return currentLang;
    currentLang = k;
    try { localStorage.setItem('bs_studio_lang', k); } catch (_) {}
    document.documentElement.lang = k;
    return currentLang;
  }

  function t(path, fallback) {
    const parts = String(path || '').split('.');
    let node = STRINGS[currentLang] || STRINGS.pt;
    for (const p of parts) {
      if (node && Object.prototype.hasOwnProperty.call(node, p)) {
        node = node[p];
      } else {
        node = undefined;
        break;
      }
    }
    if (node !== undefined) return node;
    let enNode = STRINGS.pt;
    for (const p of parts) {
      enNode = enNode && enNode[p];
    }
    return enNode !== undefined ? enNode : (fallback || path);
  }

  window.StudioI18n = { getLang, setLang, t, LANGS: ['pt', 'en', 'es', 'fr'] };
})();
