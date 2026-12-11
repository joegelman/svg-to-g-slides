// /copy: the page behind the MCP server's Copy for Slides links.
//   /copy?icons=lucide:house,tabler:star&color=0066ff&size=m#svg=<deflate-raw, base64url>&svg=...
// Icons come from the library API; SVGs travel in the #fragment, which the browser never sends to
// the server. One click converts them with the site's converter (vendor/svg-convert.js, the same one
// /icons uses) and writes Google Slides' drawing format to the clipboard. Layout matches /icons and
// the local MCP server (mcp/src/layout.js): one item centered on a 16:9 slide, several in a grid.
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const track = (ev, p) => { try { window.gtag && gtag('event', ev, p); } catch (_) {} };
  const SLIDE_W = 720, SLIDE_H = 405;
  const SIZES = { s: 36, m: 72, l: 144 };
  const MAX = 48;
  const mac = /Mac|iPhone|iPad/.test(navigator.platform);
  const box = $('#cp'), lede = $('#cp-lede'), title = $('#cp-title');

  function loadScript(src) {
    return new Promise((ok, bad) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = bad; document.head.append(s); });
  }
  const convReady = loadScript('/static/icons/vendor/svg-convert.js').then(() => loadScript('/static/icons/vendor/geo-ops.js'));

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

  // Same arithmetic as icons.js (copyForSlides, gridLayout) and mcp/src/layout.js.
  // The root's viewBox, as the converter reads it (default 0 0 100 100).
  function vbOf(svg) {
    const root = new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement;
    const p = (root.getAttribute('viewBox') || '0 0 100 100').trim().split(/\s+/).map(Number);
    return p.length === 4 && p.every(Number.isFinite) ? p : [0, 0, 100, 100];
  }
  function single(svg, s) {
    const [, , w, h] = vbOf(svg);
    const bw = w >= h ? s : s * w / h, bh = h >= w ? s : s * h / w;
    return { x: (SLIDE_W - bw) / 2, y: (SLIDE_H - bh) / 2, w: bw, h: bh };
  }
  function grid(n, s) {
    const M = 36, R = 0.5;
    const cols = Math.min(n, Math.max(1, Math.ceil(Math.sqrt(n * SLIDE_W / SLIDE_H))));
    const rows = Math.ceil(n / cols);
    const cell = Math.min(s, (SLIDE_W - 2 * M) / (cols + (cols - 1) * R), (SLIDE_H - 2 * M) / (rows + (rows - 1) * R));
    const gap = cell * R;
    return { cols, cell, gap, x: (SLIDE_W - (cols * cell + (cols - 1) * gap)) / 2, y: (SLIDE_H - (rows * cell + (rows - 1) * gap)) / 2 };
  }

  async function inflate(b64) {
    const bin = atob(b64.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((b64.length + 3) % 4));
    const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Response(stream).text();
  }
  function svgFor(ic, color) {
    const [l, t, w, h] = ic.vb;
    const body = color ? ic.body.replaceAll('currentColor', color) : ic.body;
    return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="${l} ${t} ${w} ${h}">${body}</svg>`;
  }

  async function load() {
    const q = new URLSearchParams(location.search);
    const frag = new URLSearchParams(location.hash.slice(1));
    const hex = /^[0-9a-f]{6}$/i.test(q.get('color') || '') ? '#' + q.get('color') : null;
    const sz = q.get('size') || '';
    const items = [];
    const ids = (q.get('icons') || '').split(',').map((s) => s.trim()).filter(Boolean);
    const icons = await Promise.all(ids.map(async (id) => {
      const [set, name] = id.split(/:(.*)/);
      try {
        const r = await fetch(`/api/icons/icon/${encodeURIComponent(set)}/${encodeURIComponent(name)}`);
        if (!r.ok) throw new Error();
        return await r.json();
      } catch (_) { return { missing: id }; }
    }));
    for (const ic of icons) {
      if (ic.missing) { items.push({ label: ic.missing, error: 'No such icon' }); continue; }
      const color = ic.style === 'color' ? null : (hex || '#000000');
      items.push({ label: `${ic.set}:${ic.name}`, svg: svgFor(ic, color), icon: true, credit: ic.credit ? ic.credit_line : null, url: ic.url });
    }
    for (const b of frag.getAll('svg')) {
      try {
        let svg = await inflate(b);
        if (hex) svg = svg.replaceAll('currentColor', hex);
        if (!/<svg[\s>]/i.test(svg)) throw new Error();
        items.push({ label: `SVG ${items.length + 1}`, svg });
      } catch (_) { items.push({ label: `SVG ${items.length + 1}`, error: 'This SVG could not be read from the link' }); }
    }
    return { items: items.slice(0, MAX), size: SIZES[sz] ? sz : (+sz >= 8 && +sz <= 700 ? +sz : null), allIcons: items.every((i) => i.icon) };
  }

  function preview(it) {
    if (it.error) return `<figure class="cp-it bad"><div class="cp-pv">!</div><figcaption>${esc(it.label)}<br><small>${esc(it.error)}</small></figcaption></figure>`;
    const src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(it.svg);
    return `<figure class="cp-it"><div class="cp-pv"><img src="${src}" alt=""></div><figcaption>${it.url ? `<a href="${esc(it.url)}">${esc(it.label)}</a>` : esc(it.label)}</figcaption></figure>`;
  }

  load().then(({ items, size, allIcons }) => {
    const ok = items.filter((i) => !i.error);
    if (!items.length) {
      title.textContent = 'Nothing to copy';
      lede.innerHTML = 'This link carries no icons or SVGs. <a href="/icons">Browse the icon library</a>.';
      return;
    }
    let sizeKey = typeof size === 'string' ? size : null, sizePt = typeof size === 'number' ? size : null;
    if (!sizeKey && !sizePt) sizeKey = allIcons ? 'm' : 'l';
    const n = ok.length;
    title.textContent = n === 1 ? 'Copy for Google Slides' : `Copy ${n} for Google Slides`;
    lede.innerHTML = `Click Copy for Slides, then click your slide and press <kbd>${mac ? '⌘' : 'Ctrl'}</kbd>+<kbd>V</kbd>.` +
      (n > 1 ? ' They land in a grid, each its own group.' : '');
    const credits = ok.map((i) => i.credit).filter(Boolean);
    box.innerHTML = `<div class="cp-grid">${items.map(preview).join('')}</div>
      <div class="cp-bar">
        <span class="seg" role="group" aria-label="Size">${Object.keys(SIZES).map((k) => `<button type="button" data-s="${k}" aria-pressed="${k === sizeKey}">${{ s: 'Small', m: 'Medium', l: 'Large' }[k]}</button>`).join('')}</span>
        <button type="button" class="go" id="copy-for-slides" ${n ? '' : 'disabled'}>Copy${n > 1 ? ' ' + n : ''} for Slides</button>
      </div>
      <p class="cp-msg" id="cp-msg" role="status"></p>
      ${credits.length ? `<div class="cp-credit"><p><b>Credit required.</b> Add ${credits.length > 1 ? 'these lines' : 'this line'} to the slide or the deck:</p><pre id="cp-credits">${esc(credits.join('\n'))}</pre><button type="button" id="cp-copy-credits">Copy credit ${credits.length > 1 ? 'lines' : 'line'}</button></div>` : ''}`;
    box.querySelectorAll('[data-s]').forEach((b) => b.addEventListener('click', () => {
      sizeKey = b.dataset.s; sizePt = null;
      box.querySelectorAll('[data-s]').forEach((x) => x.setAttribute('aria-pressed', x === b));
    }));
    const msg = $('#cp-msg');
    $('#copy-for-slides').addEventListener('click', () => {
      const C = window.SVG2S_CONVERT;
      if (!C) { msg.textContent = 'Getting the converter ready. Click Copy again in a moment.'; return; }
      const s = sizePt || SIZES[sizeKey];
      const src = ok.map((i) => new TextEncoder().encode(i.svg));
      let bundle;
      try {
        if (src.length === 1) { const b = single(ok[0].svg, s); bundle = C.buildClipBundleAt(src, b.x, b.y, b.w, b.h); }
        else { const g = grid(src.length, s); bundle = C.buildClipGridAt(src, g.x, g.y, g.cell, g.gap, g.cols); }
      } catch (e) { msg.textContent = 'This could not be converted: ' + (e && e.message || 'unknown error'); return; }
      if (!writeClipboard(bundle)) { msg.textContent = 'Your browser blocked the copy. Click Copy again.'; return; }
      msg.innerHTML = `Copied. Click your slide and press <kbd>${mac ? '⌘' : 'Ctrl'}</kbd>+<kbd>V</kbd>.` + (credits.length ? ' Add the credit line too.' : '');
      track('copy_link_copy', { count: src.length, has_svg: !allIcons });
    });
    const cc = $('#cp-copy-credits');
    if (cc) cc.addEventListener('click', () => navigator.clipboard.writeText(credits.join('\n')).then(() => { msg.textContent = 'Credit lines copied.'; }));
    convReady.catch(() => { msg.textContent = 'The converter did not load. Reload the page.'; });
  });
})();
