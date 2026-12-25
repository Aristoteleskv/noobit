(() => {
  'use strict';

  const ICONS = {
    skin: '<circle cx="12" cy="12" r="8"/><path d="M9.5 14.5c.8.8 1.6 1.2 2.5 1.2s1.7-.4 2.5-1.2"/><circle cx="9.2" cy="10.5" r=".7" fill="currentColor" stroke="none"/><circle cx="14.8" cy="10.5" r=".7" fill="currentColor" stroke="none"/>',
    cranium: '<path d="M6.5 11.5C6.5 7 8.9 4 12 4s5.5 3 5.5 7.5c0 4.2-2.3 8.5-5.5 8.5s-5.5-4.3-5.5-8.5z"/>',
    jaw: '<path d="M6.5 9v3.2c0 3.8 2.4 7.3 5.5 7.8 3.1-.5 5.5-4 5.5-7.8V9"/><path d="M9 14.5h6"/>',
    hair: '<path d="M6 12c0-4.2 2.6-7.5 6-7.5s6 3.3 6 7.5"/><path d="M5.5 12c-.9 0-1.5.7-1.5 1.6 0 .8.6 1.4 1.4 1.4M18.5 12c.9 0 1.5.7 1.5 1.6 0 .8-.6 1.4-1.4 1.4"/><path d="M7.5 8.2c1.2-1.8 3-2.5 4.5-2.5 2 0 3.8 1 4.6 2.8"/>',
    brow: '<path d="M4.5 13.5c1.8-2.2 4.2-2.7 6-1.3"/><path d="M13.5 12.2c1.8-1.4 4.2-.9 6 1.3"/>',
    eye: '<path d="M3 12s3.4-5 9-5 9 5 9 5-3.4 5-9 5-9-5-9-5z"/><circle cx="12" cy="12" r="2.7"/>',
    pupil: '<circle cx="12" cy="12" r="7.5"/><circle cx="12" cy="12" r="3" fill="currentColor" stroke="none"/><circle cx="14" cy="9.5" r="1.2" fill="#fff" stroke="none"/>',
    nose: '<path d="M12.5 5.5v8.2c0 1.8-1.1 2.8-2.6 2.8-1.1 0-1.9-.6-2.1-1.5"/><path d="M12.5 15.8c1 .7 2.2.6 2.9-.4"/>',
    mouth: '<path d="M5.5 11.5c2 3.8 11 3.8 13 0"/><path d="M5.5 11.5c2.2-1.1 4.3-1.1 6.5-.2 2.2-.9 4.3-.9 6.5.2"/>',
    beard: '<path d="M6.5 10.5c0 5.2 2.3 9 5.5 9s5.5-3.8 5.5-9"/><path d="M8.5 13.5c1 1.4 2.2 2 3.5 2s2.5-.6 3.5-2"/><path d="M7 10.5h2.5M14.5 10.5H17"/>',
    ear: '<path d="M9.5 7.5c0-2.1 1.7-3.5 3.6-3.5 2.1 0 3.7 1.6 3.7 3.8 0 2.5-1.4 4.1-2.1 6-.4 1.3-.9 2.7-2.4 2.7-1.2 0-2.1-.9-2.3-2"/><path d="M12.2 8.2c1-.4 1.8.4 1.6 1.5-.2.9-1 1.4-1.5 2.1"/>',
    glasses: '<rect x="3.5" y="9" width="7" height="5.5" rx="2"/><rect x="13.5" y="9" width="7" height="5.5" rx="2"/><path d="M10.5 11.5h3"/>',
    hat: '<path d="M6 14.5c0-3.8 2.6-6.5 6-6.5s6 2.7 6 6.5"/><path d="M3.5 14.8h17"/>',
    body: '<circle cx="12" cy="5.5" r="2.3"/><path d="M7.5 10.5c0-1.3 1-2.2 2.3-2.2h4.4c1.3 0 2.3.9 2.3 2.2l-.7 5.5h-1.8v4.5h-4V16H8.2z"/>',
    shirt: '<path d="M8.5 5l-4 2.5 1.8 3.2L8.2 9.5V19h7.6V9.5l1.9 1.2 1.8-3.2L15.5 5c-.8 1.3-2 2-3.5 2s-2.7-.7-3.5-2z"/>',
    pants: '<path d="M7.5 4.5h9l1 15h-4l-1.5-8.5-1.5 8.5h-4z"/>',
    shoes: '<path d="M4.5 14.5h13.8c1.1 0 1.7.9 1.7 2v1.2H4.2v-2.8c0-.3.1-.4.3-.4z"/><path d="M7 14.5l1.3-5.5 3.8 1.5 2.6 4"/>',
    shuffle: '<path d="M16 4h4v4"/><path d="M4 18L20 4"/><path d="M16 20h4v-4"/><path d="M14.5 14.5L20 20"/><path d="M4 6l5.5 5.5"/>',
    zoom: '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3"/><path d="M11 8.2v5.6M8.2 11h5.6"/>',
    swf: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 9l5.5 3-5.5 3z"/>',
    save: '<path d="M5 4.5h11l3 3v12H5z"/><path d="M8 4.5v4.5h7V4.5"/><rect x="8.5" y="13.5" width="7" height="6"/>',
    globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.8 12h16.4"/><path d="M12 3.5c2.4 2.5 3.7 5.3 3.7 8.5s-1.3 6-3.7 8.5c-2.4-2.5-3.7-5.3-3.7-8.5s1.3-6 3.7-8.5z"/>',
    blink: '<path d="M3.5 12c2.2 3 5.2 4.5 8.5 4.5s6.3-1.5 8.5-4.5"/><path d="M6 14.5l-1.2 1.8M12 16.5v2M18 14.5l1.2 1.8"/>',
    none: '<circle cx="12" cy="12" r="8"/><path d="M7.5 16.5l9-9"/>',
    comic: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M12 4.5v15M3.5 12h17"/>',
    reload: '<path d="M20 6v5h-5"/><path d="M19.5 13.5a7.5 7.5 0 1 1-1.9-6.6L20 11"/>',
    fullscreen: '<path d="M8 4.5H4.5V8M16 4.5h3.5V8M8 19.5H4.5V16M16 19.5h3.5V16"/>',
    pose: '<circle cx="12" cy="4.8" r="2"/><path d="M12 7v5.5"/><path d="M12 9l-5-2.5"/><path d="M12 9l4.8-3.5"/><path d="M12 12.5l-3.5 7"/><path d="M12 12.5l3.5 7"/>'
  };

  function iconSvg(name, size = 20, cls = '') {
    const inner = ICONS[name] || ICONS.skin;
    return `<svg class="studio-ico ${cls}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;
  }

  window.StudioIcons = { iconSvg };
})();
