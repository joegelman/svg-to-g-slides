// Icon finder (1.5): a floating palette over the slide canvas, opened from
// the rail's Icons button or ⌥2. Search the svgslid.es library, click to
// place, ⇧-click to pick several, and swap a placed icon for another.
//
// Taste comes from the deck: new icons take the set, style, weight and
// color of the icons already placed in this deck (remembered per object on
// this computer, checked against the filmstrip so deleted ones drop out),
// so a deck reads as one hand drew it. House sets lead; all 257 sets are a
// toggle away.
//
// Search goes to svgslid.es (public, no cookies) through the service
// worker; the SVG is converted here in the page with the same converter as
// a drop, and lands with the same scripted paste. Loaded after
// shape-tools.js, whose SVG2S_SHAPES.host gives the shared pieces.

console.log('[svg2slides] icon-finder.js loaded');

(() => {
  if (typeof SB === 'undefined' || !self.SVG2S_SHAPES || !self.SVG2S_SHAPES.host || !self.SVG2S_CONVERT) {
    console.warn('[svg2slides] icon finder: missing SB, shape tools or converter');
    return;
  }
  const H = self.SVG2S_SHAPES.host;
  const FONT = "'Google Sans', Roboto, Arial, sans-serif";
  const ACCENT = '#0b57d0';
  // Slides' page units: 36,576 an inch, 508 a point (a 16:9 slide is 365,760
  // wide). The converter's "points" land at 12700/30 units each (it counts 30
  // EMU a unit, the page 25), so its inputs are scaled to that.
  const EMU_PER_PT = (SB.UNITS_PER_IN || 36576) / 72;
  const CONV_PER_PT = 12700 / 30;
  const SIZES = { S: 28, M: 40, L: 64 }; // points, on a 720-point-wide slide
  const SPOT_SCALE = 1.6; // color illustrations land bigger
  const presId = (location.pathname.match(/\/presentation\/d\/([^/]+)/) || [])[1] || 'deck';

  // ── House sets ──────────────────────────────────────────────────────────
  // Each set's own variant names, so a search keeps one drawing per idea:
  // base() strips the variant, rank() says how well a variant fits the
  // chosen style (lower is better, 9 = leave out).
  const HOUSE = [
    { p: 'lucide', name: 'Lucide', stroke: true, solid: false, base: (n) => n, rank: () => 0 },
    { p: 'ph', name: 'Phosphor', stroke: false, solid: true,
      base: (n) => n.replace(/-(bold|fill|duotone|light|thin)$/, ''),
      rank: (n, v) => { const s = (n.match(/-(bold|fill|duotone|light|thin)$/) || [, ''])[1]; return v === 'solid' ? (s === 'fill' ? 0 : s === '' ? 5 : 9) : (s === '' ? 0 : 9); } },
    { p: 'tabler', name: 'Tabler', stroke: true, solid: true,
      base: (n) => n.replace(/-filled$/, ''),
      rank: (n, v) => (v === 'solid' ? (/-filled$/.test(n) ? 0 : 5) : (/-filled$/.test(n) ? 9 : 0)) },
    { p: 'material-symbols', name: 'Material', stroke: false, solid: true,
      base: (n) => n.replace(/-(outline-)?(rounded|sharp)$|-outline$/, ''),
      rank: (n, v) => {
        if (v === 'solid') return /-outline-rounded$/.test(n) ? 5 : /-rounded$/.test(n) ? 0 : 9;
        return /-outline-rounded$/.test(n) ? 0 : /-rounded$/.test(n) ? 1 : 9;
      } },
    { p: 'heroicons', name: 'Heroicons', stroke: false, solid: true,
      base: (n) => n.replace(/-(16-solid|20-solid|solid)$/, ''),
      rank: (n, v) => (/-(16|20)-solid$/.test(n) ? 9 : v === 'solid' ? (/-solid$/.test(n) ? 0 : 5) : (/-solid$/.test(n) ? 9 : 0)) },
    { p: 'iconoir', name: 'Iconoir', stroke: true, solid: true,
      base: (n) => n.replace(/-solid$/, ''),
      rank: (n, v) => (v === 'solid' ? (/-solid$/.test(n) ? 0 : 5) : (/-solid$/.test(n) ? 9 : 0)) },
    { p: 'ri', name: 'Remix', stroke: false, solid: true,
      base: (n) => n.replace(/-(line|fill)$/, ''),
      rank: (n, v) => (v === 'solid' ? (/-fill$/.test(n) ? 0 : /-line$/.test(n) ? 5 : 3) : (/-line$/.test(n) ? 0 : /-fill$/.test(n) ? 9 : 3)) },
    { p: 'fluent', name: 'Fluent', stroke: false, solid: true,
      base: (n) => n.replace(/-\d+-(regular|filled|color)$/, ''),
      rank: (n, v) => {
        const m = n.match(/-(\d+)-(regular|filled|color)$/);
        if (!m || m[2] === 'color') return 9;
        const near = m[1] === '24' ? 0 : m[1] === '20' ? 1 : 2;
        return v === 'solid' ? (m[2] === 'filled' ? near : 9) : (m[2] === 'regular' ? near : 9);
      } },
  ];
  const SET = Object.fromEntries(HOUSE.map((h) => [h.p, h]));
  const SPOT_SET = 'fluent-emoji-flat';
  // What a slide reaches for, before you type.
  const SPOT_PICKS = ['rocket', 'light-bulb', 'chart-increasing', 'handshake', 'trophy', 'bullseye', 'busts-in-silhouette', 'globe-showing-americas', 'money-bag', 'high-voltage', 'locked', 'seedling'];
  // Words people type for slides that icon names rarely use: also searched
  // when the word alone finds little.
  const SYN = {
    growth: ['trending up', 'chart', 'sprout', 'plant'], grow: ['trending up', 'sprout'], increase: ['trending up', 'arrow up'],
    revenue: ['chart', 'dollar', 'coin'], sales: ['chart', 'cart', 'dollar'], profit: ['dollar', 'trending up'],
    team: ['users', 'people', 'group'], people: ['users', 'person'], customer: ['user', 'users', 'person'], customers: ['users', 'people'],
    idea: ['lightbulb', 'bulb'], ideas: ['lightbulb', 'bulb'], innovation: ['lightbulb', 'rocket', 'sparkle'], insight: ['lightbulb', 'eye'],
    security: ['shield', 'lock'], secure: ['shield', 'lock'], safe: ['shield', 'lock'], privacy: ['lock', 'eye off', 'shield'], trust: ['shield', 'handshake'],
    speed: ['zap', 'bolt', 'gauge', 'lightning'], fast: ['zap', 'bolt', 'lightning'], quick: ['zap', 'bolt'], performance: ['gauge', 'zap'],
    time: ['clock', 'hourglass', 'timer'], deadline: ['calendar', 'clock'], schedule: ['calendar', 'clock'],
    money: ['dollar', 'coin', 'wallet', 'banknote'], cost: ['dollar', 'coin', 'tag'], price: ['tag', 'dollar'], finance: ['dollar', 'chart', 'bank'],
    goal: ['target', 'flag', 'trophy'], goals: ['target', 'flag'], objective: ['target', 'flag'], win: ['trophy', 'award', 'medal'], success: ['trophy', 'check', 'award'],
    tech: ['cpu', 'chip', 'code', 'server'], technology: ['cpu', 'chip', 'laptop'], ai: ['sparkles', 'cpu', 'brain', 'robot'], data: ['database', 'chart', 'server'],
    location: ['map pin', 'map', 'globe'], global: ['globe', 'world'], world: ['globe', 'earth'], international: ['globe', 'world'],
    communication: ['chat', 'message', 'mail'], contact: ['mail', 'phone', 'message'], feedback: ['message', 'chat', 'star'],
    partner: ['handshake', 'users'], partnership: ['handshake', 'link'], deal: ['handshake', 'contract'], agreement: ['handshake', 'file check'],
    launch: ['rocket', 'send'], start: ['rocket', 'play', 'flag'], process: ['workflow', 'git', 'arrow right', 'steps'], strategy: ['chess', 'target', 'map'],
    problem: ['alert', 'warning', 'puzzle'], solution: ['puzzle', 'lightbulb', 'check'], question: ['help', 'question'], risk: ['alert', 'warning', 'shield'],
    education: ['graduation', 'book', 'school'], learning: ['book', 'graduation'], health: ['heart', 'activity', 'stethoscope'],
    support: ['headset', 'life buoy', 'hand helping', 'help'], help: ['life buoy', 'headset', 'question'], service: ['headset', 'concierge', 'hand helping'],
    onboarding: ['door open', 'user plus', 'rocket', 'map'], welcome: ['hand', 'door open', 'smile'], signup: ['user plus', 'log in'],
    pricing: ['tag', 'dollar', 'receipt', 'badge percent'], discount: ['badge percent', 'tag'], payment: ['credit card', 'wallet'], budget: ['wallet', 'piggy bank', 'calculator'],
    quality: ['badge check', 'award', 'star'], review: ['star', 'message'], rating: ['star'], loyalty: ['heart', 'award', 'repeat'], retention: ['repeat', 'heart', 'magnet'],
    community: ['users', 'globe', 'heart'], culture: ['heart', 'users', 'smile'], hiring: ['user plus', 'briefcase'], career: ['briefcase', 'trending up'],
    product: ['box', 'package'], shipping: ['truck', 'package'], delivery: ['truck', 'package'], market: ['store', 'chart', 'globe'], marketing: ['megaphone', 'target'],
    analytics: ['chart', 'pie chart', 'activity'], report: ['file text', 'chart'], research: ['search', 'microscope', 'flask'], science: ['flask', 'atom', 'microscope'],
    cloud: ['cloud', 'server'], network: ['network', 'share', 'wifi'], integration: ['plug', 'puzzle', 'link'], automation: ['workflow', 'bot', 'zap'], settings: ['settings', 'sliders'],
    mobile: ['smartphone', 'tablet'], email: ['mail', 'inbox'], calendar: ['calendar'], meeting: ['users', 'calendar', 'video'], presentation: ['presentation', 'projector'],
    environment: ['leaf', 'globe', 'recycle'], sustainability: ['leaf', 'recycle', 'sprout'], energy: ['zap', 'battery', 'sun'], home: ['house', 'home'],
    weather: ['cloud sun', 'cloud rain', 'sun', 'umbrella'], climate: ['thermometer', 'leaf', 'globe'], travel: ['plane', 'luggage', 'map'], food: ['utensils', 'apple', 'coffee'],
    car: ['car'], transport: ['bus', 'train', 'car'], building: ['building', 'landmark'], office: ['building', 'briefcase'], factory: ['factory'], manufacturing: ['factory', 'cog'],
    music: ['music', 'headphones'], video: ['video', 'film', 'play'], photo: ['camera', 'image'], design: ['palette', 'pen tool', 'brush'], writing: ['pen', 'pencil', 'notebook'],
    award: ['award', 'trophy', 'medal'], celebrate: ['party popper', 'sparkles'], love: ['heart'], happy: ['smile'], sad: ['frown'], warningsign: ['alert triangle'],
    legal: ['scale', 'gavel', 'file text'], compliance: ['shield check', 'clipboard check', 'scale'], warning: ['alert triangle', 'warning'], done: ['check', 'circle check'],
  };

  // ── Data ────────────────────────────────────────────────────────────────
  // Through the service worker (an extension origin; svgslid.es answers any
  // origin). Tests swap the fetcher.
  let fetcher = (path) => new Promise((res) => {
    try {
      chrome.runtime.sendMessage({ icons: path }, (r) => {
        if (chrome.runtime.lastError) { res(null); return; }
        res(r && r.ok ? r.json : null);
      });
    } catch { res(null); }
  });
  const cache = new Map();
  async function api(path) {
    if (cache.has(path)) return cache.get(path);
    // A request the service worker never answers (it can be stopped
    // mid-fetch) gives up after 8 s and isn't kept.
    const timeout = new Promise((res) => setTimeout(() => res(null), 8000));
    const p = Promise.race([fetcher(path), timeout]).then((j) => { if (!j) cache.delete(path); return j; });
    cache.set(path, p);
    if (cache.size > 120) cache.delete(cache.keys().next().value);
    return p;
  }
  const qs = (o) => Object.entries(o).filter(([, v]) => v !== '' && v != null).map(([k, v]) => k + '=' + encodeURIComponent(v)).join('&');
  const keyOf = (it) => it.set + ':' + it.name;
  const isMono = (it) => it.style !== 'color' && it.set !== SPOT_SET;

  // Keeps one drawing per idea in the chosen style, in the server's order.
  function tidy(items, set, variant) {
    const H1 = SET[set];
    if (!H1) return items;
    const best = new Map();
    items.forEach((it, i) => {
      const r = H1.rank(it.name, variant);
      if (r >= 9) return;
      const b = H1.base(it.name);
      const cur = best.get(b);
      if (!cur || r < cur.r) best.set(b, { r, i: cur ? Math.min(cur.i, i) : i, it });
    });
    return [...best.values()].sort((a, b) => a.i - b.i).map((x) => x.it);
  }

  // ── Stored per deck: what we placed, the style in hand, recent picks ──
  let store = { meta: {}, defs: {}, recent: [], prefs: {} };
  const STORE_KEY = 'iconFinder';
  try {
    chrome.storage.local.get(STORE_KEY, (v) => {
      const s = (v && v[STORE_KEY]) || {};
      store = { meta: s.meta || {}, defs: s.defs || {}, recent: s.recent || [], prefs: s.prefs || {} };
    });
  } catch { /* storage unavailable */ }
  let saveT = 0;
  function save() {
    clearTimeout(saveT);
    saveT = setTimeout(() => {
      // Keep it small: the newest 600 objects across decks, defs they use.
      const ids = Object.entries(store.meta).sort((a, b) => (b[1].t || 0) - (a[1].t || 0)).slice(0, 600);
      store.meta = Object.fromEntries(ids);
      const used = new Set(ids.map(([, m]) => m.k).concat(store.recent));
      store.defs = Object.fromEntries(Object.entries(store.defs).filter(([k]) => used.has(k)));
      try { chrome.storage.local.set({ [STORE_KEY]: store }); } catch { /* storage unavailable */ }
    }, 400);
  }
  function rememberDef(it) {
    store.defs[keyOf(it)] = { set: it.set, name: it.name, vb: it.vb, body: it.body, style: it.style, kind: it.kind, credit: !!it.credit };
  }
  // Objects in this deck that we placed and that are still there (every
  // slide's objects are drawn in the filmstrip, ids and all).
  function deckIcons() {
    const out = [];
    Object.entries(store.meta).forEach(([id, m]) => {
      if (m.p !== presId) return;
      if (!document.querySelector(`[id^="filmstrip-slide-"][id$="-${CSS.escape(id)}"], [id="editor-${CSS.escape(id)}"]`)) return;
      out.push(Object.assign({ id }, m));
    });
    return out;
  }
  const DEFAULT_STYLE = { set: 'lucide', variant: 'outline', w: 1.5, color: '#202124', size: 'M' };
  // The deck's style: what most of its icons use; else what you last used here.
  function deckStyle(icons) {
    const ic = (icons || deckIcons()).filter((m) => m.st && SET[m.st.set]);
    if (!ic.length) return null;
    const most = (f) => { const n = new Map(); ic.forEach((m) => { const v = f(m); n.set(v, (n.get(v) || 0) + 1); }); return [...n.entries()].sort((a, b) => b[1] - a[1])[0][0]; };
    return { set: most((m) => m.st.set), variant: most((m) => m.st.variant), w: most((m) => m.st.w), color: most((m) => m.st.color), size: most((m) => m.st.size || 'M') };
  }
  const sameStyle = (a, b) => !!a && !!b && a.set === b.set && a.variant === b.variant && (!SET[a.set].stroke || a.variant === 'solid' || a.w === b.w) && a.color.toLowerCase() === b.color.toLowerCase();

  // ── SVG for an icon in a style ──────────────────────────────────────────
  function svgFor(it, st) {
    const [l, t, w, h] = it.vb;
    let body = it.body;
    if (isMono(it)) {
      body = body.replace(/currentColor/g, st.color);
      if (SET[it.set] && SET[it.set].stroke && st.variant !== 'solid') body = body.replace(/stroke-width="[\d.]+"/g, `stroke-width="${Math.round(st.w * w / 24 * 100) / 100}"`);
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="${l} ${t} ${w} ${h}">${body}</svg>`;
  }
  // Tiles show the icon as it will land (an <img> of the SVG: Slides allows
  // no markup strings, and an image needs none).
  const urls = new Map();
  function urlFor(it, st) {
    const k = keyOf(it) + '|' + (isMono(it) ? st.color + '|' + st.w + '|' + st.variant : '');
    let u = urls.get(k);
    if (!u) {
      u = URL.createObjectURL(new Blob([svgFor(it, st)], { type: 'image/svg+xml' }));
      urls.set(k, u);
      if (urls.size > 600) { const [k0, u0] = urls.entries().next().value; URL.revokeObjectURL(u0); urls.delete(k0); }
    }
    return u;
  }

  // ── Geometry ────────────────────────────────────────────────────────────
  // Page units are EMU; the page CTM maps them to the screen.
  function pageMap() {
    const ctm = SB.pageCTM();
    const inv = ctm && SB.matInv(ctm);
    if (!inv) return null;
    const bg = SB.currentPageBg();
    const r = bg && bg.getBoundingClientRect();
    return { ctm, inv, slide: r, scale: Math.hypot(ctm[0], ctm[1]) || 1 };
  }
  // Icons for one paste: [{ it, cx, cy, sizeEmu }] → resolved entries.
  function build(list, st) {
    const out = [];
    list.forEach((p) => {
      const sizePt = p.sizeEmu / CONV_PER_PT;
      const b = SVG2S_CONVERT.buildClipBundleAt([svgFor(p.it, st)], p.cx / CONV_PER_PT, p.cy / CONV_PER_PT, sizePt, sizePt);
      const r = SB.unwrap(b[SB.MIME]);
      if (r) out.push(...r);
    });
    return out;
  }
  const clientRectOf = (id) => { const g = SB.elementFor(id); const r = g && g.getBoundingClientRect(); return r && r.width ? r : null; };

  // ── The palette ─────────────────────────────────────────────────────────
  let ui = null;
  const S = {
    q: '', style: Object.assign({}, DEFAULT_STYLE), styleOpen: false, all: false,
    results: [], spots: [], others: {}, loading: false, picks: [], arrange: 'row', note: '', credit: null,
    replace: null, replaceAll: false, lastPlaced: null, seq: 0,
    // What the finder itself just placed (and so selected): picking again
    // places another, rather than swapping it out.
    ours: new Set(),
    // Everything below the recommended set, a page at a time.
    ev: { key: '', items: [], page: 0, total: 0, loading: false, done: true },
  };
  const el = (tag, attrs = {}, ...kids) => {
    const e = document.createElement(tag);
    Object.entries(attrs).forEach(([k, v]) => { if (v != null && v !== false) e.setAttribute(k, v === true ? '' : v); });
    kids.forEach((c) => { if (c != null && c !== false) e.append(c); });
    return e;
  };
  const sv = (d, size = 18, sw = 2) => {
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    s.setAttribute('width', size); s.setAttribute('height', size); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', 'currentColor'); p.setAttribute('stroke-width', sw);
    p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round');
    s.append(p);
    return s;
  };
  const GL = {
    search: 'M21 21l-4.34-4.34 M3 11a8 8 0 1 0 16 0a8 8 0 1 0 -16 0',
    x: 'M18 6L6 18M6 6l12 12',
    chev: 'M6 9l6 6l6-6',
    check: 'M20 6L9 17l-5-5',
  };
  const CSS_TEXT = `
    .ifp { position: fixed; z-index: 6; width: 372px; display: flex; flex-direction: column; background: #ffffff; border-radius: 20px;
           box-shadow: 0 1px 2px rgba(60,64,67,.3), 0 4px 12px 3px rgba(60,64,67,.15); font: 400 13px/1.35 ${FONT}; color: #1f1f1f; overflow: hidden; }
    .ifp button { font: inherit; }
    .ifp .hd { flex: none; display: flex; align-items: center; gap: 8px; padding: 10px 10px 0 16px; cursor: move; }
    .ifp .hd .t { flex: 1; font-size: 13px; font-weight: 500; }
    .ifp .hd .k { font-size: 11px; color: #5e5e5e; }
    .ifp .ib { width: 32px; height: 32px; border: 0; padding: 0; border-radius: 16px; background: transparent; color: #444746; cursor: pointer; display: flex; align-items: center; justify-content: center; flex: none; }
    .ifp .ib:hover { background: rgba(68,71,70,.08); }
    .ifp .rp { flex: none; display: flex; align-items: center; gap: 8px; margin: 8px 12px 0; padding: 6px 6px 6px 12px; border-radius: 14px; background: #e8f0fe; }
    .ifp .rp .t { flex: 1; min-width: 0; font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .ifp .seg { display: flex; background: #ffffff; border-radius: 14px; padding: 2px; }
    .ifp .seg button { height: 26px; padding: 0 10px; border: 0; border-radius: 13px; background: transparent; color: #444746; font-size: 12px; cursor: pointer; }
    .ifp .seg button.on { background: #d3e3fd; color: #041e49; }
    .ifp .sb { flex: none; margin: 10px 12px 8px; display: flex; align-items: center; gap: 10px; height: 42px; padding: 0 6px 0 14px; border-radius: 21px; background: #f0f4f9; color: #444746; }
    .ifp .sb input { flex: 1; min-width: 0; border: 0; outline: none; background: transparent; font: 400 15px ${FONT}; color: #1f1f1f; }
    .ifp .mt { flex: none; margin: 0 12px 6px; height: 34px; border: 0; border-radius: 17px; display: flex; align-items: center; gap: 8px; padding: 0 10px 0 12px; cursor: pointer; text-align: left; background: #f0f4f9; color: #1f1f1f; }
    .ifp .mt.off { background: #fef7e0; color: #7a4f01; }
    .ifp .mt .dot { width: 12px; height: 12px; border-radius: 6px; flex: none; box-shadow: inset 0 0 0 1px rgba(0,0,0,.15); }
    .ifp .mt .l { font-size: 12px; font-weight: 500; flex: none; }
    .ifp .mt .s { flex: 1; min-width: 0; font-size: 12px; color: #444746; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .ifp .mt svg { flex: none; transition: transform .12s; }
    .ifp .mt.open svg { transform: rotate(180deg); }
    .ifp .stp { flex: none; margin: 0 12px 8px; padding: 10px 12px 2px; border-radius: 14px; background: #f8fafd; display: block; }
    .ifp .stp > * { margin-bottom: 8px; }
    .ifp .stp .srow { flex: none; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .ifp .stp .srow.sets { padding-left: 54px; position: relative; }
    .ifp .stp .srow.sets .lb { position: absolute; left: 0; top: 6px; }
    .ifp .stp .lb { width: 48px; flex: none; font-size: 11px; color: #5e5e5e; }
    .ifp .ch { height: 26px; padding: 0 10px; border-radius: 13px; border: 1px solid #c4c7c5; background: #ffffff; color: #444746; font-size: 12px; cursor: pointer; }
    .ifp .ch.on { border-color: ${ACCENT}; background: #d3e3fd; color: #041e49; }
    .ifp .sw { width: 22px; height: 22px; border-radius: 11px; border: 0; padding: 0; cursor: pointer; box-shadow: inset 0 0 0 1px rgba(0,0,0,.15); }
    .ifp .sw.on { outline: 2px solid ${ACCENT}; outline-offset: 2px; }
    .ifp .stp .note { font-size: 12px; line-height: 17px; color: #444746; }
    .ifp .stp .acts { display: flex; gap: 6px; }
    .ifp .pb { height: 30px; padding: 0 14px; border: 0; border-radius: 15px; background: ${ACCENT}; color: #fff; font-size: 12px; font-weight: 500; cursor: pointer; }
    .ifp .gb { height: 30px; padding: 0 12px; border: 1px solid #c4c7c5; border-radius: 15px; background: #fff; color: #444746; font-size: 12px; font-weight: 500; cursor: pointer; }
    .ifp .slot { display: contents; }
    .ifp.drop { outline: 2px dashed ${ACCENT}; outline-offset: -6px; }
    .ifp .lk { border: 0; background: none; padding: 0; font: inherit; color: ${ACCENT}; cursor: pointer; text-decoration: underline; }
    .ifp .bd.stale .sec, .ifp .bd.stale .more { opacity: .4; pointer-events: none; transition: opacity .12s .1s; }
    .ifp [hidden] { display: none !important; }
    .ifp .bd { flex: 1; min-height: 0; overflow-y: auto; padding: 2px 16px 12px; display: flex; flex-direction: column; gap: 14px; }
    .ifp .sec .st { display: flex; align-items: baseline; gap: 8px; margin-bottom: 8px; }
    .ifp .sec .st .t { font-size: 12px; font-weight: 500; }
    .ifp .sec .st .n { font-size: 11px; color: #5e5e5e; }
    .ifp .grid { display: grid; grid-template-columns: repeat(6, 48px); gap: 8px; }
    .ifp .tile { width: 48px; height: 48px; border-radius: 12px; border: 1px solid transparent; background: #f8fafd; padding: 0; cursor: pointer; position: relative; display: flex; align-items: center; justify-content: center; }
    .ifp .tile:hover { background: #f0f4f9; border-color: #e3e3e3; }
    .ifp .tile:focus-visible { outline: 2px solid ${ACCENT}; outline-offset: 1px; }
    .ifp .tile img { width: 24px; height: 24px; display: block; pointer-events: none; }
    .ifp .tile.spot img { width: 30px; height: 30px; }
    .ifp .tile.picked { border: 1.5px solid ${ACCENT}; background: #e8f0fe; }
    .ifp .tile.cur { border: 1.5px solid #c4c7c5; }
    .ifp .tile .c { position: absolute; right: 2px; bottom: 2px; min-width: 15px; height: 15px; padding: 0 3px; box-sizing: border-box; border-radius: 8px; background: #e8eaed; color: #444746; font-size: 10px; line-height: 15px; }
    .ifp .tile .cc { position: absolute; left: 2px; bottom: 2px; padding: 0 2px; border-radius: 3px; background: #fef7e0; color: #7a4f01; font-size: 7px; line-height: 10px; font-weight: 600; letter-spacing: .02em; }
    .ifp .tile .pk { position: absolute; right: -5px; top: -5px; width: 18px; height: 18px; border-radius: 9px; background: ${ACCENT}; color: #fff; display: flex; align-items: center; justify-content: center; }
    .ifp .chips { display: flex; flex-wrap: wrap; gap: 6px; }
    .ifp .more { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 12px; color: #5e5e5e; }
    .ifp .msg { font-size: 12px; line-height: 18px; color: #5e5e5e; padding: 6px 0; }
    .ifp .ft { flex: none; min-height: 52px; border-top: 1px solid #e3e3e3; display: flex; align-items: center; gap: 8px; padding: 8px 12px 8px 16px; box-sizing: border-box; }
    .ifp .ft .t { flex: 1; font-size: 12px; line-height: 17px; color: #444746; }
    .ifp .ft .t b { font-weight: 500; color: #1f1f1f; }
  `;

  function open() {
    if (ui) { ui.input.focus(); ui.input.select(); return; }
    const root = H.root();
    if (!root) return;
    const st = el('style'); st.textContent = CSS_TEXT;
    const node = el('div', { class: 'ifp', role: 'dialog', 'aria-label': 'Icons' });
    const input = el('input', { type: 'text', placeholder: 'Search icons, or paste SVG code', 'aria-label': 'Search icons', spellcheck: 'false', autocomplete: 'off' });
    ui = { node, st, input, timer: 0, gen: 0 };
    // The search box is built once and never leaves the page: a focused box
    // that's detached, even for a moment, hands the keyboard back to Slides.
    ui.clear = el('button', { class: 'ib', 'aria-label': 'Clear search', hidden: true }, sv(GL.x, 15));
    ui.clear.addEventListener('click', () => { input.value = ''; S.q = ''; schedule(0); input.focus(); });
    ui.sb = el('label', { class: 'sb' }, sv(GL.search, 18), input, ui.clear);
    ui.top = el('div', { class: 'slot' });
    ui.rest = el('div', { class: 'slot' });
    node.append(ui.top, ui.sb, ui.rest);
    // Deck style first; your last style here if the deck has none yet.
    const ds = deckStyle();
    S.style = Object.assign({}, DEFAULT_STYLE, store.prefs[presId] || {}, ds || {});
    S.q = ''; S.picks = []; S.note = ''; S.credit = null; S.lastPlaced = null;
    // Results for an older word stay in view, dimmed and inert, until the
    // new ones land: no flicker, and no click lands on the wrong word.
    input.addEventListener('input', () => { S.q = input.value; S.picks = []; S.enterPending = false; markStale(); schedule(); });
    input.addEventListener('keydown', (e) => {
      e.stopPropagation();
      // ⌘Z here undoes the slide (the last icon placed), not the typing.
      const prim = SB.IS_MAC ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey;
      if (prim && !e.altKey && (e.code === 'KeyZ' || e.code === 'KeyY')) {
        e.preventDefault();
        H.undo(e.code === 'KeyY' || e.shiftKey).then(() => { S.note = ''; S.lastPlaced = null; setTimeout(() => { syncReplace(); render(); }, 300); });
        return;
      }
      // ⌥2 (the open key) closes from here too, instead of typing ™.
      if (e.altKey && !e.metaKey && !e.ctrlKey && e.code === 'Digit2') { e.preventDefault(); close(); return; }
      if (e.key === 'Escape') { e.preventDefault(); if (input.value) { input.value = ''; S.q = ''; schedule(0); } else close(); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        if (!S.q.trim()) return;
        // Results for what's typed already showing: place the first; else when they come.
        const t = !S.loading && S.q === S.shownQ ? node.querySelector('.bd .tile') : null;
        if (t) t.click(); else S.enterPending = true;
      }
      else if (e.key === 'ArrowDown') { e.preventDefault(); const t = node.querySelector('.tile'); if (t) t.focus(); }
    });
    input.addEventListener('keyup', (e) => e.stopPropagation());
    // SVG code pasted here goes on the slide; words search as usual.
    input.addEventListener('paste', (e) => {
      const t = e.clipboardData && e.clipboardData.getData('text/plain');
      if (!looksLikeSvg(t)) return;
      e.preventDefault(); e.stopPropagation();
      placeOwn([t]);
    });
    node.addEventListener('dragover', (e) => { e.preventDefault(); e.stopPropagation(); node.classList.add('drop'); });
    node.addEventListener('dragleave', (e) => { if (!node.contains(e.relatedTarget)) node.classList.remove('drop'); });
    node.addEventListener('drop', (e) => {
      e.preventDefault(); e.stopPropagation(); node.classList.remove('drop');
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) readFiles(e.dataTransfer.files);
    });
    // Clicks in here stay here: Slides keeps its selection.
    node.addEventListener('mousedown', (e) => { if (e.target !== input) e.preventDefault(); e.stopPropagation(); });
    node.addEventListener('pointerdown', (e) => e.stopPropagation());
    node.addEventListener('keydown', (e) => {
      if (e.target === input) return;
      e.stopPropagation();
      const tiles = [...node.querySelectorAll('.tile')];
      const i = tiles.indexOf(e.target);
      if (e.key === 'Escape' || (e.altKey && e.code === 'Digit2')) { e.preventDefault(); close(); return; }
      if (i < 0) return;
      const mv = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 6, ArrowUp: -6 }[e.key];
      if (mv) { e.preventDefault(); const j = i + mv; if (j < 0) input.focus(); else if (tiles[j]) tiles[j].focus(); }
      else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tiles[i]._act(e.shiftKey); }
    });
    node.addEventListener('keyup', (e) => e.stopPropagation());
    root.append(st, node);
    ui.drag = dragBy(node);
    H.rk().setOn('icons', true);
    position();
    syncReplace();
    render();
    schedule(0);
    // The rail's click gives the keyboard back to the slide after this
    // runs: take it once that's done.
    [0, 80, 220].forEach((ms) => setTimeout(() => { if (ui && ui.input === input) { input.focus(); } }, ms));
  }
  function close() {
    if (!ui) return;
    ui.node.remove(); ui.st.remove();
    ui = null;
    S.replace = null; S.picks = [];
    try { H.rk().setOn('icons', false); } catch { /* rail gone */ }
    SB.focusTextbox();
  }
  const toggle = () => (ui ? close() : open());
  // Right edge of the canvas, under the toolbar; drag the header to move it.
  let placedAt = null;
  function position() {
    if (!ui) return;
    const r = SB.visibleWorkspaceRect();
    // Bottom right of the canvas by default: slide titles sit top left.
    const h = Math.max(320, Math.min(520, r.bottom - r.top - 24));
    ui.node.style.height = h + 'px';
    const left = placedAt ? placedAt.left : r.right - 372 - 16;
    const top = placedAt ? placedAt.top : r.bottom - h - 12;
    ui.node.style.left = Math.max(r.left + 8, Math.min(innerWidth - 380, left)) + 'px';
    ui.node.style.top = Math.max(8, Math.min(innerHeight - h - 8, top)) + 'px';
  }
  function dragBy(node) {
    let start = null;
    node.addEventListener('pointerdown', (e) => {
      if (!e.target.closest('.hd') || e.target.closest('button')) return;
      const r = node.getBoundingClientRect();
      start = { x: e.clientX, y: e.clientY, left: r.left, top: r.top };
      try { node.setPointerCapture(e.pointerId); } catch { /* fine */ }
    });
    node.addEventListener('pointermove', (e) => {
      if (!start) return;
      placedAt = { left: start.left + e.clientX - start.x, top: start.top + e.clientY - start.y };
      position();
    });
    const end = () => { start = null; };
    node.addEventListener('pointerup', end);
    node.addEventListener('pointercancel', end);
    return true;
  }
  addEventListener('resize', () => position());

  // ── Search ──────────────────────────────────────────────────────────────
  function schedule(ms = 180) {
    if (!ui) return;
    clearTimeout(ui.timer);
    ui.timer = setTimeout(search, ms);
  }
  async function search() {
    if (!ui) return;
    const gen = ++ui.gen;
    const q = (S.replace && !S.q.trim() ? replaceWords() : S.q).trim().toLowerCase();
    S.effQ = q;
    if (!q) {
      S.results = []; S.others = {}; S.loading = false;
      resetEvery();
      if (!S.spots.length || S.spotsFor !== '') {
        const got = await Promise.all(SPOT_PICKS.map((n) => api(`/api/icons/icon/${SPOT_SET}/${n}`)));
        if (!ui || gen !== ui.gen) return;
        S.spots = got.filter((d) => d && d.body).map((d) => ({ set: d.set, name: d.name, vb: d.vb, body: d.body, style: d.style, kind: d.kind, credit: !!d.credit }));
        S.spotsFor = '';
      }
      render();
      return;
    }
    S.loading = true; render();
    const st = S.style;
    const setParam = S.all ? '' : st.set;
    const main = (term) => api('/api/icons/search?' + qs({ q: term, set: setParam, kind: S.all ? 'icon' : '', limit: S.all ? 60 : 120, facets: 0 }));
    // A slide word ("growth") also searches what icons call it, all at once.
    const syn = (SYN[q] || SYN[q.replace(/s$/, '')] || []).slice(0, 3);
    // The deck's set draws as soon as it's in; spots (the slow query) and
    // the other sets' counts fill in when they come.
    const spP = api('/api/icons/search?' + qs({ q, set: SPOT_SET, limit: 12, facets: 0 }));
    const fcP = S.all ? Promise.resolve(null) : api('/api/icons/search?' + qs({ q, set: HOUSE.map((h) => h.p).join(','), limit: 1, facets: 1 }));
    const altPs = syn.map((term) => main(term));
    const a = await main(q);
    if (!ui || gen !== ui.gen) return;
    const clean = (r) => { const m = (r && r.items) || []; return S.all ? m : tidy(m, st.set, st.variant); };
    // The word's own hits draw at once; what slide words widen to joins
    // after, taken in turn so one broad word ("chart") doesn't bury the rest.
    const own = clean(a);
    S.results = own.slice(0, 96);
    S.loading = false;
    S.failed = !a;
    S.shownQ = S.q;
    if (S.spotsFor !== q) { S.spots = []; S.others = {}; }
    S.spotsWaiting = true;
    S.synWaiting = altPs.length > 0;
    resetEvery();
    render();
    // Enter: the word's own first hit if it has one, else the first after widening.
    if (S.enterPending && own.length) { S.enterPending = false; const t = ui.node.querySelector('.bd .tile'); if (t) t.click(); }
    if (altPs.length) {
      const alts = await Promise.all(altPs);
      if (!ui || gen !== ui.gen) return;
      const items = own.slice();
      const lists = alts.map(clean);
      const have = new Set(items.map(keyOf));
      for (let i = 0; lists.some((l) => i < l.length); i++) {
        lists.forEach((l) => { const x = l[i]; if (x && !have.has(keyOf(x))) { have.add(keyOf(x)); items.push(x); } });
      }
      S.results = items.slice(0, 96);
      S.synWaiting = false;
      render();
      if (S.enterPending) { S.enterPending = false; const t = ui.node.querySelector('.bd .tile'); if (t) t.click(); }
    }
    const [sp, fc] = await Promise.all([spP, fcP]);
    if (!ui || gen !== ui.gen) return;
    // One of each emoji: skin-tone variants of the same hand or person go.
    S.spots = ((sp && sp.items) || []).filter((x) => !/-(light|medium-light|medium|medium-dark|dark)(-skin-tone)?$/.test(x.name) || !/hand|person|man|woman|people|thumbs|finger|fist|palm|wave|clap|ok|call|raised|vulcan|pinch|writing|muscle|leg|foot|ear|nose|baby|child|boy|girl|adult|older|folded|crossed|backhand|index|horns|love|victory/.test(x.name)); S.spotsFor = q;
    S.others = (fc && fc.facets && fc.facets.set) || {};
    S.spotsWaiting = false;
    render();
  }

  // ── Replace mode: one placed icon selected ──────────────────────────────
  // Every set for a word (minus the recommended set's hits, shown above);
  // with no word, the whole recommended set.
  const EV_MAX = 1200;
  function evKey() {
    const st = S.style;
    if (S.all && S.effQ) return '';
    return S.effQ ? `q:${S.effQ}|${st.set}` : `set:${st.set}:${st.variant}`;
  }
  function resetEvery() {
    const key = evKey();
    if (key === S.ev.key && S.ev.items.length) return;
    S.ev = { key, items: [], page: 0, total: 0, loading: false, done: !key };
    if (key) loadMore();
  }
  async function loadMore() {
    const ev = S.ev;
    if (!ui || ev.loading || ev.done || ev.items.length >= EV_MAX) return;
    ev.loading = true;
    const st = S.style, q = S.effQ;
    const lim = q ? 60 : 120;
    const r = await api('/api/icons/search?' + qs(q ? { q, kind: 'icon', limit: lim, page: ev.page, facets: 0 } : { set: st.set, limit: lim, page: ev.page, facets: 0 }));
    if (!ui || S.ev !== ev) return;
    ev.loading = false;
    if (!r) { ev.done = true; appendEvery([]); return; }
    ev.total = r.total || 0;
    let got = r.items || [];
    if (q) got = got.filter((x) => x.set !== st.set && x.set !== SPOT_SET);
    else got = tidy(got, st.set, st.variant);
    const have = new Set(ev.items.map(keyOf).concat(S.results.map(keyOf)));
    // Free to use first; ones that need a credit line after.
    const fresh = got.filter((x) => !have.has(keyOf(x)) && (have.add(keyOf(x)), true)).sort((a, b) => (a.credit ? 1 : 0) - (b.credit ? 1 : 0));
    ev.items.push(...fresh);
    ev.page++;
    if (!(r.items || []).length || ev.page * lim >= ev.total || ev.items.length >= EV_MAX) ev.done = true;
    appendEvery(fresh);
    // Too few to scroll yet: keep going.
    const bd = ui.node.querySelector('.bd');
    if (bd && !ev.done && bd.scrollHeight - bd.scrollTop - bd.clientHeight < 300) loadMore();
  }
  // New tiles go onto the grid already showing, so scrolling isn't disturbed.
  function appendEvery(fresh) {
    const g = ui && ui.node.querySelector('.evg');
    if (!g) { render(); return; }
    g.append(...fresh.map((x) => tile(x, { showSet: !!S.effQ })));
    const n = ui.node.querySelector('.evn'); if (n) n.textContent = everyNote();
    const m = ui.node.querySelector('.evm'); if (m) m.hidden = !S.ev.loading && S.ev.done;
  }
  function everyNote() {
    const ev = S.ev;
    if (!ev.total) return '';
    return S.effQ ? `${ev.total.toLocaleString()} matches` : `${ev.total.toLocaleString()} icons`;
  }
  function everySection() {
    const ev = S.ev;
    if (!ev.key || !ev.items.length) return null;
    const h1 = SET[S.style.set];
    const title = S.effQ ? 'Every set' : `All ${h1 ? h1.name : ''} icons`;
    return el('div', { class: 'sec' },
      el('div', { class: 'st' }, el('span', { class: 't' }, title), el('span', { class: 'n evn' }, everyNote())),
      el('div', { class: 'grid evg' }, ...ev.items.map((x) => tile(x, { showSet: !!S.effQ }))),
      el('div', { class: 'msg evm', hidden: ev.done && !ev.loading }, 'Loading more…'));
  }
  function replaceWords() {
    const m = S.replace && store.meta[S.replace];
    return m ? m.k.split(':')[1].replace(/-(outline|rounded|regular|filled|fill|line|solid|\d+)/g, '').replace(/-/g, ' ') : '';
  }
  // Replace starts when you select a placed icon yourself, on the slide.
  function syncReplace(onCanvas) {
    const ids = H.topIdsOf(SB.readSelection());
    if (onCanvas) S.ours.clear();
    const mine = ids.length && ids.every((x) => S.ours.has(x));
    const id = !mine && ids.length === 1 && store.meta[ids[0]] && store.meta[ids[0]].p === presId ? ids[0] : null;
    if (id !== S.replace) {
      S.replace = id; S.replaceAll = false; S.note = '';
      if (ui) { render(); schedule(0); }
    }
  }

  // ── Placing ─────────────────────────────────────────────────────────────
  function sizeEmuFor(it, st) { return (SIZES[st.size] || SIZES.M) * EMU_PER_PT * (isMono(it) ? 1 : SPOT_SCALE); }
  // Where one new icon goes, in page units. Each candidate must sit on the
  // slide clear of everything else on it:
  //   a box selected → above it, left-aligned (the icon-over-heading look),
  //     else to its left;
  //   just placed one here → the next spot to its right (then the row below);
  //   else → the middle of the slide, or the free spot nearest to it.
  // Several at once: the same, for the whole block (cols × rows, gap apart);
  // the point returned is the block's middle.
  // Typing in a box → level with that line, just right of the box's
  // longest line (icons for each bullet then line up), else to its left.
  function editedLine() {
    const ed = H.editing && H.editing();
    if (!ed) return null;
    let line = null, l = Infinity, r = -Infinity;
    document.querySelectorAll(`[id^="editor-${CSS.escape(ed.id)}-paragraph-"]`).forEach((p) => {
      const q = p.getBoundingClientRect();
      if (!(q.width > 0 && q.height > 0)) return;
      l = Math.min(l, q.left); r = Math.max(r, q.right);
      if (ed.y >= q.top - 2 && ed.y <= q.bottom + 2) line = q;
    });
    return line ? { id: ed.id, top: line.top, bottom: line.bottom, left: l, right: r } : null;
  }
  function spotFor(sizeEmu, idsSel, cols = 1, rows = 1, gapEmu = 0, line = null, dims = null) {
    const pm = pageMap();
    if (!pm) return null;
    const toPage = (x, y) => SB.apply(pm.inv, x, y);
    const px = sizeEmu * pm.scale; // icon size on screen
    const gp = gapEmu * pm.scale;
    // A block of icons, or one graphic at its own width and height.
    const bw = dims ? dims.w * pm.scale : cols * px + (cols - 1) * gp, bh = dims ? dims.h * pm.scale : rows * px + (rows - 1) * gp;
    const sr = pm.slide;
    const margin = px * 0.6;
    const page = SB.currentPageGroup();
    const skip = new Set(idsSel);
    // What's taken: a text box by its text (an empty body placeholder's
    // frame covers half the slide but blocks nothing), anything else whole.
    const textExtent = (id) => {
      let l = Infinity, t = Infinity, r = -Infinity, b = -Infinity;
      document.querySelectorAll(`[id^="editor-${CSS.escape(id)}-paragraph-"]`).forEach((p) => {
        const q = p.getBoundingClientRect();
        if (q.width > 0 && q.height > 0) { l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom); }
      });
      return isFinite(l) ? { left: l, top: t, right: r, bottom: b } : null;
    };
    const others = page ? [...page.querySelectorAll(':scope > g[id^="editor-"]')]
      .filter((g) => !g.id.endsWith('-bg') && !skip.has(g.id.slice(7)))
      .map((g) => {
        const id = g.id.slice(7);
        const box = g.getBoundingClientRect();
        const hasText = !!document.querySelector(`[id^="editor-${CSS.escape(id)}-paragraph-"]`);
        // A frame drawn with a border still counts as itself.
        const framed = [...g.querySelectorAll('path')].some((p) => { const sw = parseFloat(p.getAttribute('stroke-width')); return p.getAttribute('stroke') && p.getAttribute('stroke') !== 'none' && p.getAttribute('stroke-opacity') !== '0' && sw > 0; });
        if (!hasText || framed) return box;
        // Text blocks its frame's whole width across the rows it fills: an
        // icon sitting in a title's frame is hard to click (Slides hits line
        // art on its strokes only), and the text may grow sideways.
        const ext = textExtent(id);
        return ext ? { left: box.left, right: box.right, top: ext.top, bottom: ext.bottom } : null;
      }).filter((r) => r && r.right > r.left && r.bottom > r.top) : [];
    // The palette hides what's under it: don't put anything there.
    if (ui) others.push(ui.node.getBoundingClientRect());
    const pad = px * 0.35; // clear space around everything already there
    const inSlide = (l, t, rr, b) => l >= sr.left + margin * 0.5 && t >= sr.top + margin * 0.5 && rr <= sr.right - margin * 0.5 && b <= sr.bottom - margin * 0.5;
    const overlap = (cx, cy) => {
      const l = cx - bw / 2, t = cy - bh / 2, rr = l + bw, b = t + bh;
      if (!inSlide(l, t, rr, b)) return Infinity;
      let a = 0;
      others.forEach((o) => { const w = Math.min(rr, o.right + pad) - Math.max(l, o.left - pad), h = Math.min(b, o.bottom + pad) - Math.max(t, o.top - pad); if (w > 0 && h > 0) a += w * h; });
      return a;
    };
    const free = (cx, cy) => overlap(cx, cy) === 0;
    const tries = [];
    if (line) {
      const gap = px * 0.5, my = (line.top + line.bottom) / 2;
      tries.push([line.right + gap + bw / 2, my, 'line'], [line.left - gap - bw / 2, my, 'lineLeft']);
    }
    if (idsSel.length === 1 && !store.meta[idsSel[0]]) {
      const r = clientRectOf(idsSel[0]);
      if (r) {
        const gap = px * 0.35;
        tries.push([r.left + bw / 2, r.top - gap - bh / 2, 'above'], [r.left - gap - bw / 2, r.top + Math.min(r.height, bh) / 2, 'left']);
      }
    }
    const last = cols * rows === 1 && S.lastPlaced && clientRectOf(S.lastPlaced);
    if (last) {
      const cx = last.left + last.width / 2, cy = last.top + last.height / 2;
      tries.push([cx + px * 1.75, cy, 'next'], [cx, cy + px * 1.75, 'next'], [sr.left + sr.width / 2, cy + px * 1.75, 'next']);
    }
    const at = (x, y, where) => Object.assign(toPage(x, y), { where });
    for (const [x, y, w] of tries) if (free(x, y)) return at(x, y, w);
    // Nearest free spot to the middle, on a grid of icon-and-a-half steps.
    const cx0 = sr.left + sr.width / 2, cy0 = sr.top + sr.height / 2, step = px * 1.5;
    const grid = [];
    for (let i = -8; i <= 8; i++) for (let j = -5; j <= 5; j++) grid.push([cx0 + i * step, cy0 + j * step]);
    grid.sort((a, b) => Math.hypot(a[0] - cx0, (a[1] - cy0) * 1.6) - Math.hypot(b[0] - cx0, (b[1] - cy0) * 1.6));
    const hit = grid.find(([x, y]) => free(x, y));
    if (hit) return at(hit[0], hit[1], hit[0] === cx0 && hit[1] === cy0 ? 'middle' : 'free');
    // A full slide: the spot that covers least.
    const least = grid.map(([x, y]) => [x, y, overlap(x, y)]).filter((g) => isFinite(g[2])).sort((a, b) => a[2] - b[2])[0];
    return least ? at(least[0], least[1], 'free') : at(cx0, cy0, 'middle');
  }
  function remember(ids, picks, st) {
    const t = Date.now();
    ids.forEach((id, i) => {
      const it = picks[Math.min(i, picks.length - 1)];
      if (!it) return;
      rememberDef(it);
      store.meta[id] = { p: presId, k: keyOf(it), t, st: isMono(it) ? { set: it.set, variant: st.variant, w: st.w, color: st.color, size: st.size } : null };
    });
    picks.forEach((it) => { store.recent = [keyOf(it)].concat(store.recent.filter((k) => k !== keyOf(it))).slice(0, 18); });
    store.prefs[presId] = { set: st.set, variant: st.variant, w: st.w, color: st.color, size: st.size };
    save();
  }
  async function pasteAndRead(resolved, n) {
    const before = new Set(H.topIdsOf(SB.readSelection()));
    SB.paste(resolved);
    let ids = [];
    for (let i = 0; i < 40; i++) {
      await SB.sleep(i ? 60 : 120);
      ids = H.topIdsOf(SB.readSelection()).filter((id) => !before.has(id));
      if (ids.length >= n) break;
    }
    return ids;
  }
  function placeOne(it) {
    return H.run('place icon', async () => {
      const st = S.style;
      const ids0 = H.topIdsOf(SB.readSelection());
      const sizeEmu = sizeEmuFor(it, st);
      const line = editedLine();
      const c = spotFor(sizeEmu, line ? [line.id] : ids0, 1, 1, 0, line);
      if (!c) throw H.userError('Open a slide first');
      const ids = await pasteAndRead(build([{ it, cx: c.x, cy: c.y, sizeEmu }], st), 1);
      if (!ids.length) throw H.userError('The icon didn’t land. Try again, or paste it from svgslid.es/icons');
      remember(ids, [it], st);
      S.lastPlaced = ids[0];
      S.ours = new Set(ids);
      const WHERE = { line: ' Beside the line you were typing in.', lineLeft: ' Beside the line you were typing in.', above: ' Above the box you had selected.', left: ' Left of the box you had selected.', free: ' In the nearest open space.' };
      S.note = `Placed ${it.name.replace(/-/g, ' ')}.` + (WHERE[c.where] || ' Pick another to keep going.');
      noteCredit(it);
      inserted();
    }).then(after);
  }
  // A real insert, for the first-run question and the rating ask.
  const inserted = () => { try { document.dispatchEvent(new CustomEvent('svg2slides:success')); } catch { /* fine */ } };

  // ── Your own SVGs: pasted code, a dropped or chosen file ───────────────
  const looksLikeSvg = (t) => { const x = (t || '').trim(); return x.length < 5e6 && /^(<\?xml[\s\S]*?\?>\s*)?(<!--[\s\S]*?-->\s*)*(<!DOCTYPE[^>]*>\s*)?<svg[\s>]/i.test(x) && /<\/svg>\s*$/i.test(x); };
  function aspectOf(t) {
    const vb = t.match(/viewBox\s*=\s*["']\s*[-\d.e]+[\s,]+[-\d.e]+[\s,]+([\d.e]+)[\s,]+([\d.e]+)/i);
    if (vb && +vb[1] > 0 && +vb[2] > 0) return +vb[1] / +vb[2];
    const w = t.match(/<svg[^>]*\swidth\s*=\s*["']([\d.]+)/i), h = t.match(/<svg[^>]*\sheight\s*=\s*["']([\d.]+)/i);
    return w && h && +h[1] > 0 ? +w[1] / +h[1] : 1;
  }
  const OWN_LONG_PT = 144; // 2 in on the longer side: a logo, not a wallpaper
  async function placeOwn(texts) {
    const good = texts.filter(looksLikeSvg);
    if (!good.length) { S.note = 'That isn’t SVG code. Paste the whole file, from <svg to </svg>.'; render(); return; }
    for (const t of good) {
      await H.run('place svg', async () => {
        const a = Math.max(0.05, Math.min(20, aspectOf(t)));
        const wPt = a >= 1 ? OWN_LONG_PT : OWN_LONG_PT * a, hPt = a >= 1 ? OWN_LONG_PT / a : OWN_LONG_PT;
        const c = spotFor(Math.min(wPt, hPt) * EMU_PER_PT, H.topIdsOf(SB.readSelection()), 1, 1, 0, null, { w: wPt * EMU_PER_PT, h: hPt * EMU_PER_PT });
        if (!c) throw H.userError('Open a slide first');
        const b = SVG2S_CONVERT.buildClipBundleAt([t], c.x / CONV_PER_PT, c.y / CONV_PER_PT, wPt, hPt);
        const parts = SB.unwrap(b[SB.MIME]) || [];
        const ids = await pasteAndRead(parts, 1);
        if (!ids.length) throw H.userError('The SVG didn’t land. Try dropping the file on the slide');
        S.lastPlaced = ids[0];
        S.ours = new Set(ids);
        S.note = good.length > 1 ? `Placed ${good.length} SVGs as native shapes.` : 'Placed your SVG as native shapes. Every part can be recolored.';
        inserted();
      });
    }
    after();
  }
  function readFiles(files) {
    const svgs = [...files].filter((f) => /\.svg$/i.test(f.name) || f.type === 'image/svg+xml').slice(0, 25);
    if (!svgs.length) { S.note = 'Only .svg files go in here.'; render(); return; }
    Promise.all(svgs.map((f) => f.text())).then(placeOwn);
  }
  function chooseFiles() {
    const inp = el('input', { type: 'file', accept: '.svg,image/svg+xml', multiple: true, style: 'display:none' });
    inp.addEventListener('change', () => { if (inp.files && inp.files.length) readFiles(inp.files); inp.remove(); });
    (ui ? ui.node : document.body).append(inp);
    inp.click();
  }

  function placeMany(list) {
    return H.run('place icons', async () => {
      const st = S.style;
      const pm = pageMap();
      if (!pm) throw H.userError('Open a slide first');
      const ids0 = H.topIdsOf(SB.readSelection());
      const sizeEmu = sizeEmuFor({ style: 'outline', set: st.set }, st);
      const gap = sizeEmu * 0.75;
      const n = list.length;
      const cols = S.arrange === 'row' ? n : Math.ceil(Math.sqrt(n));
      const rows = Math.ceil(n / cols);
      // The whole block where it fits: above a selected box, else the open
      // space nearest the middle.
      const c = spotFor(sizeEmu, ids0.length === 1 && !store.meta[ids0[0]] ? ids0 : [], cols, rows, gap);
      const w = cols * sizeEmu + (cols - 1) * gap, h = rows * sizeEmu + (rows - 1) * gap;
      const x0 = c.x - w / 2, y0 = c.y - h / 2;
      const parts = list.map((it, i) => ({ it, sizeEmu: sizeEmuFor(it, st), cx: x0 + (i % cols) * (sizeEmu + gap) + sizeEmu / 2, cy: y0 + Math.floor(i / cols) * (sizeEmu + gap) + sizeEmu / 2 }));
      const ids = await pasteAndRead(build(parts, st), n);
      if (!ids.length) throw H.userError('The icons didn’t land. Try again');
      // The paste keeps its order: match ids to picks by position on the slide.
      const byPos = ids.map((id) => ({ id, r: clientRectOf(id) })).filter((x) => x.r).sort((a, b) => (Math.abs(a.r.top - b.r.top) > 4 ? a.r.top - b.r.top : a.r.left - b.r.left)).map((x) => x.id);
      remember(byPos.length === n ? byPos : ids, list, st);
      S.lastPlaced = null;
      S.ours = new Set(ids);
      S.picks = [];
      S.note = `Placed ${n} as a ${S.arrange}, evenly spaced. Each is its own group.`;
      list.forEach(noteCredit);
      inserted();
    }).then(after);
  }
  // Swaps selected placed icons for `it`, each keeping its place and size.
  function replaceWith(it, opts = {}) {
    const target = S.replace;
    if (!target) return undefined;
    const old = store.meta[target];
    return H.run('replace icon', async () => {
      const st = S.style;
      let ids = [target];
      if (S.replaceAll) {
        const page = SB.currentPageGroup();
        ids = Object.entries(store.meta).filter(([id, m]) => m.p === presId && m.k === old.k && page && page.querySelector(`[id="editor-${CSS.escape(id)}"]`)).map(([id]) => id);
      }
      const newIds = [];
      for (const id of ids) {
        if (ids.length > 1 && !(await H.selectIds([id]))) continue;
        const sel = SB.readSelection();
        const r = clientRectOf(id);
        const pm = pageMap();
        if (!sel || !r || !pm) continue;
        const c = SB.apply(pm.inv, r.left + r.width / 2, r.top + r.height / 2);
        // A swap keeps the old size; a restyle takes the chosen size.
        const sizeEmu = opts.restyle ? sizeEmuFor(it, st) : Math.max(r.width, r.height) / pm.scale;
        const before = new Set(H.topIdsOf(sel));
        await H.replaceSelection(sel, build([{ it, cx: c.x, cy: c.y, sizeEmu }], st));
        const now = H.topIdsOf(SB.readSelection()).filter((x) => !before.has(x));
        delete store.meta[id];
        if (now[0]) { newIds.push(now[0]); remember([now[0]], [it], st); }
      }
      if (newIds.length) await H.selectIds(newIds);
      S.note = newIds.length > 1 ? `Replaced ${newIds.length} on this slide, each keeping its place and size.` : 'Replaced. Same place and size.';
      S.replace = newIds.length === 1 ? newIds[0] : null;
      noteCredit(it);
      save();
    }).then(after);
  }
  function after() {
    if (!ui) return;
    render();
    ui.input.focus();
  }
  async function noteCredit(it) {
    if (!it.credit) { S.credit = null; return; }
    const d = await api(`/api/icons/icon/${encodeURIComponent(it.set)}/${encodeURIComponent(it.name)}`);
    S.credit = d && d.credit_line ? d.credit_line : `“${it.name}” from ${it.set} needs a credit line: see svgslid.es/icons/${it.set}`;
    render();
  }

  // ── Render ──────────────────────────────────────────────────────────────
  function tile(it, opts = {}) {
    const st = S.style;
    const spot = !isMono(it);
    const k = keyOf(it);
    const picked = S.picks.some((p) => keyOf(p) === k);
    const cur = S.replace && store.meta[S.replace] && store.meta[S.replace].k === k;
    const label = it.name.replace(/-/g, ' ') + (S.all || opts.showSet ? ` · ${(SET[it.set] && SET[it.set].name) || it.set}` : '') + (spot ? ' (color)' : '') + (opts.count ? ` · ${opts.count} in this deck` : '') + (it.credit ? ' · needs a credit line' : '');
    const b = el('button', { class: 'tile' + (spot ? ' spot' : '') + (picked ? ' picked' : '') + (cur ? ' cur' : ''), 'aria-label': label, title: label },
      el('img', { src: urlFor(it, st), alt: '' }),
      opts.count ? el('span', { class: 'c' }, String(opts.count)) : null,
      it.credit ? el('span', { class: 'cc' }, 'CC') : null,
      picked ? el('span', { class: 'pk' }, sv(GL.check, 12, 3)) : null);
    b._act = (shift) => {
      if (S.replace) { replaceWith(it); return; }
      if (shift && !spot) {
        S.picks = picked ? S.picks.filter((p) => keyOf(p) !== k) : S.picks.concat([it]);
        render();
        return;
      }
      if (S.picks.length) { S.picks = []; }
      placeOne(it);
    };
    b.addEventListener('click', (e) => b._act(e.shiftKey));
    return b;
  }
  function section(title, note, items, opts) {
    if (!items.length) return null;
    return el('div', { class: 'sec' },
      el('div', { class: 'st' }, el('span', { class: 't' }, title), note ? el('span', { class: 'n' }, note) : null),
      el('div', { class: 'grid' }, ...items.map((x) => (x.nodeType ? x : tile(x, opts)))));
  }
  const btn = (cls, text, fn, attrs = {}) => { const b = el('button', Object.assign({ class: cls }, attrs), text); b.addEventListener('click', fn); return b; };
  function colorChoices() {
    const deck = (H.deckColours ? H.deckColours() : []).map((c) => c.toLowerCase());
    const base = ['#202124', '#5f6368'];
    const cur = S.style.color.toLowerCase();
    // A fixed order, so picking one doesn't shuffle the row under the pointer.
    const list = [...new Set([...base, ...deck.filter((c) => c !== '#ffffff')])].slice(0, 9);
    if (!list.includes(cur)) list[list.length < 9 ? list.length : 8] = cur;
    return list;
  }
  function markStale() {
    if (!ui) return;
    const bd = ui.node.querySelector('.bd');
    if (bd) bd.classList.toggle('stale', !!S.q.trim() && (S.loading || S.q !== S.shownQ));
  }
  function render() {
    if (!ui) return;
    const st = S.style;
    const node = ui.node;
    const kids = [];
    const ds = deckStyle();
    const matches = ds ? sameStyle(st, ds) : true;
    const h1 = SET[st.set];

    kids.push(el('div', { class: 'hd', title: 'Drag to move' }, el('span', { class: 't' }, 'Icons'), el('span', { class: 'k' }, SB.SHORTCUT_LABEL.icons || ''),
      btn('ib', sv(GL.x, 16), close, { 'aria-label': 'Close' })));
    if (S.replace) {
      const m = store.meta[S.replace];
      const name = m ? m.k.split(':')[1].replace(/-/g, ' ') : 'icon';
      const page = SB.currentPageGroup();
      const n = m ? Object.entries(store.meta).filter(([id, x]) => x.p === presId && x.k === m.k && page && page.querySelector(`[id="editor-${CSS.escape(id)}"]`)).length : 1;
      kids.push(el('div', { class: 'rp' }, el('span', { class: 't' }, 'Replace ', el('b', {}, name)),
        n > 1 ? el('div', { class: 'seg', role: 'group', 'aria-label': 'Replace where' },
          btn(S.replaceAll ? '' : 'on', 'This one', () => { S.replaceAll = false; render(); }),
          btn(S.replaceAll ? 'on' : '', `All ${n} here`, () => { S.replaceAll = true; render(); })) : null,
        btn('gb', 'Place new', () => { S.replace = null; render(); schedule(0); })));
    }
    ui.clear.hidden = !S.q;
    const top = kids.splice(0);
    ui.input.placeholder = S.replace ? 'Search for a replacement' : S.all ? 'Search all 257 sets' : 'Search icons, or paste SVG code';

    // The deck's look, and the controls behind it.
    const styleText = `${S.all ? 'All sets' : h1.name} · ${st.variant === 'solid' ? 'solid' : h1 && h1.stroke ? st.w + ' weight' : 'outline'} · ${SIZE_NAME[st.size]}`;
    const mt = el('button', { class: 'mt' + (matches ? '' : ' off') + (S.styleOpen ? ' open' : ''), 'aria-expanded': S.styleOpen ? 'true' : 'false' },
      el('span', { class: 'dot', style: `background: ${st.color}` }),
      el('span', { class: 'l' }, !ds ? 'Style' : matches ? 'Matches this deck' : 'Not the deck’s style'),
      el('span', { class: 's' }, styleText), sv(GL.chev, 16));
    mt.addEventListener('click', () => { S.styleOpen = !S.styleOpen; render(); });
    kids.push(mt);
    if (S.styleOpen) kids.push(stylePanel(ds, matches));

    // Results.
    const bd = el('div', { class: 'bd' });
    const q = S.q.trim();
    if (!q && !S.replace) {
      const here = deckIcons();
      const counts = new Map();
      here.forEach((m) => counts.set(m.k, (counts.get(m.k) || 0) + 1));
      const used = [...counts.entries()].sort((a, b) => b[1] - a[1]).map(([k, n]) => store.defs[k] && Object.assign({}, store.defs[k], { _n: n })).filter(Boolean);
      const slides = new Set(here.map((m) => { const f = document.querySelector(`[id^="filmstrip-slide-"][id$="-${CSS.escape(m.id)}"]`); return f ? f.id.split('-')[2] : 'cur'; })).size;
      if (used.length) bd.append(el('div', { class: 'sec' },
        el('div', { class: 'st' }, el('span', { class: 't' }, 'In this deck'), el('span', { class: 'n' }, `${here.length} on ${slides} slide${slides === 1 ? '' : 's'}`)),
        el('div', { class: 'grid' }, ...used.slice(0, 12).map((it) => tile(it, { count: it._n })))));
      const recent = store.recent.map((k) => store.defs[k]).filter(Boolean).slice(0, 12);
      const r = section('Recent', '', recent, {});
      if (r) bd.append(r);
      bd.append(el('div', { class: 'sec' }, el('div', { class: 'st' }, el('span', { class: 't' }, 'Browse')),
        el('div', { class: 'chips' }, ...CHIPS.map(([name, term]) => btn('ch', name, () => { ui.input.value = term; S.q = term; schedule(0); })))));
      const sp = section('Spot illustrations', 'full color, for an empty corner', S.spots.slice(0, 12), {});
      if (sp) bd.append(sp);
      // Your own graphics come in through the same door.
      bd.append(el('div', { class: 'sec own' }, el('div', { class: 'st' }, el('span', { class: 't' }, 'Your own SVG')),
        el('div', { class: 'msg' }, 'Paste SVG code into the search box, or drop .svg files here. ', btn('lk', 'Choose files…', chooseFiles))));
      const ev = everySection();
      if (ev) bd.append(ev);
      if (!used.length && !recent.length) bd.prepend(el('div', { class: 'msg' }, 'Type what the slide is about: growth, team, security, launch. Click places, ⇧-click picks several.'));

    } else if (S.loading && !S.results.length) {
      bd.append(el('div', { class: 'msg' }, 'Searching…'));
    } else {
      const title = S.all ? 'All sets' : h1.name;
      if (q && !S.all && !S.results.length && !S.loading && !S.synWaiting) bd.append(el('div', { class: 'msg' }, `No ${h1.name} icon for “${q}”. Other sets below, or try another word.`));
      else if (q && !S.all && !S.results.length && !S.loading && S.synWaiting) bd.append(el('div', { class: 'msg' }, `Looking for ${h1.name} icons that mean “${q}”…`));
      const s1 = section(title, `${S.results.length}${S.results.length >= 96 ? '+' : ''} ${S.results.length === 1 ? 'match' : 'matches'}`, S.results, { showSet: S.all });
      if (s1) bd.append(s1);
      const s2 = section('Spot illustrations', 'full color', S.spots, {});
      if (s2) bd.append(s2);
      const others = Object.entries(S.others).filter(([p, n]) => p !== st.set && SET[p] && n > 0).sort((a, b) => b[1] - a[1]);
      if (!S.all) {
        bd.append(el('div', { class: 'more' }, others.length ? 'Also in' : '',
          ...others.slice(0, 5).map(([p, n]) => btn('ch', `${SET[p].name} ${n}`, () => { setStyle({ set: p, variant: SET[p].solid || st.variant !== 'solid' ? st.variant : 'outline' }); S.styleOpen = true; }))));
      }
      const ev = everySection();
      if (ev) bd.append(ev);
      if (!s1 && !s2 && !ev && !S.loading && !S.spotsWaiting && !S.synWaiting && !S.ev.loading) bd.append(el('div', { class: 'msg' }, S.failed ? 'Couldn’t reach svgslid.es. Check the connection and try again.' : `Nothing for “${q}” here. Try a simpler word.`));
    }
    kids.push(bd);

    // Footer: several picked, a credit line to copy, or what just happened.
    let ft;
    if (S.picks.length >= 2 && !S.replace) {
      ft = el('div', { class: 'ft' }, el('span', { class: 't' }, el('b', {}, `${S.picks.length} picked`)),
        el('div', { class: 'seg', role: 'group', 'aria-label': 'Arrangement' },
          btn(S.arrange === 'row' ? 'on' : '', 'Row', () => { S.arrange = 'row'; render(); }),
          btn(S.arrange === 'grid' ? 'on' : '', 'Grid', () => { S.arrange = 'grid'; render(); })),
        btn('pb', `Place ${S.picks.length}`, () => placeMany(S.picks.slice())));
    } else if (S.credit) {
      ft = el('div', { class: 'ft' }, el('span', { class: 't' }, 'Needs a credit line: ', S.credit),
        btn('gb', 'Copy', () => { try { navigator.clipboard.writeText(S.credit); S.note = 'Credit line copied. Paste it on the slide or in the notes.'; S.credit = null; render(); } catch { /* blocked */ } }));
    } else {
      ft = el('div', { class: 'ft' }, el('span', { class: 't' }, S.note || (S.replace ? (S.replaceAll ? 'Pick one: it replaces each match on this slide, keeping places and sizes.' : 'Pick one: it takes this icon’s place and size.') : 'Click places · ⇧-click picks several · select a placed icon to swap it')));
    }
    kids.push(ft);
    const scroll = node.querySelector('.bd') ? node.querySelector('.bd').scrollTop : 0;
    ui.top.replaceChildren(...top);
    ui.rest.replaceChildren(...kids);
    const nb = node.querySelector('.bd');
    markStale();
    if (nb) {
      nb.scrollTop = scroll;
      nb.addEventListener('scroll', () => { if (nb.scrollHeight - nb.scrollTop - nb.clientHeight < 300) loadMore(); }, { passive: true });
    }
  }
  const SIZE_NAME = { S: 'small', M: 'medium', L: 'large' };
  const CHIPS = [['Growth', 'growth'], ['Team', 'team'], ['Ideas', 'idea'], ['Security', 'security'], ['Speed', 'speed'], ['Time', 'time'], ['Money', 'money'], ['Goals', 'goal'], ['Tech', 'tech'], ['Places', 'location'], ['Talk', 'communication'], ['Launch', 'launch']];
  function setStyle(patch) {
    const before = S.style;
    S.style = Object.assign({}, S.style, patch);
    if (patch.set && !SET[patch.set].solid) S.style.variant = 'outline';
    // A new set or style needs new results; color and weight only redraw.
    if (patch.set !== undefined && patch.set !== before.set || patch.variant !== undefined && patch.variant !== before.variant) { S.all = false; schedule(0); }
    store.prefs[presId] = Object.assign({}, S.style);
    save();
    render();
  }
  function stylePanel(ds, matches) {
    const st = S.style;
    const h1 = SET[st.set];
    const row = (label, ...items) => el('div', { class: 'srow' }, el('span', { class: 'lb' }, label), ...items);
    const chip = (text, on, fn) => btn('ch' + (on ? ' on' : ''), text, fn);
    const p = el('div', { class: 'stp' },
      (() => { const r = row('Set', ...HOUSE.map((h) => chip(h.name, !S.all && st.set === h.p, () => setStyle({ set: h.p }))), chip('All 257', S.all, () => { S.all = !S.all; render(); schedule(0); })); r.classList.add('sets'); return r; })(),
      h1 && h1.solid ? row('Style', chip('Outline', st.variant !== 'solid', () => setStyle({ variant: 'outline' })), chip('Solid', st.variant === 'solid', () => setStyle({ variant: 'solid' }))) : null,
      h1 && h1.stroke && st.variant !== 'solid' ? row('Weight', ...[1, 1.5, 2].map((w) => chip(String(w), st.w === w, () => setStyle({ w })))) : null,
      row('Color', ...colorChoices().map((c) => { const b = btn('sw' + (c === st.color.toLowerCase() ? ' on' : ''), '', () => setStyle({ color: c }), { 'aria-label': c, title: c }); b.style.background = c; return b; })),
      row('Size', ...['S', 'M', 'L'].map((z) => chip(z, st.size === z, () => setStyle({ size: z })))));
    // A placed icon selected: its look changes where it was chosen, here,
    // redrawn at the new weight, color or size (a border on top would only
    // thicken its outline).
    const m = S.replace && store.meta[S.replace];
    if (m && m.st) {
      const it = store.defs[m.k];
      const same = m.st.set === st.set && m.st.variant === st.variant;
      const differs = m.st.w !== st.w || m.st.color.toLowerCase() !== st.color.toLowerCase() || (m.st.size || 'M') !== st.size;
      if (it && same && differs) p.append(el('div', { class: 'acts' }, btn('pb', S.replaceAll ? 'Apply to all of them here' : 'Apply to this icon', () => replaceWith(it, { restyle: true }))));
      else if (it && !same) p.append(el('div', { class: 'note' }, 'Another set: pick the icon in it to swap this one.'));
    }
    if (ds && !matches) {
      const h2 = SET[ds.set];
      p.append(el('div', { class: 'note' }, `This deck’s icons are ${h2 ? h2.name : ds.set}${ds.variant === 'solid' ? ' solid' : h2 && h2.stroke ? ' at ' + ds.w : ''}. New ones will look different.`),
        el('div', { class: 'acts' }, btn('gb', 'Use the deck’s style', () => setStyle({ set: ds.set, variant: ds.variant, w: ds.w, color: ds.color, size: ds.size }))));
    }
    return p;
  }

  // Selection changes: a placed icon selected means "replace".
  let selT = 0;
  const onSel = (e) => {
    if (!ui || H.busy()) return;
    const path = e.composedPath ? e.composedPath() : [];
    if (path.includes(ui.node)) return; // the palette's own clicks and keys
    const host = ui.node.getRootNode().host;
    const onCanvas = e.type === 'mouseup' && !path.includes(host);
    clearTimeout(selT); selT = setTimeout(() => syncReplace(onCanvas), 120);
  };
  document.addEventListener('mouseup', onSel, true);
  document.addEventListener('keyup', onSel, true);

  self.SVG2S_ICONS = {
    open, close, toggle, isOpen: () => !!ui,
    chooseFiles: () => { if (!ui) open(); chooseFiles(); },
    // For Layers: a placed icon's name ("rune sword"), else null.
    nameFor: (id) => { const m = store.meta[id]; return m && m.p === presId ? m.k.split(':')[1].replace(/-/g, ' ') : null; },
    // For tests.
    _setFetcher: (fn) => { fetcher = fn; cache.clear(); },
    _state: () => S, _store: () => store, _tidy: tidy,
  };
})();
