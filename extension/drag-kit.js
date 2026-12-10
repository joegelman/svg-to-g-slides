// Loaded right after shared.js, before every UI script.
//
// Experiment (branch drag-windows): every floating window the extension
// shows can be dragged out of the way. The toolbar, the layers panel, the
// color panel, popovers, the command palette, the editing pills and the
// cards all move.
//
// How you move one:
//   · drag any empty part of it (a header, a title, padding, the toolbar's
//     handle bar). Buttons, fields, sliders and swatches keep working as before;
//   · or hold ⌥ (Alt) and drag from anywhere on it, buttons included;
//   · double-click an empty part to put it back.
//
// The move is a CSS `translate` on top of wherever the extension places the
// window, so the existing placement code (left/top, transforms, flyouts that
// follow the toolbar) is untouched. The toolbar and the layers panel keep
// their spot across reloads (chrome.storage.local, key dragOffsets); the
// others go back to their usual spot the next time they open.
//
// Nothing else needs to call this: it watches for the extension's shadow
// hosts (ids starting "svg2slides-") being added to the page.

console.log('[svg2slides] drag-kit.js loaded');

const DK = (() => {
  // Windows per host. key = remembered across reloads; none = per opening.
  const SPECS = {
    'svg2slides-shape-tools': [['.rail', 'rail'], ['.panel', 'layers'], ['.cpop'], ['.pop'], ['.pal'], ['.apill'], ['.pbar']],
    'svg2slides-editor': [['.rail', 'rail'], ['.cpop'], ['.pop'], ['.pal'], ['.rpill']],
    'svg2slides-first-run': [['.c']],
    'svg2slides-rate': [['.c']],
    'svg2slides-whats-new': [['.c']],
  };
  // Things that do their own thing on press: a plain press on these never
  // starts a drag (⌥ overrides, except where ⌥ already means something).
  const LIVE = 'input, textarea, select, button, a, label, [contenteditable], [role="button"], [role="tab"], [role="slider"], ' +
    '[role="radio"], [role="checkbox"], [role="option"], [data-act], .btn, .field, .sv, .sl, .gbar, .dial, .st, .sw, .cgrid, .row, .eye, .x, .tabs, .list';
  const ALT_LIVE = 'input, textarea, select, [contenteditable], .field, .sv, .sl, .gbar, .dial, .st'; // ⌥ means scrub there
  const SLOP = 4;          // px before a press becomes a drag
  const KEEP = 48;         // px of a window that must stay on screen

  const saved = {};        // key -> { x, y }
  let loaded = false;
  const live = new Set();  // elements with a remembered key currently on the page

  const CSS = `
    .rail:not(.min)::before { content: ''; grid-column: 1 / -1; justify-self: center; width: 24px; height: 4px; border-radius: 2px;
      margin: 2px 0 4px; background: #c4c7c5; cursor: grab; }
    .rail:not(.min):hover::before { background: #8e918f; }
    .cpop .hd, .panel .ph, .pal, .c { cursor: default; }
    .cpop .hd > span:first-child, .panel .ph > span { cursor: grab; }
    .dk-drag, .dk-drag * { cursor: grabbing !important; user-select: none !important; }
    .dk-drag { transition: none !important; animation: none !important; }`;

  function load() {
    try {
      chrome.storage.local.get('dragOffsets', (r) => {
        Object.assign(saved, (r && r.dragOffsets) || {});
        loaded = true;
        live.forEach(apply);
      });
    } catch (_) { loaded = true; }
  }
  function save() {
    try { chrome.storage.local.set({ dragOffsets: saved }); } catch (_) {}
  }

  const off = (node) => node._dk || { x: 0, y: 0 };
  function setOff(node, x, y) {
    node._dk = { x, y };
    node.style.translate = (x || y) ? `${x}px ${y}px` : '';
  }
  function apply(node) {
    if (!loaded || !node.isConnected) return;
    const o = saved[node._dkKey];
    if (o) setOff(node, o.x, o.y), clamp(node);
  }
  // Keep at least KEEP px of the window on screen and its top edge reachable.
  function clamp(node) {
    const r = node.getBoundingClientRect();
    if (!r.width && !r.height) return; // hidden right now
    const o = off(node);
    const bx = r.left - o.x, by = r.top - o.y; // where it would sit unmoved
    const x = Math.max(KEEP - r.width - bx, Math.min(innerWidth - KEEP - bx, o.x));
    const y = Math.max(-by, Math.min(innerHeight - KEEP - by, o.y));
    if (x !== o.x || y !== o.y) setOff(node, x, y);
  }

  function windowIn(path, host) {
    const specs = SPECS[host.id];
    for (const n of path) {
      if (n === host || !(n instanceof Element)) break;
      for (const [sel, key] of specs) if (n.matches(sel)) return { node: n, key };
    }
    return null;
  }
  function blocked(path, win, sel) {
    for (const n of path) {
      if (n === win) return false;
      if (n instanceof Element && n.matches(sel)) return true;
    }
    return false;
  }

  function attach(host) {
    const root = host.shadowRoot;
    if (!root || root._dk) return;
    root._dk = true;
    const st = document.createElement('style');
    st.textContent = CSS;
    root.prepend(st);

    const track = (n) => {
      for (const [sel, key] of SPECS[host.id]) {
        if (!key || !n.querySelectorAll) continue;
        const hits = n instanceof Element && n.matches(sel) ? [n] : [...n.querySelectorAll(sel)];
        hits.forEach((h) => { h._dkKey = key; live.add(h); apply(h); });
      }
    };
    track(root);
    new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach(track))).observe(root, { childList: true, subtree: true });

    root.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return;
      const path = e.composedPath();
      const hit = windowIn(path, host);
      if (!hit) return;
      const { node } = hit;
      if (blocked(path, node, e.altKey ? ALT_LIVE : LIVE)) return;
      if (e.altKey) { e.preventDefault(); e.stopPropagation(); } // ⌥ press is ours, even on a button
      const x0 = e.clientX, y0 = e.clientY, o0 = off(node);
      let moving = false;
      const move = (ev) => {
        if (!moving) {
          if (Math.hypot(ev.clientX - x0, ev.clientY - y0) < SLOP) return;
          moving = true;
          node.classList.add('dk-drag');
          try { node.setPointerCapture(e.pointerId); } catch (_) {}
        }
        ev.preventDefault();
        ev.stopPropagation();
        setOff(node, o0.x + ev.clientX - x0, o0.y + ev.clientY - y0);
        clamp(node);
      };
      const up = (ev) => {
        window.removeEventListener('pointermove', move, true);
        window.removeEventListener('pointerup', up, true);
        window.removeEventListener('pointercancel', up, true);
        if (!moving) return;
        node.classList.remove('dk-drag');
        try { node.releasePointerCapture(e.pointerId); } catch (_) {}
        ev.stopPropagation();
        // The click that follows a drag is not a click (and if none comes, drop the trap).
        const eat = (c) => { c.stopPropagation(); c.preventDefault(); };
        window.addEventListener('click', eat, { capture: true, once: true });
        setTimeout(() => window.removeEventListener('click', eat, true), 0);
        if (node._dkKey) { saved[node._dkKey] = off(node); save(); }
      };
      window.addEventListener('pointermove', move, true);
      window.addEventListener('pointerup', up, true);
      window.addEventListener('pointercancel', up, true);
    }, true);

    // Double-click an empty part: back to where the extension puts it.
    root.addEventListener('dblclick', (e) => {
      const path = e.composedPath();
      const hit = windowIn(path, host);
      if (!hit || blocked(path, hit.node, LIVE)) return;
      setOff(hit.node, 0, 0);
      if (hit.node._dkKey) { delete saved[hit.node._dkKey]; save(); }
    }, true);
  }

  // The extension appends every shadow host straight to <html>.
  const scan = (n) => { if (n instanceof Element && SPECS[n.id] && n.shadowRoot) attach(n); };
  new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach(scan))).observe(document.documentElement, { childList: true });
  [...document.documentElement.children].forEach(scan);
  // After the extension has re-placed its windows for the new size.
  let rz = 0;
  addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => live.forEach((n) => { if (n.isConnected) clamp(n); else live.delete(n); }), 150); });
  load();

  return { attach, saved, reset() { Object.keys(saved).forEach((k) => delete saved[k]); save(); live.forEach((n) => setOff(n, 0, 0)); } };
})();
