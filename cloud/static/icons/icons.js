// Icon library: search, filters, tray, and Copy for Slides.
// Copy for Slides runs the extension's own converter in the page (vendor/svg-convert.js) and writes the
// result to the clipboard in Google Slides' own drawing format, the same way the add-on dialog does.
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const track = (ev, p) => { try { window.gtag && gtag('event', ev, p); } catch (_) {} };
  const SLIDE_W = 720, SLIDE_H = 405; // points, default 16:9 deck
  const SIZES = { S: 36, M: 72, L: 144 };
  const SWATCHES = ['#000000', '#6b6f76', '#0066FF', '#34a853', '#ea4335', '#FFC700'];
  const LABELS = {
    style: { outline: 'Outline', solid: 'Solid', duotone: 'Duotone', color: 'Color' },
    kind: { icon: 'Icons', brand: 'Logos', emoji: 'Emoji', flag: 'Flags' },
    credit: { 0: 'No credit needed', 1: 'Credit required' },
  };

  // ---------------------------------------------------------------- converter + clipboard
  let convReady = null;
  function loadScript(src) {
    return new Promise((ok, bad) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = bad; document.head.append(s); });
  }
  function loadConverter() {
    if (!convReady) convReady = loadScript('/static/icons/vendor/svg-convert.js').then(() => loadScript('/static/icons/vendor/geo-ops.js'));
    return convReady;
  }
  function svgFor(ic, color) {
    const [l, t, w, h] = ic.vb;
    const body = color ? ic.body.replaceAll('currentColor', color) : ic.body;
    return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="${l} ${t} ${w} ${h}">${body}</svg>`;
  }
  // Must run inside the click that asked for it: browsers only allow a clipboard write during a user gesture.
  function writeClipboard(data) {
    const t = document.createElement('div');
    t.contentEditable = 'true'; t.textContent = 'x';
    t.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
    document.body.append(t);
    const onCopy = (e) => { e.preventDefault(); for (const [k, v] of Object.entries(data)) e.clipboardData.setData(k, v); };
    t.addEventListener('copy', onCopy);
    const r = document.createRange(); r.selectNodeContents(t);
    const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (_) {}
    t.removeEventListener('copy', onCopy); t.remove(); sel.removeAllRanges();
    return ok;
  }
  function copyForSlides(ic, color, size) {
    if (!window.SVG2S_CONVERT) { toast('Getting the converter ready. Click Copy again in a moment.'); loadConverter(); return false; }
    const s = SIZES[size] || SIZES.M;
    const [, , w, h] = ic.vb;
    const bw = w >= h ? s : s * w / h, bh = h >= w ? s : s * h / w;
    let bundle;
    try {
      bundle = SVG2S_CONVERT.buildClipBundleAt([new TextEncoder().encode(svgFor(ic, color))], (SLIDE_W - bw) / 2, (SLIDE_H - bh) / 2, bw, bh);
    } catch (e) { toast('This icon could not be converted. Download the SVG instead.'); return false; }
    const ok = writeClipboard(bundle);
    if (ok) {
      const mac = /Mac|iPhone|iPad/.test(navigator.platform);
      toast(`Copied. Click your slide and press <kbd>${mac ? '⌘' : 'Ctrl'}</kbd>+<kbd>V</kbd>.` + (ic.credit ? ' Add the credit line too.' : '') + (pt = pitch()), pt ? 9000 : 5000);
      track('icon_copy', { icon_set: ic.set, icon_name: ic.name });
    } else toast('Your browser blocked the copy. Try again, or download the SVG.');
    return ok;
  }
  // Several icons: a grid of equal cells, as wide as suits a 16:9 slide, centered, each icon its own group.
  const MAX_PICK = 48;
  function gridLayout(n, size) {
    const M = 36, R = 0.5; // margin (pt), gap as a share of the cell
    const cols = Math.min(n, Math.max(1, Math.ceil(Math.sqrt(n * SLIDE_W / SLIDE_H))));
    const rows = Math.ceil(n / cols);
    const cell = Math.min(SIZES[size] || SIZES.M, (SLIDE_W - 2 * M) / (cols + (cols - 1) * R), (SLIDE_H - 2 * M) / (rows + (rows - 1) * R));
    const gap = cell * R;
    return { cols, cell, gap, x: (SLIDE_W - (cols * cell + (cols - 1) * gap)) / 2, y: (SLIDE_H - (rows * cell + (rows - 1) * gap)) / 2 };
  }
  function copyManyForSlides(items, color, size) {
    if (!window.SVG2S_CONVERT) { toast('Getting the converter ready. Click Copy again in a moment.'); loadConverter(); return false; }
    const g = gridLayout(items.length, size);
    let bundle;
    try {
      bundle = SVG2S_CONVERT.buildClipGridAt(items.map((ic) => new TextEncoder().encode(svgFor(ic, ic.style === 'color' ? null : color))), g.x, g.y, g.cell, g.gap, g.cols);
    } catch (e) { toast('One of these icons could not be converted. Try fewer at a time.'); return false; }
    if (!writeClipboard(bundle)) { toast('Your browser blocked the copy. Try again.'); return false; }
    const mac = /Mac|iPhone|iPad/.test(navigator.platform);
    const need = items.filter((i) => i.credit).length;
    toast(`Copied ${items.length} icons. Click your slide and press <kbd>${mac ? '⌘' : 'Ctrl'}</kbd>+<kbd>V</kbd>. They land in a grid.` + (need ? ` ${need} need a credit line.` : '') + (pt = pitch()), pt ? 9000 : 5000);
    track('icon_copy_many', { count: items.length });
    return true;
  }
  let SETS = {};
  const setsReady = fetch('/api/icons/sets').then((r) => r.json()).then((s) => { s.forEach((x) => { SETS[x.prefix] = x; }); }).catch(() => {});
  function creditLine(ic) {
    const s = SETS[ic.set] || {};
    return `“${ic.name}” icon from ${s.name || ic.set}${s.author ? ' by ' + s.author : ''}, ${s.license_title || s.license || ''} (${s.license_url || s.license || ''})`;
  }
  // A plain (stored, uncompressed) ZIP: enough for a folder of small SVGs, no library needed.
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(b) { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  function zip(files) {
    const enc = new TextEncoder(), parts = [], dir = []; let off = 0;
    const u16 = (v) => [v & 255, (v >> 8) & 255], u32 = (v) => [v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >>> 24) & 255];
    for (const [name, text] of files) {
      const nb = enc.encode(name), db = enc.encode(text), crc = crc32(db);
      const head = [...u32(0x04034b50), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(db.length), ...u32(db.length), ...u16(nb.length), ...u16(0)];
      parts.push(new Uint8Array(head), nb, db);
      dir.push(new Uint8Array([...u32(0x02014b50), ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(db.length), ...u32(db.length), ...u16(nb.length), ...u16(0), ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(off)]), nb);
      off += head.length + nb.length + db.length;
    }
    const dirLen = dir.reduce((n, b) => n + b.length, 0);
    const end = new Uint8Array([...u32(0x06054b50), ...u16(0), ...u16(0), ...u16(files.length), ...u16(files.length), ...u32(dirLen), ...u32(off), ...u16(0)]);
    return new Blob([...parts, ...dir, end], { type: 'application/zip' });
  }
  function downloadZip(items, color) {
    const files = items.map((ic) => [`${ic.set}-${ic.name}.svg`, `<!-- ${creditLine(ic).replace(/--/g, '-‐')}. https://svgslid.es/icons/${ic.set}/${ic.name} -->\n` + svgFor(ic, ic.style === 'color' ? null : color)]);
    const credits = items.map((ic) => `${ic.set}-${ic.name}.svg: ${creditLine(ic)}${ic.credit ? '  [credit required]' : ''}`).join('\n');
    files.push(['CREDITS.txt', 'Icons from https://svgslid.es/icons\nLines marked [credit required] are CC BY: show that credit with the icon (on the slide or in the deck).\n\n' + credits + '\n']);
    const a = document.createElement('a'); a.href = URL.createObjectURL(zip(files)); a.download = `svgslides-icons-${items.length}.zip`;
    document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    track('icon_download_zip', { count: items.length });
  }

  async function copyText(text, msg) {
    try { await navigator.clipboard.writeText(text); toast(msg); } catch (_) { writeClipboard({ 'text/plain': text }) && toast(msg); }
  }
  // Once per visit, the first successful copy also mentions the extension,
  // which edits the pasted shapes inside Slides. site.js tracks the click.
  const CWS = 'https://chromewebstore.google.com/detail/svg-to-slides/bdhhnakellmdnbgbdokiojipaebdeioi?utm_source=svgslid.es&utm_medium=web&utm_campaign=icons&utm_content=copy';
  let pitched = false, pt = '';
  function pitch() {
    if (pitched) return '';
    pitched = true;
    return ` <span class="tpitch">To edit points, recolor or combine them inside Slides, <a href="${CWS}" target="_blank" rel="noopener" data-cta="copy">get the free extension</a>.</span>`;
  }
  let toastT;
  function toast(html, ms = 2600) {
    let t = $('.toast'); if (!t) { t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); document.body.append(t); }
    t.innerHTML = html; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => { t.hidden = true; }, ms);
  }

  // ---------------------------------------------------------------- actions (tray and icon page)
  function actions(host, ic) {
    const recolor = !ic.palette && ic.body.includes('currentColor');
    let color = '#000000', size = 'M';
    host.innerHTML = `<div class="acts">
      ${recolor ? `<div class="row"><span class="lbl">Color</span>${SWATCHES.map((c) => `<button class="sw" style="background:${c}" data-c="${c}" aria-label="Color ${c}" aria-pressed="${c === color}"></button>`).join('')}
        <label class="sw pick" aria-label="Pick a color"><input type="color" value="#000000"></label></div>` : ''}
      <div class="row"><span class="lbl">Size</span><span class="seg">${Object.keys(SIZES).map((k) => `<button data-s="${k}" aria-pressed="${k === size}">${{ S: 'Small', M: 'Medium', L: 'Large' }[k]}</button>`).join('')}</span></div>
      <button class="go" data-a="copy">Copy for Slides</button>
      <p class="hint">Then click your slide and paste. It lands as editable shapes.</p>
      <div class="sub"><button data-a="svg">Copy SVG</button><a data-a="dl" href="/icons/${encodeURIComponent(ic.set)}/${encodeURIComponent(ic.name)}.svg?download=1" rel="nofollow">Download SVG</a></div>
    </div>`;
    const preview = (c) => document.querySelectorAll(`[data-pv="${CSS.escape(ic.set + ':' + ic.name)}"] svg, .ipage[data-k="${CSS.escape(ic.set + ':' + ic.name)}"] .ipv svg`).forEach((s) => { s.style.color = c; });
    host.addEventListener('click', (e) => {
      const b = e.target.closest('button,a'); if (!b) return;
      if (b.dataset.c) { color = b.dataset.c; host.querySelectorAll('.sw[data-c]').forEach((x) => x.setAttribute('aria-pressed', x === b)); preview(color); }
      else if (b.dataset.s) { size = b.dataset.s; host.querySelectorAll('[data-s]').forEach((x) => x.setAttribute('aria-pressed', x === b)); }
      else if (b.dataset.a === 'copy') copyForSlides(ic, recolor ? color : null, size);
      else if (b.dataset.a === 'svg') { copyText(svgFor(ic, recolor ? color : null), 'SVG code copied.'); track('icon_copy_svg', { icon_set: ic.set, icon_name: ic.name }); }
      else if (b.dataset.a === 'dl') { b.href = b.href.replace(/(&color=[0-9a-f]{6})?$/i, recolor ? '&color=' + color.slice(1) : ''); track('icon_download', { icon_set: ic.set, icon_name: ic.name }); }
    });
    const pick = host.querySelector('input[type=color]');
    if (pick) pick.addEventListener('input', () => { color = pick.value; host.querySelectorAll('.sw[data-c]').forEach((x) => x.setAttribute('aria-pressed', false)); preview(color); });
    loadConverter();
  }

  // ---------------------------------------------------------------- tray
  const tray = $('#tray');
  let trayKey = null, listUrl = null;
  async function openTray(set, name, push = true) {
    if (!tray) return;
    const key = set + ':' + name;
    trayKey = key;
    document.querySelectorAll('.ic.on').forEach((x) => x.classList.remove('on'));
    document.querySelector(`.ic[data-k="${CSS.escape(key)}"]`)?.classList.add('on');
    if (push) { if (!location.pathname.match(/^\/icons\/[^/]+\/[^/]+$/)) listUrl = location.pathname + location.search; history.pushState({ tray: key }, '', `/icons/${set}/${name}`); }
    tray.hidden = false;
    tray.innerHTML = '<p class="src">Loading…</p>';
    let ic;
    try { ic = await (await fetch(`/api/icons/icon/${encodeURIComponent(set)}/${encodeURIComponent(name)}`)).json(); } catch (_) { tray.innerHTML = '<p>Could not load this icon.</p>'; return; }
    if (trayKey !== key) return;
    const [l, t, w, h] = ic.vb;
    const pretty = name.replace(/[-_]+/g, ' ');
    tray.innerHTML = `<button class="x" aria-label="Close">×</button>
      <h2>${esc(pretty)}</h2>
      <p class="src"><a href="/icons/${esc(set)}">${esc(ic.set_name)}</a> · ${ic.license_url ? `<a href="${esc(ic.license_url)}" rel="nofollow noopener" target="_blank">${esc(ic.license_title)}</a>` : esc(ic.license_title)}${ic.kind === 'brand' ? ' · logo' : ''}</p>
      <div class="pv" data-pv="${esc(key)}"><svg viewBox="${l} ${t} ${w} ${h}" aria-hidden="true">${ic.body}</svg></div>
      <div class="ta"></div>
      <p class="credit${ic.credit ? ' req' : ''}"><span>${ic.credit ? 'Credit required' : 'Credit (optional)'}</span><code>${esc(ic.credit_line)}</code><button data-a="credit">Copy credit line</button></p>
      ${ic.kind === 'brand' ? '<p class="hint">A logo or other mark: the license covers the drawing, and the mark belongs to its owner.</p>' : ''}
      <a class="more" href="/icons/${esc(set)}/${esc(name)}">Open icon page →</a>`;
    actions(tray.querySelector('.ta'), ic);
    tray.querySelector('.x').onclick = () => closeTray();
    tray.querySelector('[data-a=credit]').onclick = () => { copyText(ic.credit_line, 'Credit line copied.'); track('icon_copy_credit', { icon_set: set }); };
    tray.querySelector('.go')?.focus({ preventScroll: true });
    track('icon_open', { icon_set: set, icon_name: name });
  }
  function closeTray(pop = false) {
    if (!tray || tray.hidden) return;
    tray.hidden = true; trayKey = null;
    document.querySelectorAll('.ic.on').forEach((x) => x.classList.remove('on'));
    if (!pop) history.pushState({}, '', listUrl || '/icons');
  }
  addEventListener('keydown', (e) => { if (e.key === 'Escape') closeTray(); });
  addEventListener('popstate', () => {
    const m = location.pathname.match(/^\/icons\/([^/]+)\/([^/]+)$/);
    if (m && $('#ib')) openTray(m[1], decodeURIComponent(m[2]), false); else closeTray(true);
  });

  // ---------------------------------------------------------------- browser
  const ib = $('#ib');
  if (ib) {
    const fixed = JSON.parse(ib.dataset.state || '{}');
    const P = new URLSearchParams(location.search);
    const st = { q: P.get('q') || '', style: P.get('style') || '', kind: P.get('kind') || '', license: P.get('license') || P.get('licence') || '',
      set: fixed.set || P.get('set') || '', collection: P.get('collection') || '', sort: P.get('sort') || '' };
    const grid = $('#ib-grid'), more = $('#ib-more'), count = $('#ib-count'), filters = $('#ib-filters'), q = $('#ib-q');
    q.value = st.q;
    let page = 0, total = 0, busy = false, seq = 0;
    const setNames = SETS;
    const seen = new Map(); // key -> item, for everything loaded into the grid
    const sel = new Map();  // key -> item, the current selection (kept across searches)
    const tile = (it) => {
      const [l, t, w, h] = it.vb, k = it.set + ':' + it.name;
      seen.set(k, it);
      const on = sel.has(k);
      return `<div class="ic${on ? ' picked' : ''}" data-k="${esc(k)}"><a href="/icons/${esc(it.set)}/${esc(it.name)}" title="${esc(it.name)} (${esc(it.set)})"><svg viewBox="${l} ${t} ${w} ${h}" aria-hidden="true">${it.body}</svg><span>${esc(it.name)}</span></a>` +
        `<button type="button" class="pick" aria-pressed="${on}" aria-label="Select ${esc(it.name)} (${esc(it.set)})"></button></div>`;
    };
    // ---- selection and bulk bar
    const bar = document.createElement('div');
    bar.className = 'bulk'; bar.hidden = true; bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Selected icons');
    document.body.append(bar);
    let bColor = '#000000', bSize = 'S';
    function renderBar() {
      ib.classList.toggle('selecting', sel.size > 0);
      bar.hidden = sel.size === 0;
      if (!sel.size) return;
      const need = [...sel.values()].filter((i) => i.credit).length;
      bar.innerHTML = `<div class="bin">
        <b>${sel.size} selected</b>
        <span class="row">${SWATCHES.map((c) => `<button class="sw" style="background:${c}" data-c="${c}" aria-label="Color ${c}" aria-pressed="${c === bColor}"></button>`).join('')}</span>
        <span class="seg">${Object.keys(SIZES).map((k) => `<button data-s="${k}" aria-pressed="${k === bSize}">${{ S: 'Small', M: 'Medium', L: 'Large' }[k]}</button>`).join('')}</span>
        <button class="go" data-a="copy">Copy ${sel.size} for Slides</button>
        <button class="lnk" data-a="zip">Download SVGs (.zip)</button>
        ${need ? `<button class="lnk" data-a="credits">Copy ${need} credit line${need === 1 ? '' : 's'}</button>` : ''}
        <button class="lnk" data-a="clear">Clear</button></div>`;
    }
    async function toggle(k) {
      let it = seen.get(k);
      if (!it) { // a server-rendered tile clicked before the live grid loaded
        const [s, n] = k.split(/:(.*)/);
        try { it = await (await fetch(`/api/icons/icon/${encodeURIComponent(s)}/${encodeURIComponent(n)}`)).json(); seen.set(k, it); } catch (_) { return; }
      }
      if (sel.has(k)) sel.delete(k);
      else { if (sel.size >= MAX_PICK) { toast(`Up to ${MAX_PICK} icons at a time.`); return; } sel.set(k, it); }
      const el = grid.querySelector(`.ic[data-k="${CSS.escape(k)}"]`);
      if (el) { el.classList.toggle('picked', sel.has(k)); el.querySelector('.pick').setAttribute('aria-pressed', sel.has(k)); }
      renderBar(); loadConverter();
    }
    bar.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return;
      const items = [...sel.values()];
      if (b.dataset.c) { bColor = b.dataset.c; renderBar(); }
      else if (b.dataset.s) { bSize = b.dataset.s; renderBar(); }
      else if (b.dataset.a === 'copy') copyManyForSlides(items, bColor, bSize);
      else if (b.dataset.a === 'zip') setsReady.then(() => downloadZip(items, bColor));
      else if (b.dataset.a === 'credits') setsReady.then(() => copyText(items.filter((i) => i.credit).map(creditLine).join('\n'), 'Credit lines copied.'));
      else if (b.dataset.a === 'clear') { sel.clear(); grid.querySelectorAll('.ic.picked').forEach((x) => { x.classList.remove('picked'); x.querySelector('.pick').setAttribute('aria-pressed', false); }); renderBar(); }
    });
    // Capture phase, so this sees whether the tray was open before the tray's own Escape handler closes it.
    addEventListener('keydown', (e) => { if (e.key === 'Escape' && sel.size && (!tray || tray.hidden)) bar.querySelector('[data-a=clear]')?.click(); }, true);
    function syncUrl() {
      if (trayKey) return;
      const u = new URLSearchParams();
      for (const k of ['q', 'style', 'kind', 'license', 'collection', 'sort']) if (st[k]) u.set(k, st[k]);
      if (st.set && !fixed.set) u.set('set', st.set);
      const s = u.toString();
      history.replaceState(history.state, '', location.pathname + (s ? '?' + s : ''));
    }
    function renderFilters(f) {
      const chips = (key, vals) => vals.map(([v, label]) => {
        const n = f ? (f[key === 'license' ? 'credit' : key] || {})[key === 'license' ? (v === 'credit' ? '1' : '0') : v] : null;
        const on = st[key].split(',').includes(v);
        return `<button class="chip" data-f="${key}" data-v="${v}" aria-pressed="${on}"${!on && n === 0 ? ' disabled' : ''}>${label}${n != null ? ` <small>${n.toLocaleString()}</small>` : ''}</button>`;
      }).join('');
      const setOpts = f && f.set ? Object.entries(f.set) : [];
      const cols = f && f.collection ? Object.entries(f.collection) : [];
      filters.innerHTML =
        `<div class="fg"><b>Style</b>${chips('style', Object.entries(LABELS.style))}</div>` +
        `<div class="fg"><b>Type</b>${chips('kind', Object.entries(LABELS.kind))}</div>` +
        `<div class="fg"><b>License</b>${chips('license', [['no-credit', 'No credit needed'], ['credit', 'Credit required']])}</div>` +
        `<div class="fg">${fixed.set ? '' : `<select class="fsel" data-f="set" aria-label="Icon set"><option value="">All sets</option>${
          (st.set && !setOpts.some(([k]) => k === st.set) ? [[st.set, null]] : []).concat(setOpts).map(([k, n]) => `<option value="${esc(k)}"${k === st.set ? ' selected' : ''}>${esc(setNames[k]?.name || k)}${n != null ? ` (${n.toLocaleString()})` : ''}</option>`).join('')}</select>`}
          <select class="fsel" data-f="collection" aria-label="Collection"><option value="">All collections</option>${cols.map(([k, n]) => `<option value="${esc(k)}"${k === st.collection ? ' selected' : ''}>${esc(k)} (${n.toLocaleString()})</option>`).join('')}</select>
          <select class="fsel" data-f="sort" aria-label="Sort"><option value="">Best match</option><option value="name"${st.sort === 'name' ? ' selected' : ''}>A to Z</option><option value="set"${st.sort === 'set' ? ' selected' : ''}>By set</option></select>
          ${['style', 'kind', 'license', 'collection', 'sort'].some((k) => st[k]) || (st.set && !fixed.set) ? '<button class="clear" data-f="clear">Clear filters</button>' : ''}</div>`;
    }
    async function load(reset) {
      const my = ++seq;
      if (reset) { page = 0; }
      busy = true;
      const u = new URLSearchParams({ q: st.q, style: st.style, kind: st.kind, license: st.license, set: st.set, collection: st.collection, sort: st.sort, page, facets: reset ? 1 : 0 });
      let d;
      try { d = await (await fetch('/api/icons/search?' + u)).json(); } catch (_) { busy = false; return; }
      if (my !== seq) return;
      busy = false;
      if (reset) {
        total = d.total; grid.innerHTML = '';
        renderFilters(d.facets);
        count.innerHTML = total ? `${total.toLocaleString()} icon${total === 1 ? '' : 's'}${st.q ? ` for “${esc(st.q)}”` : ''} <button type="button" class="lnk" data-a="pickall">Select the first ${Math.min(total, MAX_PICK)}</button>` : '';
        if (!total) grid.innerHTML = `<p class="ib-empty">No icons match${st.q ? ` “${esc(st.q)}”` : ''}. Try fewer words or clear a filter.</p>`;
        if (st.q) track('icon_search', { search_term: st.q, results: total });
      }
      grid.insertAdjacentHTML('beforeend', d.items.map(tile).join(''));
      if (trayKey) document.querySelector(`.ic[data-k="${CSS.escape(trayKey)}"]`)?.classList.add('on');
      const shown = grid.querySelectorAll('.ic').length;
      more.innerHTML = shown < total ? `<button type="button">Show more (${(total - shown).toLocaleString()} left)</button>` : '';
    }
    let qt;
    q.addEventListener('input', () => { clearTimeout(qt); qt = setTimeout(() => { st.q = q.value.trim(); syncUrl(); load(true); }, 220); });
    filters.addEventListener('click', (e) => {
      const b = e.target.closest('[data-f]'); if (!b || b.tagName === 'SELECT') return;
      if (b.dataset.f === 'clear') { for (const k of ['style', 'kind', 'license', 'collection', 'sort']) st[k] = ''; if (!fixed.set) st.set = ''; }
      else {
        const k = b.dataset.f, v = b.dataset.v;
        const cur = new Set(st[k].split(',').filter(Boolean));
        if (k === 'license') st[k] = cur.has(v) ? '' : v;
        else { cur.has(v) ? cur.delete(v) : cur.add(v); st[k] = [...cur].join(','); }
      }
      syncUrl(); load(true);
    });
    filters.addEventListener('change', (e) => { const s = e.target.closest('select[data-f]'); if (!s) return; st[s.dataset.f] = s.value; syncUrl(); load(true); });
    more.addEventListener('click', () => { if (!busy) { page++; load(false); } });
    new IntersectionObserver((es) => { if (es[0].isIntersecting && !busy && more.querySelector('button') && page < 30) { page++; load(false); } }, { rootMargin: '600px' }).observe(more);
    grid.addEventListener('click', (e) => {
      const t = e.target.closest('.ic'); if (!t) return;
      if (e.target.closest('.pick') || sel.size || e.shiftKey) { e.preventDefault(); toggle(t.dataset.k); return; }
      if (e.metaKey || e.ctrlKey) return; // open in a new tab
      e.preventDefault(); const [s, n] = t.dataset.k.split(/:(.*)/); openTray(s, n);
    });
    count.addEventListener('click', (e) => {
      if (!e.target.closest('[data-a=pickall]')) return;
      for (const el of grid.querySelectorAll('.ic')) { if (sel.size >= MAX_PICK) break; if (!sel.has(el.dataset.k)) toggle(el.dataset.k); }
    });
    // Server-rendered tiles are already in the grid; replace them with a live, filterable list.
    load(true);
    if (location.pathname.split('/').length === 4) { const [, , s, n] = location.pathname.split('/'); openTray(s, decodeURIComponent(n), false); }
  }

  // ---------------------------------------------------------------- icon page
  const ip = $('.ipage');
  if (ip) {
    const [set, name] = ip.dataset.k.split(/:(.*)/);
    fetch(`/api/icons/icon/${encodeURIComponent(set)}/${encodeURIComponent(name)}`).then((r) => r.json()).then((ic) => {
      actions($('#ipactions'), ic);
      const c = $('#credit');
      if (c) { const b = document.createElement('button'); b.textContent = 'Copy credit line'; b.onclick = () => copyText(ic.credit_line, 'Credit line copied.'); c.after(b); c.parentElement.classList.toggle('req', ic.credit); }
    });
  }
})();
