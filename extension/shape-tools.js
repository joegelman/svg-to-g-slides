// Loaded after svg-editor.js — see manifest.json. Uses SB (slides-bridge.js),
// GEO (geo-ops.js), FONTKIT (fontkit.js), SVG2S_EDIT (svg-editor.js) and
// writeClipBundleLogged / isMac from content.js.
//
// Shape tools (1.3): one rail docked at the left edge of the slide canvas,
// in the same spot as the Edit Shape editor's rail, which takes its place
// while you edit points. It has
//   - Edit Shape             → opens the point editor (svg-editor.js)
//   - Group / Ungroup        → Slides' own ⌘⌥G / ⇧⌘⌥G (synthetic keys work,
//                              verified live Nov 19, 2026)
//   - Union, Subtract, Intersect, Exclude
//   - Outline stroke, Outline text
//   - Layers: the current slide's objects, top to bottom. Click to select,
//     drag to restack, double-click to rename, eye to hide while you work.
//
// Geometry comes from what Slides draws (every object is plain SVG under
// g#editor-<id>, in page units after the page CTM), so presets, lines,
// WordArt and our own shapes all work the same way. Results go back with
// the same delete + synthetic paste the editor uses on Done, into the
// stacking slot of the bottom-most original. Nothing here needs a Google
// API, a server or a new permission.
//
// Text outlines need the font's glyphs. Google Fonts families come from
// fonts.googleapis.com / fonts.gstatic.com (public, CORS-open). Fonts that
// aren't on Google Fonts (Arial, Verdana…) come from the computer itself
// through the Local Font Access API (Chrome asks once), with metric-matched
// stand-ins (Arimo, Tinos, Cousine, Carlito, Caladea) if that's declined.

console.log('[svg2slides] shape-tools.js loaded');

(() => {
  if (typeof SB === 'undefined' || typeof GEO === 'undefined') {
    console.warn('[svg2slides] shape tools: missing SB or GEO');
    return;
  }

  const ACCENT = '#0b57d0';
  const FONT = "'Google Sans', Roboto, Arial, sans-serif";
  const GM = {
    surface: '#f0f4f9', icon: '#444746', hover: 'rgba(68,71,70,.08)', selected: '#d3e3fd',
    tonal: '#c2e7ff', onTonal: '#004a77', tooltip: '#303030', onTooltip: '#f2f2f2', outline: '#c4c7c5',
    elev1: '0 1px 2px rgba(60,64,67,.3), 0 1px 3px 1px rgba(60,64,67,.15)',
    elev2: '0 1px 2px rgba(60,64,67,.3), 0 2px 6px 2px rgba(60,64,67,.15)',
  };
  const SVGNS = 'http://www.w3.org/2000/svg';
  const IS_MAC = /Mac|iPhone|iPad/.test(navigator.platform || '');
  const MOD = IS_MAC ? '⌘' : 'Ctrl+';
  const ALT = IS_MAC ? '⌥' : 'Alt+';
  const SHIFT = IS_MAC ? '⇧' : 'Shift+';
  const sleep = SB.sleep;

  // Slides enforces Trusted Types: DOM calls only, never innerHTML.
  function el(tag, attrs = {}, ...kids) {
    const e = document.createElement(tag);
    Object.entries(attrs).forEach(([k, v]) => { if (v != null) e.setAttribute(k, v); });
    kids.forEach((c) => e.append(c));
    return e;
  }
  function sv(tag, attrs = {}) {
    const e = document.createElementNS(SVGNS, tag);
    Object.entries(attrs).forEach(([k, v]) => { if (v != null) e.setAttribute(k, v); });
    return e;
  }
  const clone = (o) => JSON.parse(JSON.stringify(o));

  // ── Selection ───────────────────────────────────────────────────────────
  function topIdsOf(resolved) {
    if (!resolved) return [];
    const kids = new Set();
    resolved.forEach((e) => { if (e[0] === 2) (e[2] || []).forEach((k) => kids.add(k)); });
    return resolved.filter((e) => (e[0] === 2 || e[0] === 3) && !kids.has(e[1])).map((e) => e[1]);
  }
  function entryById(resolved, id) {
    return resolved.find((e) => (e[0] === 2 || e[0] === 3) && e[1] === id) || null;
  }
  // Bottom → top, by Slides' paint order.
  function zSort(ids, order) {
    return ids.slice().sort((a, b) => order.indexOf(a) - order.indexOf(b));
  }
  function childOrder(groupId) {
    const g = SB.elementFor(groupId);
    if (!g) return [];
    return [...g.querySelectorAll('g[id^="editor-"]')]
      .filter((c) => c.parentNode.closest('g[id^="editor-"]') === g && !/-bg$|-paragraph/.test(c.id))
      .map((c) => c.id.slice('editor-'.length));
  }

  // noStep: the key changes nothing Slides can undo (select all, copy
  // format). The one-step undo counts Slides' own undo steps and never
  // presses undo more times than that, so the count has to be exact.
  function keyCombo(key, code, keyCode, mods, noStep) {
    const tb = SB.textbox();
    if (!tb) return false;
    const o = Object.assign({ key, code, keyCode, which: keyCode, bubbles: true, cancelable: true }, mods);
    tb.dispatchEvent(new KeyboardEvent('keydown', o));
    tb.dispatchEvent(new KeyboardEvent('keyup', o));
    if (key !== 'Tab' && key !== 'Escape' && !noStep) SB.tick(); // Tab only moves the selection
    return true;
  }
  const PRIMARY = IS_MAC ? { metaKey: true } : { ctrlKey: true };

  // Selecting an object from script: a synthetic click on a visible part of
  // it is fastest (Slides hit-tests untrusted mouse events normally). If
  // nothing of it is visible, Tab steps through the slide's objects in
  // stacking order until it is the selection (verified live).
  function visiblePoint(id) {
    const g = SB.elementFor(id);
    if (!g) return null;
    const r = g.getBoundingClientRect();
    const vis = SB.visibleWorkspaceRect();
    const inside = (x, y) => x > vis.left + 2 && x < vis.right - 2 && y > vis.top + 2 && y < vis.bottom - 2;
    // Fast: the middle of each drawn part (a word of text, a path).
    for (const part of [...g.querySelectorAll('text, path, image')].slice(0, 24)) {
      const pr = part.getBoundingClientRect();
      if (pr.width < 1 && pr.height < 1) continue;
      const x = pr.left + pr.width / 2, y = pr.top + pr.height / 2;
      if (!inside(x, y)) continue;
      const t = document.elementFromPoint(x, y);
      if (t && g.contains(t)) return { x, y, t };
    }
    for (let n = 3; n <= 12; n += 3) {
      for (let gy = 1; gy < n; gy++) {
        for (let gx = 1; gx < n; gx++) {
          const x = r.left + (r.width * gx) / n, y = r.top + (r.height * gy) / n;
          if (x < vis.left + 2 || x > vis.right - 2 || y < vis.top + 2 || y > vis.bottom - 2) continue;
          const t = document.elementFromPoint(x, y);
          if (t && g.contains(t)) return { x, y, t };
        }
      }
    }
    return null;
  }
  function clickAt(p, shift) {
    const o = { bubbles: true, cancelable: true, composed: true, clientX: p.x, clientY: p.y, button: 0, buttons: 1, shiftKey: !!shift, view: window, detail: 1 };
    p.t.dispatchEvent(new PointerEvent('pointerdown', o));
    p.t.dispatchEvent(new MouseEvent('mousedown', o));
    o.buttons = 0;
    p.t.dispatchEvent(new PointerEvent('pointerup', o));
    p.t.dispatchEvent(new MouseEvent('mouseup', o));
    p.t.dispatchEvent(new MouseEvent('click', o));
  }
  const sameSet = (a, b) => a.length === b.length && a.every((x) => b.includes(x));
  // Unpacked (developer) copies only: a short log of what the tools did,
  // readable from the page (documentElement's data-svg2s-dbg), the version
  // on data-svg2s-version, and a way to reload the extension from the page
  // (dispatch "svg2slides-dev-reload" on document). None of it runs in a
  // store install.
  const DEV = (() => { try { return !chrome.runtime.getManifest().update_url; } catch { return false; } })();
  const dbgLog = [];
  function dbg(...a) {
    if (!DEV) return;
    dbgLog.push(Math.round(performance.now()) + ' ' + a.map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).join(' '));
    if (dbgLog.length > 120) dbgLog.shift();
    document.documentElement.dataset.svg2sDbg = JSON.stringify(dbgLog);
  }
  if (DEV) {
    try { document.documentElement.dataset.svg2sVersion = chrome.runtime.getManifest().version; } catch { /* context gone */ }
    document.addEventListener('svg2slides-dev-reload', () => { try { chrome.runtime.sendMessage({ dev: 'reload' }); } catch { /* context gone */ } });
  }
  // A click on a text box's text selects it and puts the cursor in it in
  // one go; a copy then carries no objects, so the selection reads as
  // empty and a shift-click row in Layers would start from nothing. One
  // Escape leaves the text and keeps the box selected (checked live).
  async function outOfText() {
    if (SB.readSelection()) return true;
    SB.pressKey('Escape');
    await sleep(70);
    return !!SB.readSelection();
  }

  // An object inside a group (or groups): Slides selects the outermost
  // group on the first click and one level further in on each click after,
  // so click where it shows until it alone is selected (checked live).
  async function deepSelect(id, add, at) {
    const now = () => topIdsOf(SB.readSelection());
    if (!add && sameSet(now(), [id])) return true;
    const p = at || visiblePoint(id);
    if (!p) return false;
    const depth = ancestorsOf(id).length;
    if (add) {
      clickAt(p, true);
      await sleep(60);
      await outOfText();
      return now().includes(id);
    }
    // Start from nothing selected, so the clicks count from the outside.
    SB.focusTextbox();
    SB.pressKey('Escape'); await sleep(30);
    SB.pressKey('Escape'); await sleep(30);
    for (let i = 0; i <= depth + 1; i++) {
      clickAt(p, false);
      await sleep(70);
      if (sameSet(now(), [id])) break;
    }
    if (!sameSet(now(), [id])) await outOfText();
    if (!renaming) SB.focusTextbox();
    return sameSet(now(), [id]);
  }
  async function selectIds(ids) {
    if (!ids.length) return false;
    const want = ids.slice();
    const now = () => topIdsOf(SB.readSelection());
    await outOfText();
    const cur = now();
    if (sameSet(cur, want)) return true;
    const inner = want.filter((id) => ancestorsOf(id).length);
    if (inner.length) {
      // Inside groups: the first one fresh, the rest added.
      const first = want.length === 1 || !cur.length ? want[0] : null;
      if (first && !(await deepSelect(first, false))) return false;
      for (const id of want) if (id !== first && !now().includes(id)) await deepSelect(id, true);
      return sameSet(now(), want);
    }
    // A click on an object that is already selected puts a text cursor in
    // it (every Slides shape takes text), so never click a selected one:
    // keep what's already right and shift-click only what's missing.
    const wantSet = new Set(want);
    const extra = cur.some((id) => !wantSet.has(id));
    let rest;
    if (!extra && cur.length) {
      rest = want.filter((id) => !cur.includes(id));
    } else {
      // Start fresh from an object that isn't selected yet; if every one
      // of them is, clear the selection first.
      let first = want.find((id) => !cur.includes(id));
      if (!first) {
        SB.focusTextbox();
        SB.pressKey('Escape'); await sleep(40); // out of text, if in it
        SB.pressKey('Escape'); await sleep(40); // nothing selected
        first = want[0];
      }
      const p = visiblePoint(first);
      if (p) { clickAt(p, false); await sleep(60); await outOfText(); }
      if (!sameSet(now(), [first])) {
        // Nothing of it to click: Tab through the slide's objects, out of
        // sight under the frozen copy.
        const found = await frozenWhile(null, async () => {
          SB.focusTextbox();
          const n = SB.topLevelOrder().length + 2;
          // Leave text editing / group drill-in first, or Tab would type a tab.
          SB.pressKey('Escape'); await sleep(40);
          SB.pressKey('Escape'); await sleep(40);
          for (let i = 0; i < n && !sameSet(now(), [first]); i++) {
            keyCombo('Tab', 'Tab', 9, {});
            await sleep(45);
          }
          return sameSet(now(), [first]);
        });
        if (!found) return false;
      }
      rest = want.filter((id) => id !== first);
    }
    // The rest: shift-click where they show.
    for (const id of rest) {
      const q = visiblePoint(id);
      if (!q) continue;
      clickAt(q, true);
      await sleep(60);
      await outOfText();
    }
    if (!renaming) SB.focusTextbox();
    return sameSet(now(), want);
  }

  // ── Geometry from the rendering ─────────────────────────────────────────
  function pageInv() {
    const c = SB.pageCTM();
    return c ? SB.matInv(c) : null;
  }
  function toPage(node, inv) {
    const c = node.getScreenCTM();
    return c ? SB.matMul(inv, [c.a, c.b, c.c, c.d, c.e, c.f]) : null;
  }
  // parseRenderedD segments → node model, mapped through M.
  function segsToSubs(segs, M) {
    const ap = (x, y) => SB.apply(M, x, y);
    return segs.map((sp) => {
      const s = { closed: false, nodes: [] };
      for (const seg of sp) {
        if (seg[0] === 'M') { const p = ap(seg[1], seg[2]); s.nodes.push({ x: p.x, y: p.y, in: null, out: null }); }
        else if (seg[0] === 'L') { const p = ap(seg[1], seg[2]); s.nodes.push({ x: p.x, y: p.y, in: null, out: null }); }
        else if (seg[0] === 'C') {
          const c1 = ap(seg[1], seg[2]), c2 = ap(seg[3], seg[4]), p = ap(seg[5], seg[6]);
          if (s.nodes.length) s.nodes[s.nodes.length - 1].out = c1;
          s.nodes.push({ x: p.x, y: p.y, in: c2, out: null });
        } else if (seg[0] === 'Z') {
          s.closed = true;
          const n = s.nodes;
          if (n.length > 1 && Math.abs(n[0].x - n[n.length - 1].x) < 0.5 && Math.abs(n[0].y - n[n.length - 1].y) < 0.5) {
            const last = n.pop();
            n[0].in = last.in;
          }
        }
      }
      return s;
    }).filter((s) => s.nodes.length > 1);
  }

  let _ctx = null;
  function hex(c) {
    if (!c || c === 'none' || /^url\(/.test(c)) return null;
    if (/^#[0-9a-f]{6}$/i.test(c)) return c.toLowerCase();
    if (!_ctx) _ctx = document.createElement('canvas').getContext('2d');
    _ctx.fillStyle = '#000';
    _ctx.fillStyle = c;
    const v = _ctx.fillStyle;
    return /^#[0-9a-f]{6}$/i.test(v) ? v.toLowerCase() : null;
  }

  const SELECTION_BLUE = /^#8ab4f8$/i;
  // Every drawable path of one object, in page units, with its paint.
  // Text glyphs and hit areas are left out.
  function objectPaths(id, inv) {
    const g = SB.elementFor(id);
    if (!g) return null;
    if (g.querySelector('image, foreignObject, video, canvas')) return null;
    const out = [];
    for (const p of g.querySelectorAll('path')) {
      if (p.closest('[class*="text"], g[id*="-paragraph"]')) continue;
      const cs = getComputedStyle(p);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const op = parseFloat(cs.opacity);
      const fill = hex(cs.fill), stroke = hex(cs.stroke);
      const sw = parseFloat(cs.strokeWidth) || 0;
      const hasFill = !!fill && parseFloat(cs.fillOpacity) !== 0 && op !== 0;
      const hasStroke = !!stroke && !SELECTION_BLUE.test(stroke) && parseFloat(cs.strokeOpacity) !== 0 && op !== 0 && sw > 0;
      if (!hasFill && !hasStroke) continue;
      const segs = SB.parseRenderedD(p.getAttribute('d'));
      const M = segs && toPage(p, inv);
      if (!M) return null;
      const scale = Math.sqrt(Math.abs(M[0] * M[3] - M[1] * M[2])) || 1;
      const dash = cs.strokeDasharray && cs.strokeDasharray !== 'none'
        ? cs.strokeDasharray.split(/[ ,]+/).map(parseFloat).filter((v) => v >= 0).map((v) => v * scale) : null;
      out.push({
        el: p, subs: segsToSubs(segs, M), fill, stroke, hasFill, hasStroke,
        sw: sw * scale, cap: cs.strokeLinecap || 'butt', join: cs.strokeLinejoin || 'miter',
        miter: parseFloat(cs.strokeMiterlimit) || 4, dash: dash && dash.some((v) => v > 0) ? dash : null,
        dashOffset: (parseFloat(cs.strokeDashoffset) || 0) * scale,
        fillRule: cs.fillRule === 'evenodd' ? 'evenodd' : 'nonzero',
      });
    }
    return out;
  }

  // includeHidden: the editor hides the objects it is editing, text and all.
  function textElements(id, includeHidden) {
    const g = SB.elementFor(id);
    if (!g) return [];
    return [...g.querySelectorAll('text')].filter((t) => (t.textContent || '').trim() && (includeHidden || getComputedStyle(t).visibility !== 'hidden'));
  }
  const hasRenderedText = (id, includeHidden) => textElements(id, includeHidden).length > 0;

  function strokeOf(p) {
    return GEO.outlineStroke(p.subs, p.sw, {
      cap: p.cap, join: p.join === 'arcs' || p.join === 'miter-clip' ? 'miter' : p.join,
      miterLimit: p.miter, dashes: p.dash, dashOffset: p.dashOffset,
    }).subs;
  }

  // ── Fonts → glyph outlines ──────────────────────────────────────────────
  // Families Google Fonts doesn't serve, and their metric-compatible
  // stand-ins (same widths, so line breaks and layout hold).
  const SYSTEM = {
    'arial': 'Arimo', 'helvetica': 'Arimo', 'helvetica neue': 'Arimo', 'arial black': null,
    'times new roman': 'Tinos', 'times': 'Tinos', 'courier new': 'Cousine', 'courier': 'Cousine',
    'calibri': 'Carlito', 'cambria': 'Caladea', 'georgia': 'Gelasio', 'verdana': null, 'tahoma': null,
    'trebuchet ms': null, 'comic sans ms': null, 'impact': null, 'garamond': 'EB Garamond',
    'palatino': null, 'palatino linotype': null, 'century gothic': null, 'segoe ui': null,
  };
  const fontCache = new Map();
  const notes = new Set();

  function parseFaces(css) {
    const faces = [];
    const re = /@font-face\s*{([^}]*)}/g;
    let m;
    while ((m = re.exec(css))) {
      const body = m[1];
      const url = (body.match(/url\((['"]?)(https:[^)'"]+)\1\)/) || [])[2];
      if (!url) continue;
      const ranges = [];
      const ur = (body.match(/unicode-range:\s*([^;]+)/) || [])[1];
      if (ur) {
        ur.split(',').forEach((part) => {
          const s = part.trim().replace(/^U\+/i, '');
          if (s.includes('-')) { const [a, b] = s.split('-'); ranges.push([parseInt(a, 16), parseInt(b, 16)]); }
          else if (s.includes('?')) ranges.push([parseInt(s.replace(/\?/g, '0'), 16), parseInt(s.replace(/\?/g, 'F'), 16)]);
          else { const v = parseInt(s, 16); ranges.push([v, v]); }
        });
      }
      // What the face really is, so a bold or italic the family lacks can be drawn the way Chrome draws it.
      const fw = (body.match(/font-weight:\s*([^;]+)/) || [])[1];
      const wts = fw ? fw.trim().split(/\s+/).map((v) => (v === 'bold' ? 700 : v === 'normal' ? 400 : parseInt(v, 10))).filter((v) => v > 0) : [400];
      const fs = ((body.match(/font-style:\s*([^;]+)/) || [])[1] || 'normal').trim();
      faces.push({ url, ranges: ranges.length ? ranges : [[0, 0x10ffff]], font: null,
        wMin: Math.min(...(wts.length ? wts : [400])), wMax: Math.max(...(wts.length ? wts : [400])), italic: /italic|oblique/.test(fs) });
    }
    return faces;
  }

  async function googleFaces(family, weight, italic) {
    const fam = family.trim().replace(/\s+/g, '+');
    const tries = [
      `https://fonts.googleapis.com/css2?family=${fam}:ital,wght@${italic ? 1 : 0},${weight}`,
      `https://fonts.googleapis.com/css2?family=${fam}:wght@${weight}`,
      `https://fonts.googleapis.com/css2?family=${fam}`,
    ];
    for (const url of tries) {
      try {
        const r = await fetch(url, { credentials: 'omit' });
        if (!r.ok) continue;
        const faces = parseFaces(await r.text());
        if (faces.length) return faces;
      } catch (err) {
        console.warn('[svg2slides] Google Fonts request failed', err);
        return null;
      }
    }
    return null;
  }

  const WEIGHT_WORDS = [[100, /thin|hairline/], [200, /extra ?light|ultra ?light/], [300, /light/], [500, /medium/],
    [600, /semi ?bold|demi ?bold/], [800, /extra ?bold|ultra ?bold/], [900, /black|heavy/], [700, /bold/]];
  function styleWeight(style) {
    const s = (style || '').toLowerCase();
    for (const [w, re] of WEIGHT_WORDS) if (re.test(s)) return w;
    return 400;
  }

  async function localFaces(family, weight, italic) {
    if (typeof window.queryLocalFonts !== 'function') return null;
    try {
      const all = await window.queryLocalFonts();
      const fam = family.toLowerCase();
      const cands = all.filter((f) => (f.family || '').toLowerCase() === fam);
      if (!cands.length) return null;
      const score = (f) => {
        const st = (f.style || '').toLowerCase();
        const it = /italic|oblique/.test(st);
        return Math.abs(styleWeight(st) - weight) + (it === italic ? 0 : 1000);
      };
      cands.sort((a, b) => score(a) - score(b));
      const pick = cands[0];
      const bytes = new Uint8Array(await (await pick.blob()).arrayBuffer());
      let font = FONTKIT.create(bytes);
      if (font && font.fonts) font = font.fonts.find((f) => f.postscriptName === pick.postscriptName) || font.fonts[0];
      const pw = styleWeight(pick.style);
      return [{ url: 'local:' + pick.postscriptName, ranges: [[0, 0x10ffff]], font, wMin: pw, wMax: pw, italic: /italic|oblique/i.test(pick.style || '') }];
    } catch (err) {
      console.warn('[svg2slides] local font access unavailable', err);
      return null;
    }
  }

  // Resolve family → list of faces (each with unicode ranges), cached.
  function facesFor(family, weight, italic) {
    const key = family.toLowerCase() + '|' + weight + '|' + (italic ? 'i' : 'n');
    if (!fontCache.has(key)) {
      fontCache.set(key, (async () => {
        const lc = family.toLowerCase();
        const isSystem = Object.prototype.hasOwnProperty.call(SYSTEM, lc);
        let faces = null;
        if (!isSystem) faces = await googleFaces(family, weight, italic);
        if (!faces) faces = await localFaces(family, weight, italic);
        if (!faces && isSystem && SYSTEM[lc]) {
          faces = await googleFaces(SYSTEM[lc], weight, italic);
          if (faces) notes.add(`${family} isn't downloadable, so its outlines use ${SYSTEM[lc]} (same letter widths)`);
        }
        if (!faces && !isSystem) faces = await localFaces(family, weight, italic);
        if (!faces) throw userError(`Couldn't get the ${family} font. Allow font access when Chrome asks, or use a Google font.`);
        return faces;
      })());
      fontCache.get(key).catch(() => fontCache.delete(key));
    }
    return fontCache.get(key);
  }

  // The B button asks for weight 700 whether or not the family has a bold.
  // When it hasn't, Chrome fattens the regular letters itself; the same for
  // italic, which it slants. Outlines have to match what is on the slide, so
  // do what Chrome does (Skia): bold grows the outline by 1/32 of the font
  // size at 36 px and up, 1/24 at 9 px and down, and in between by size;
  // italic leans the letters by a quarter.
  function synthFor(face, weight, italic) {
    const has = face.wMax === undefined ? weight : face.wMax;
    return { bold: weight >= 600 && has < 600, italic: !!italic && face.italic === false };
  }
  // What Chrome really drew the text with: the faces the page has loaded
  // for that family (Slides registers its fonts as "docs-<Family>", one
  // FontFace per weight and style it has). CSS picks the nearest weight; if
  // that is under 600 and 600 or more was asked for, the bold on the slide
  // is Chrome's own fattening of that face, whatever Google Fonts could
  // serve at 700. Null for system fonts (nothing registered).
  function pageFace(cssFamily, weight, italic) {
    const fam = firstFamily(cssFamily).toLowerCase();
    let faces = [];
    try { faces = [...document.fonts].filter((f) => String(f.family).replace(/["']/g, '').toLowerCase() === fam && f.status === 'loaded'); } catch { faces = []; }
    if (!faces.length) return null;
    const num = (v) => (v === 'bold' ? 700 : v === 'normal' ? 400 : parseInt(v, 10) || 400);
    const all = faces.map((f) => { const p = String(f.weight || '400').trim().split(/\s+/).map(num); return { lo: Math.min(...p), hi: Math.max(...p), italic: /italic|oblique/.test(f.style || '') }; });
    const styled = all.filter((f) => f.italic === !!italic);
    const pool = styled.length ? styled : all;
    const inside = pool.find((f) => weight >= f.lo && weight <= f.hi);
    let pick = inside;
    if (!pick) {
      const above = pool.filter((f) => f.lo > weight).sort((a, b) => a.lo - b.lo), below = pool.filter((f) => f.hi < weight).sort((a, b) => b.hi - a.hi);
      pick = weight > 500 ? (above[0] || below[0]) : weight < 400 ? (below[0] || above[0]) : (weight === 400 ? (pool.find((f) => f.lo <= 500 && f.hi >= 500) || below[0] || above[0]) : (pool.find((f) => f.lo <= 400 && f.hi >= 400) || below[0] || above[0]));
    }
    if (!pick) return null;
    const used = Math.min(pick.hi, Math.max(pick.lo, weight));
    return { used, italic: pick.italic, bold: weight >= 600 && pick.hi < 600, slant: !!italic && !pick.italic };
  }
  function fakeBoldEm(sizePx) {
    const k = sizePx <= 9 ? 1 / 24 : sizePx >= 36 ? 1 / 32 : 1 / 24 + (1 / 32 - 1 / 24) * (sizePx - 9) / 27;
    return k / 2;                       // outward growth, as a share of the em
  }
  const boldCache = new WeakMap();      // font → Map(glyph id | growth → subs in font units)
  function glyphSubs(font, glyph, growEm) {
    const base = () => GEO.glyphToSubs(glyph.path.commands, [1, 0, 0, 1, 0, 0]);
    if (!growEm) return base();
    let m = boldCache.get(font);
    if (!m) boldCache.set(font, (m = new Map()));
    const key = glyph.id + '|' + Math.round(growEm * 1e5);
    if (!m.has(key)) {
      let subs = base();
      try {
        // Chrome's fake bold (Skia's embolden) grows the outline with miter
        // joins, limit 4: a bold Anton keeps square corners. Round joins here
        // rounded every corner of outlined fake-bold text (seen Dec 2026).
        const r = GEO.offsetSubs(GEO.unionAll(subs), growEm * font.unitsPerEm, { join: 'miter', miterLimit: 4 });
        if (r && !r.empty && r.subs.length) subs = r.subs;
      } catch (err) { console.warn('[svg2slides] synthetic bold failed', err); }
      m.set(key, subs);
    }
    return m.get(key);
  }
  const mapSubs = (subs, m) => subs.map((sp) => ({ closed: sp.closed, nodes: sp.nodes.map((n) => {
    const ap = (q) => (q ? { x: m[0] * q.x + m[2] * q.y + m[4], y: m[1] * q.x + m[3] * q.y + m[5] } : null);
    const p = ap(n);
    return { x: p.x, y: p.y, in: ap(n.in), out: ap(n.out) };
  }) }));

  async function glyphFor(faces, cp) {
    for (const f of faces) {
      if (!f.ranges.some(([a, b]) => cp >= a && cp <= b)) continue;
      if (!f.font) {
        const r = await fetch(f.url, { credentials: 'omit' });
        if (!r.ok) continue;
        f.font = FONTKIT.create(new Uint8Array(await r.arrayBuffer()));
      }
      if (f.font.hasGlyphForCodePoint && !f.font.hasGlyphForCodePoint(cp)) continue;
      return { font: f.font, glyph: f.font.glyphForCodePoint(cp), face: f };
    }
    return null;
  }

  function firstFamily(ff) {
    return (ff || '').split(',')[0].trim().replace(/^["']|["']$/g, '') || 'Arial';
  }
  // Slides loads its Google fonts under its own names: "docs-Nunito",
  // "docs-Amatic SC" (seen live, Nov 19 2026). Some menus also fold the
  // weight into the name ("Roboto Light"). Back to Google Fonts terms.
  const WEIGHT_SUFFIX = [[/\s+(Thin|Hairline)$/i, 100], [/\s+(ExtraLight|Extra Light|UltraLight)$/i, 200], [/\s+Light$/i, 300],
    [/\s+Medium$/i, 500], [/\s+(SemiBold|Semi Bold|DemiBold)$/i, 600], [/\s+(ExtraBold|Extra Bold|UltraBold)$/i, 800],
    [/\s+(Black|Heavy)$/i, 900], [/\s+Bold$/i, 700]];
  function fontRequest(familyCss, weight) {
    let family = firstFamily(familyCss).replace(/^docs-/i, '').trim();
    let w = weight;
    for (const [re, ww] of WEIGHT_SUFFIX) {
      if (re.test(family)) { family = family.replace(re, ''); if (w === 400) w = ww; break; }
    }
    return { family, weight: w };
  }

  // Outline every rendered text run of one object. Returns
  // [{ fill, subs }] grouped by color, in page units.
  async function textOutlines(id, inv, includeHidden) {
    const byFill = new Map();
    for (const t of textElements(id, includeHidden)) {
      const cs = getComputedStyle(t);
      const { family, weight } = fontRequest(cs.fontFamily, parseInt(cs.fontWeight, 10) || 400);
      const italic = /italic|oblique/.test(cs.fontStyle);
      const size = parseFloat(cs.fontSize) || 16;
      const fill = hex(cs.fill) || '#000000';
      const Mt = toPage(t, inv);
      if (!Mt) continue;
      const pf = pageFace(cs.fontFamily, parseInt(cs.fontWeight, 10) || 400, italic);
      // Ask for the face Chrome used, not the one that was asked of it.
      const faces = await facesFor(family, pf && pf.bold ? pf.used : weight, pf ? pf.italic : italic);
      const str = t.textContent;
      const n = t.getNumberOfChars();
      for (let i = 0; i < n && i < str.length; i++) {
        const cp = str.codePointAt(i);
        if (cp > 0xffff) i++; // the low surrogate has no position of its own
        if (/\s/.test(String.fromCodePoint(cp))) continue;
        let pos;
        try { pos = t.getStartPositionOfChar(cp > 0xffff ? i - 1 : i); } catch { continue; }
        const g = await glyphFor(faces, cp);
        if (!g || !g.glyph || !g.glyph.path) continue;
        const s = size / g.font.unitsPerEm;
        const syn = pf ? { bold: pf.bold, italic: pf.slant } : synthFor(g.face, weight, italic);
        const m = SB.matMul(Mt, [s, 0, syn.italic ? 0.25 * s : 0, -s, pos.x, pos.y]);
        const subs = mapSubs(glyphSubs(g.font, g.glyph, syn.bold ? fakeBoldEm(size) : 0), m);
        if (!subs.length) continue;
        if (!byFill.has(fill)) byFill.set(fill, []);
        byFill.get(fill).push(...subs);
      }
    }
    return [...byFill].map(([fill, subs]) => ({ fill, subs: GEO.unionAll(subs) }));
  }

  // True when `id` sits in a group on the slide that the copied selection
  // doesn't include (the user drilled into a group and picked a child).
  function pickedFromGroup(resolved, id) {
    const g = SB.elementFor(id);
    const page = SB.currentPageGroup();
    const parent = g && g.parentNode && g.parentNode.closest ? g.parentNode.closest('g[id^="editor-"]') : null;
    if (!parent || parent === page) return false;
    return !entryById(resolved, parent.id.slice('editor-'.length));
  }

  // ── Payload building ────────────────────────────────────────────────────
  // subs in page units → type 1 custom shape at the top level (or under a
  // parent whose page transform inverse is `parentInv`).
  function shapeEntry(subs, paint, parentInv) {
    const s = clone(subs).filter((sp) => sp.nodes.length > 1);
    if (!s.length) return null;
    const norm = SB.normalizeSubs(s);
    const { meta, coords } = SB.encodePath(s);
    const props = [8, norm.w, 9, norm.h, 12, [[1, 1, meta, coords, [], 0]],
      14, paint.fill ? 1 : 0, 15, paint.fill || '#eeeeee'];
    if (paint.stroke && paint.sw > 0) props.push(18, 1, 19, paint.stroke, 22, Math.max(1, Math.round(paint.sw)), SB.JOIN_KEY, SB.JOINS.miter);
    else props.push(18, 0, 23, 0);
    const T = SB.matMul(parentInv || [1, 0, 0, 1, 0, 0], [1, 0, 0, 1, Math.round(norm.dx), Math.round(norm.dy)]);
    return [3, SB.newId(), 1, T, props];
  }
  const areaOfEntry = (e) => (SB.getProp(e[4], 8) || 0) * (SB.getProp(e[4], 9) || 0);

  // Replace shape entries in a copied selection: fn(entry) → { shapes,
  // keepText } or null (leave as is). Several shapes become a group; groups
  // in the selection keep their place; text follows the largest new shape
  // unless dropped. Mirrors SB.convertSelection.
  async function rebuild(resolved, fn) {
    const replaced = new Map();
    const srcOf = {};
    for (const e of resolved) {
      if (e[0] !== 3) continue;
      const parentToPage = SB.matMul(SB.localToPage(resolved, e), SB.matInv(e[3]) || [1, 0, 0, 1, 0, 0]);
      const parentInv = SB.matInv(parentToPage) || [1, 0, 0, 1, 0, 0];
      const r = await fn(e, parentInv);
      if (!r || !r.shapes.length) continue;
      const shapes = r.shapes;
      const carrier = shapes.reduce((a, b) => (areaOfEntry(b) > areaOfEntry(a) ? b : a))[1];
      const group = shapes.length > 1 ? [2, SB.newId(), shapes.map((s) => s[1]), [1, 0, 0, 1, 0, 0]] : null;
      shapes.forEach((s) => { srcOf[s[1]] = e[1]; });
      if (group) srcOf[group[1]] = e[1];
      replaced.set(e[1], { id: group ? group[1] : shapes[0][1], carrier, shapes, group, keepText: !!r.keepText });
    }
    if (!replaced.size) return null;
    const out = [];
    for (const e of resolved) {
      const r = typeof e[1] === 'string' ? replaced.get(e[1]) : null;
      if (e[0] === 3 && r) {
        out.push(...r.shapes);
        if (r.group) out.push(r.group);
      } else if (e[0] === 2) {
        const c = clone(e);
        c[2] = (c[2] || []).map((id) => (replaced.has(id) ? replaced.get(id).id : id));
        out.push(c);
      } else if (r) {
        if (!r.keepText && (e[0] === 15 || e[0] === 17)) continue;
        const c = clone(e);
        c[1] = r.carrier;
        out.push(c);
      } else {
        out.push(e);
      }
    }
    return { resolved: out, srcOf };
  }

  // ── Replace on the slide ────────────────────────────────────────────────
  // Same mechanism as the editor's Done: copy the result to the OS clipboard
  // while still inside the click (fallback), delete the selection, paste the
  // result, then put each unit back in its original stacking slot.
  // ── Freeze the canvas while we work ────────────────────────────────────
  // A replace is delete, paste and Arrange presses, which Slides draws one
  // by one. A still copy of the slide sits over the canvas meanwhile (with
  // moved objects already in their new place), so the slide changes once.
  // Light DOM, ids stripped; below our toolbar.
  let frozen = null;
  // Pictures in the copy have to load before it can be shown; shown at once
  // they're blank for a frame or two, and the slide flickers (seen on
  // aligning photos). The copy goes in hidden, and shows when its pictures
  // have loaded (they're in the browser's cache: a few ms; at most 250).
  function freeze(moves) {
    if (frozen) { frozen.n++; return frozen.ready; }
    const page = SB.currentPageGroup();
    const svg = page && page.ownerSVGElement;
    if (!svg) return Promise.resolve();
    const moving = !!(moves && moves.size);
    // The slide, and Slides' selection layer over it (a sibling SVG in
    // #workspace) unless objects are about to move out from under it.
    const r0 = svg.getBoundingClientRect();
    const sources = [svg];
    if (!moving) {
      const ws = document.getElementById('workspace');
      (ws ? [...ws.querySelectorAll(':scope > svg')] : []).forEach((o) => {
        const ro = o.getBoundingClientRect();
        if (o !== svg && Math.abs(ro.width - r0.width) < 2 && Math.abs(ro.height - r0.height) < 2) sources.push(o);
      });
    }
    const clones = sources.map((src) => {
      const r = src.getBoundingClientRect();
      const clone = src.cloneNode(true);
      if (moving && src === svg) {
        clone.querySelectorAll('g[id^="editor-"]').forEach((g) => {
          const d = moves.get(g.id.slice('editor-'.length));
          if (d) g.setAttribute('transform', `translate(${d.x} ${d.y}) ` + (g.getAttribute('transform') || ''));
        });
      }
      clone.querySelectorAll('[id]').forEach((n) => {
        if (!n.id.startsWith('editor-')) return;
        const own = n.id.slice('editor-'.length);
        if ([...hidden.keys()].some((h) => own === h || own.startsWith(h + '-'))) n.style.setProperty('visibility', 'hidden', 'important');
        n.removeAttribute('id');
      });
      clone.removeAttribute('id');
      clone.style.cssText = `position:absolute;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;margin:0;`;
      return clone;
    });
    const v = SB.visibleWorkspaceRect();
    let bg = '#f9fbfd';
    for (let n = document.getElementById('workspace-container'); n && n.nodeType === 1; n = n.parentElement) {
      const c = getComputedStyle(n).backgroundColor;
      if (c && c !== 'transparent' && !/rgba\(.*,\s*0\)$/.test(c)) { bg = c; break; }
    }
    const layer = document.createElement('div');
    layer.id = 'svg2slides-freeze';
    layer.style.cssText = `position:fixed;inset:0;z-index:2;pointer-events:none;background:${bg};` +
      `clip-path:inset(${v.top}px ${Math.max(0, innerWidth - v.right)}px ${Math.max(0, innerHeight - v.bottom)}px ${v.left}px);`;
    layer.append(...clones);
    // Slides gives its hit areas pointer-events of their own, and a copy of
    // one would swallow our clicks on the real slide underneath: every
    // select then fell back to Tabbing through the slide's objects (slow),
    // and objects inside groups, which Tab can't reach, could not be
    // selected at all.
    const through = document.createElement('style');
    through.textContent = '#svg2slides-freeze, #svg2slides-freeze * { pointer-events: none !important; }';
    layer.append(through);
    const pics = [...layer.querySelectorAll('image')];
    if (pics.length) layer.style.visibility = 'hidden';
    document.documentElement.insertBefore(layer, host || null);
    const f = { layer, bar: null, n: 1, ready: null };
    frozen = f;
    f.ready = (async () => {
      if (pics.length) {
        await Promise.race([
          Promise.all(pics.map((im) => new Promise((res) => {
            im.addEventListener('load', res, { once: true });
            im.addEventListener('error', res, { once: true });
          }))),
          sleep(250),
        ]);
        await new Promise((r) => requestAnimationFrame(r));
        layer.style.visibility = '';
      }
      if (frozen === f) f.bar = freezeToolbar();
    })();
    return f.ready;
  }
  async function thaw() {
    if (!frozen || --frozen.n > 0) return;
    const f = frozen;
    frozen = null;
    // Let Slides draw the final state first.
    await sleep(60);
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    // Pictures Slides has just redrawn: wait for them too, so the copy
    // doesn't come off over a blank one.
    const page = SB.currentPageGroup();
    const pics = page ? [...page.querySelectorAll('image')] : [];
    if (pics.length) {
      await Promise.race([Promise.all(pics.map((im) => {
        const url = im.getAttribute('href') || im.getAttribute('xlink:href');
        if (!url) return null;
        const pre = new Image();
        pre.src = url;
        return pre.decode().catch(() => null);
      })), sleep(250)]);
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    }
    f.layer.remove();
    if (f.bar) f.bar.remove();
  }
  // Slides' toolbar swaps its buttons with every selection change (shape,
  // nothing, shape again during a replace). A still copy of it sits on top
  // meanwhile. The copy goes inside #docs-toolbar-wrapper, after the real
  // buttons, so Slides' own CSS styles it and lookups by id still find the
  // real ones first.
  function freezeToolbar() {
    const wrap = document.getElementById('docs-toolbar-wrapper');
    if (!wrap || !wrap.offsetWidth) return null;
    let bg = '';
    for (let n = wrap; n && n.nodeType === 1; n = n.parentElement) {
      const c = getComputedStyle(n).backgroundColor;
      if (c && c !== 'transparent' && !/rgba\(.*,\s*0\)$/.test(c)) { bg = c; break; }
    }
    const cover = document.createElement('div');
    cover.className = 'svg2slides-bar-freeze';
    cover.setAttribute('aria-hidden', 'true');
    cover.style.cssText = `position:absolute;left:0;top:0;width:${wrap.offsetWidth}px;height:${wrap.offsetHeight}px;z-index:10;pointer-events:none;background:${bg || '#f9fbfd'};overflow:hidden;`;
    [...wrap.children].forEach((c) => {
      if (!c.offsetWidth || c.classList.contains('svg2slides-bar-freeze')) return;
      const k = c.cloneNode(true);
      k.style.position = 'absolute';
      k.style.left = c.offsetLeft + 'px';
      k.style.top = c.offsetTop + 'px';
      k.style.width = c.offsetWidth + 'px';
      k.style.height = c.offsetHeight + 'px';
      k.style.margin = '0';
      cover.append(k);
    });
    wrap.append(cover);
    return cover;
  }
  async function frozenWhile(moves, fn) {
    await freeze(moves);
    try { return await fn(); } finally { await thaw(); }
  }

  async function replaceSelection(original, resolved, opts = {}) {
    return frozenWhile(opts.moves, () => replaceSelectionNow(original, resolved, opts));
  }
  // gestureCopy: also put the result on the clipboard as a fallback. Off:
  // it replaces whatever the user had copied and moves focus around.
  async function replaceSelectionNow(original, resolved, { srcOf = {}, slotIndex = null, gestureCopy = false, reselect = true } = {}) {
    const E = self.SVG2S_EDIT;
    const oldTop = topIdsOf(original);
    const order0 = SB.topLevelOrder();
    let copied = false;
    if (gestureCopy && typeof writeClipBundleLogged === 'function') {
      try { copied = writeClipBundleLogged({ [SB.MIME]: SB.wrap(resolved) }); } catch { copied = false; }
    }
    const oldUnits = E.payloadUnits(original).map((u) => {
      const top = SB.topLevelIdOf(u.id) || u.id;
      return Object.assign(u, { slot: { top, exact: top === u.id, index: order0.indexOf(top) } });
    });
    const slotFor = (nu) => {
      if (slotIndex !== null) return { top: null, exact: true, index: slotIndex };
      for (const nid of nu.ids) {
        const oid = srcOf[nid] || nid;
        const u = oldUnits.find((x) => x.ids.has(oid));
        if (u) return u.slot;
      }
      return null;
    };
    touched = true;
    // Pictures (images, masked images) only come back if the paste looks
    // like a real copy of them: take one of the originals before they go.
    const named = (list) => list.some((e) => e[0] === 3 && typeof SB.getProp(e[4], 49) === 'string');
    const clip = !SB.hasClip() && named(resolved) ? SB.readClip() : null;
    if (!(await E.deleteSelected(oldTop))) {
      toast(copied ? `Couldn't replace the shapes. Delete them, then press ${MOD}V.` : "Couldn't replace the shapes.");
      return false;
    }
    const ok = clip ? await SB.withClip(clip, () => E.pasteInPlace(resolved, slotFor)) : await E.pasteInPlace(resolved, slotFor);
    SB.focusTextbox();
    // Each unit pastes on its own, so only the last stays selected. Select
    // them all again, as the selection was before.
    if (ok && reselect) {
      const before = new Set(order0);
      const made = SB.topLevelOrder().filter((id) => !before.has(id));
      if (made.length > 1) await selectIds(made);
    }
    if (!ok) {
      toast(copied ? `Press ${MOD}V to finish` : "Slides didn't accept the result. Press " + MOD + 'Z to undo.');
      return false;
    }
    return true;
  }

  // ── Operations ──────────────────────────────────────────────────────────
  let busy = false;
  let touched = false; // set once an operation starts changing the slide
  async function run(name, fn) {
    if (busy) return;
    if (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen()) return;
    busy = true;
    rail && rail.classList.add('busy');
    notes.clear();
    touched = false;
    SB.beginMacro(name);
    // Anything that takes a moment shows a bar instead of the steps.
    const barT = setTimeout(() => { if (busy && !pbarShown()) progress(PROGRESS_LABEL[name] || 'Working…', null); }, 220);
    try {
      await fn();
    } catch (err) {
      console.error('[svg2slides] ' + name + ' failed', err);
      toast(err && err.userMessage ? err.userMessage
        : touched ? `Something went wrong. Press ${MOD}Z to put the slide back.` : 'Something went wrong. Nothing on the slide changed.');
    } finally {
      clearTimeout(barT);
      progress(null);
      dbg('macro end', name, 'steps', SB.macroSteps());
      SB.endMacro();
      busy = false;
      rail && rail.classList.remove('busy');
      SB.focusTextbox();
      scheduleRefresh(150);
      // Slides redraws a changed object a little later: read it again then.
      setTimeout(() => { if (!busy) refreshSelection(); }, 600);
      setTimeout(() => { if (!busy) refreshSelection(); }, 1400);
    }
  }
  const userError = (msg) => Object.assign(new Error(msg), { userMessage: msg });
  // The loading bar: a label and a track at the top of the slide area.
  // frac null = no known length (the bar slides); 0..1 = how far along.
  const PROGRESS_LABEL = { fill: 'Changing the fill…', 'stroke color': 'Changing the stroke…', 'text color': 'Changing the text color…', 'replace color': 'Replacing the color…',
    group: 'Grouping…', mask: 'Masking…', maskAdjust: 'Saving the picture…', 'outline text': 'Turning text into shapes…', 'outline stroke': 'Turning the stroke into a shape…' };
  let pbar = null;
  const pbarShown = () => !!(pbar && pbar.classList.contains('show'));
  function progress(label, frac) {
    if (!root) return;
    if (label === null) { if (pbar) pbar.classList.remove('show'); return; }
    if (!pbar) { pbar = el('div', { class: 'pbar', role: 'status', 'aria-live': 'polite' }, el('span', {}), el('div', { class: 'tr' }, el('i'))); root.append(pbar); }
    pbar.firstChild.textContent = label;
    const fillEl = pbar.querySelector('i');
    pbar.classList.toggle('run', frac === null || frac === undefined);
    fillEl.style.width = frac === null || frac === undefined ? '' : Math.round(Math.min(1, Math.max(0.03, frac)) * 100) + '%';
    const v = SB.visibleWorkspaceRect();
    pbar.style.left = (v.left + v.right) / 2 + 'px';
    pbar.style.top = v.top + 14 + 'px';
    pbar.classList.add('show');
  }

  function requireSelection() {
    const sel = SB.readSelection();
    if (!sel || !topIdsOf(sel).length) throw userError('Select a shape first');
    return sel;
  }

  // The filled region an object covers, plus the paint to carry over.
  async function regionOf(id, inv) {
    const paths = objectPaths(id, inv);
    if (paths === null) throw userError("Images, video and charts can't be combined");
    const parts = [];
    let paint = null;
    for (const p of paths) {
      if (p.hasFill) parts.push({ subs: p.subs, fillRule: p.fillRule });
      else if (p.hasStroke) parts.push({ subs: strokeOf(p), fillRule: 'nonzero' });
      if (!paint) paint = p.hasFill ? { fill: p.fill, stroke: p.hasStroke ? p.stroke : null, sw: p.sw } : { fill: p.stroke, stroke: null, sw: 0 };
    }
    if (hasRenderedText(id)) {
      const runs = await textOutlines(id, inv);
      runs.forEach((r) => {
        parts.push({ subs: r.subs, fillRule: 'nonzero' });
        if (!paint) paint = { fill: r.fill, stroke: null, sw: 0 };
      });
    }
    const usable = parts.filter((p) => p.subs.length);
    if (!usable.length) return null;
    const subs = usable.length === 1 ? usable[0].subs : GEO.boolean('union', usable).subs;
    return { subs, fillRule: usable.length === 1 ? usable[0].fillRule : 'nonzero', paint };
  }

  const OP_LABEL = { union: 'Union', subtract: 'Subtract', intersect: 'Intersect', exclude: 'Exclude' };

  function booleanOp(op) {
    return run(op, async () => {
      const sel = requireSelection();
      const inv = pageInv();
      if (!inv) throw userError("Couldn't find the slide");
      let ids = topIdsOf(sel);
      const order = SB.topLevelOrder();
      let slotIndex;
      if (ids.length === 1 && entryById(sel, ids[0])[0] === 2) {
        // One group selected: combine its children, Figma-style.
        slotIndex = order.indexOf(ids[0]);
        ids = childOrder(ids[0]).filter((c) => entryById(sel, c));
      } else {
        ids = zSort(ids, order);
        slotIndex = Math.min(...ids.map((id) => order.indexOf(id)).filter((i) => i >= 0));
      }
      if (ids.length < 2) throw userError(`Select two or more shapes to ${OP_LABEL[op].toLowerCase()}`);
      const regions = [];
      for (const id of ids) {
        const r = await regionOf(id, inv);
        if (r) regions.push(r);
      }
      if (regions.length < 2) throw userError('Select two or more shapes with a fill or outline');
      const res = GEO.boolean(op, regions);
      if (res.empty) throw userError(op === 'intersect' ? "These shapes don't overlap" : 'Nothing would be left');
      const entry = shapeEntry(res.subs, regions[0].paint || { fill: '#9e9e9e' });
      if (!entry) throw userError('Nothing would be left');
      const ok = await replaceSelection(sel, [entry], { slotIndex: Number.isFinite(slotIndex) ? slotIndex : null });
      if (ok) toastNotes();
    });
  }

  function outlineStrokeOp() {
    return run('outline stroke', async () => {
      const sel = requireSelection();
      const inv = pageInv();
      if (!inv) throw userError("Couldn't find the slide");
      let any = false;
      const rebuilt = await rebuild(sel, async (e, parentInv) => {
        const paths = objectPaths(e[1], inv);
        if (!paths || !paths.some((p) => p.hasStroke)) return null;
        any = true;
        const shapes = [];
        for (const p of paths) {
          if (p.hasFill) {
            const s = shapeEntry(p.subs, { fill: p.fill }, parentInv);
            if (s) shapes.push(s);
          }
          if (p.hasStroke) {
            const s = shapeEntry(strokeOf(p), { fill: p.stroke }, parentInv);
            if (s) shapes.push(s);
          }
        }
        // A text-only frame keeps carrying its text; others keep it on the
        // largest new shape too.
        return { shapes, keepText: true };
      });
      if (!any || !rebuilt) throw userError('Nothing selected has an outline');
      await replaceSelection(sel, rebuilt.resolved, { srcOf: rebuilt.srcOf });
    });
  }

  function outlineTextOp() {
    return run('outline text', async () => {
      const sel = requireSelection();
      const inv = pageInv();
      if (!inv) throw userError("Couldn't find the slide");
      let any = false;
      const made = []; // { glyph entry, original object id }
      const rebuilt = await rebuild(sel, async (e, parentInv) => {
        if (!hasRenderedText(e[1])) return null;
        any = true;
        const runs = await textOutlines(e[1], inv);
        const glyphs = runs.map((r) => shapeEntry(r.subs, { fill: r.fill }, parentInv)).filter(Boolean);
        glyphs.forEach((g) => made.push({ g, from: e[1] }));
        const frame = (objectPaths(e[1], inv) || []).filter((p) => p.hasFill || p.hasStroke);
        const shapes = [];
        if (frame.length && !pickedFromGroup(sel, e[1])) {
          // Keep Slides' own shape (preset handles and all), minus its text.
          const keep = clone(e);
          keep[1] = SB.newId();
          shapes.push(keep);
        } else {
          // Picked from inside a group: its transform is relative to a group
          // that isn't in the copy, so rebuild the frame from the drawing.
          frame.forEach((p) => {
            const s = shapeEntry(p.subs, { fill: p.hasFill ? p.fill : null, stroke: p.hasStroke ? p.stroke : null, sw: p.sw }, parentInv);
            if (s) shapes.push(s);
          });
        }
        shapes.push(...glyphs);
        return { shapes, keepText: false };
      });
      if (!any || !rebuilt) throw userError('Nothing selected has text');
      // The kept frame's id changed, so its text entries (dropped above)
      // can't follow it back.
      const ok = await replaceSelection(sel, rebuilt.resolved, { srcOf: rebuilt.srcOf, gestureCopy: false });
      if (ok) {
        // So the text can come back later: the whole original object (font,
        // size, styles), and where the glyphs sat when it was outlined.
        const units = self.SVG2S_EDIT.payloadUnits(sel);
        made.forEach(({ g, from }) => {
          const unit = units.find((u) => u.ids.has(from));
          if (!unit) return;
          remember(SB.pathFingerprint(g), { kind: 'text', unit: unit.entries, box: entryBox(rebuilt.resolved, g), label: describeText(from) });
        });
        toastNotes();
      }
    });
  }
  function describeText(id) {
    return textElements(id, true).map((t) => t.textContent).join(' ').replace(/\s+/g, ' ').trim().slice(0, 60);
  }

  // Put outlined text back as live text, at the glyphs' current place and
  // size. Works as long as this computer did the outlining.
  function restoreTextOp() {
    return run('restore text', async () => {
      const sel = requireSelection();
      const hit = outlinedTextIn(sel);
      if (!hit) throw userError('This isn’t text outlined on this computer');
      const units = self.SVG2S_EDIT.payloadUnits(sel);
      const unit = units.find((u) => u.ids.has(hit.entry[1]));
      const b0 = hit.rec.box, b1 = entryBox(sel, hit.entry);
      const sx = (b1.maxX - b1.minX) / Math.max(1, b0.maxX - b0.minX), sy = (b1.maxY - b1.minY) / Math.max(1, b0.maxY - b0.minY);
      const D = SB.matMul([1, 0, 0, 1, b1.minX, b1.minY], SB.matMul([sx, 0, 0, sy, 0, 0], [1, 0, 0, 1, -b0.minX, -b0.minY]));
      const back = clone(hit.rec.unit);
      const kids = new Set();
      back.forEach((e) => { if (e[0] === 2) (e[2] || []).forEach((k) => kids.add(k)); });
      back.forEach((e) => { if ((e[0] === 2 || e[0] === 3) && !kids.has(e[1]) && Array.isArray(e[3])) e[3] = SB.matMul(D, e[3]); });
      const keep = sel.filter((e) => !(typeof e[1] === 'string' && unit && unit.ids.has(e[1])));
      const order = SB.topLevelOrder();
      const slot = unit ? order.indexOf(SB.topLevelIdOf(unit.id) || unit.id) : null;
      await replaceSelection(sel, keep.concat(back), { srcOf: {}, slotIndex: slot >= 0 ? slot : null, gestureCopy: false });
    });
  }

  // ── Stroke position (center / inside / outside) ─────────────────────────
  // Slides only draws centered strokes, so inside and outside are drawn by
  // moving the outline: half the weight in for inside, out for outside. The
  // shape's own outline is remembered so the stroke can move back, change
  // weight, or open in Edit Shape as the original.
  function bakeAlign(e, resolved, align, weightPx) {
    const rec0 = recall(SB.pathFingerprint(e));
    const M = SB.localToPage(resolved, e);
    const Mi = SB.matInv(M);
    if (!Mi) return null;
    const recNow = SB.pathRecord(e);
    // Design outline in shape-local units (shifted so the current path's
    // box origin is where the remembered one was).
    let design = rec0 && rec0.kind === 'align' ? rec0.design : SB.decodePath(recNow[2], recNow[3]);
    if (!design) return null;
    const P = SB.paintFromProps(e[4]);
    const w = (weightPx !== undefined ? weightPx * 381 : P.weight);
    const toPg = (subs) => subs.map((sp) => ({ closed: sp.closed, nodes: sp.nodes.map((n) => ({ x: SB.apply(M, n.x, n.y).x, y: SB.apply(M, n.x, n.y).y, in: n.in ? SB.apply(M, n.in.x, n.in.y) : null, out: n.out ? SB.apply(M, n.out.x, n.out.y) : null })) }));
    const toLc = (subs) => subs.map((sp) => ({ closed: sp.closed, nodes: sp.nodes.map((n) => ({ x: SB.apply(Mi, n.x, n.y).x, y: SB.apply(Mi, n.x, n.y).y, in: n.in ? SB.apply(Mi, n.in.x, n.in.y) : null, out: n.out ? SB.apply(Mi, n.out.x, n.out.y) : null })) }));
    if (!design.every((sp) => sp.closed)) return null; // open lines have no inside
    let local = design;
    if (align !== 'center') {
      const res = GEO.offsetSubs(toPg(design), (align === 'inside' ? -1 : 1) * w / 2);
      if (res.empty) return null;
      local = toLc(res.subs);
    }
    const shifted = clone(local);
    const norm = SB.normalizeSubs(shifted);
    const designShifted = clone(design).map((sp) => ({ closed: sp.closed, nodes: sp.nodes.map((n) => ({ x: n.x - norm.dx, y: n.y - norm.dy, in: n.in ? { x: n.in.x - norm.dx, y: n.in.y - norm.dy } : null, out: n.out ? { x: n.out.x - norm.dx, y: n.out.y - norm.dy } : null })) }));
    const { meta, coords } = SB.encodePath(shifted);
    const m = e[3];
    const out = clone(e);
    out[3] = [m[0], m[1], m[2], m[3], m[4] + m[0] * norm.dx + m[2] * norm.dy, m[5] + m[1] * norm.dx + m[3] * norm.dy];
    const rec = clone(recNow);
    rec[2] = meta; rec[3] = coords;
    SB.setProp(out[4], 12, [rec]);
    SB.setProp(out[4], 8, norm.w);
    SB.setProp(out[4], 9, norm.h);
    if (weightPx !== undefined) SB.applyPaint(out[4], Object.assign({}, P, { strokeOn: weightPx > 0, weight: w }));
    out[2] = SB.typeFor(out[2], shifted);
    if (align !== 'center') remember(SB.pathFingerprint(out), { kind: 'align', align, design: designShifted });
    return out;
  }
  function strokeAlignOp(align) {
    return run('stroke position', async () => {
      const original = requireSelection();
      let sel = original, srcOf = {};
      // Slides' own shapes become custom shapes first (their outline is what moves).
      if (sel.some((e) => e[0] === 3 && !SB.isEditableShape(e) && SB.convertibleKind(sel, e))) {
        const conv = SB.convertSelection(sel);
        if (conv) { sel = conv.resolved; srcOf = conv.srcOf || {}; }
      }
      let n = 0;
      const out = sel.map((e) => {
        if (e[0] !== 3 || !SB.isEditableShape(e) || !SB.paintFromProps(e[4]).strokeOn) return e;
        const b = bakeAlign(e, sel, align);
        if (b) n++;
        return b || e;
      });
      if (!n) throw userError(align === 'center' ? 'Nothing selected has a moved stroke' : 'Select a closed shape with a stroke');
      await replaceSelection(original, out, { srcOf });
      rk.setIcon('strokeAlign', { center: 'strokeCenter', inside: 'strokeInside', outside: 'strokeOutside' }[align]);
    });
  }
  const alignOf = (e) => { const r = recall(SB.pathFingerprint(e)); return r && r.kind === 'align' ? r.align : 'center'; };

  // Corners (join) and ends (cap) of a stroke: Slides draws them but has no
  // menu for them. Works on Slides' own shapes and lines too.
  const STYLE_OF = { joinMiter: ['join', 'miter'], joinRound: ['join', 'round'], joinBevel: ['join', 'bevel'],
    capButt: ['cap', 'butt'], capRound: ['cap', 'round'], capSquare: ['cap', 'square'] };
  const styleIcon = (join) => ({ miter: 'joinMiter', round: 'joinRound', bevel: 'joinBevel' }[join || 'round']);
  function strokeStyleOp(act) {
    const [kind, val] = STYLE_OF[act];
    return run(kind === 'join' ? 'corners' : 'line ends', async () => {
      const sel = requireSelection();
      const out = clone(sel);
      let n = 0;
      out.forEach((e) => {
        if (e[0] !== 3 || !Array.isArray(e[4]) || !SB.paintFromProps(e[4]).strokeOn) return;
        if (kind === 'join') SB.setProp(e[4], SB.JOIN_KEY, SB.JOINS[val]);
        else SB.setProp(e[4], SB.CAP_KEY, SB.CAPS[val]);
        n++;
      });
      if (!n) throw userError('Select a shape or line with a stroke');
      await replaceSelection(sel, out, { srcOf: {} });
      if (kind === 'join') rk.setIcon('strokeStyle', styleIcon(val));
    });
  }

  // ── Align and distribute ────────────────────────────────────────────────
  // Ours, not Slides' Arrange › Align menu: two or more objects align to
  // their combined bounds, one object to the slide. The objects' own
  // transforms move and they go back in place.
  // Each selected object's frame, the way Slides aligns it: from the
  // copied data (size and transform), not the drawn pixels. A text box's
  // drawing is only its words, a callout's tail sticks out of its frame,
  // so pixel boxes put the preview off from where Slides then puts things
  // (seen live: 14 px on a callout).
  function unitBoxes(sel) {
    const inv = pageInv();
    let units = [];
    try { units = self.SVG2S_EDIT.payloadUnits(sel); } catch { units = []; }
    return topIdsOf(sel).map((id) => {
      const g = SB.elementFor(id);
      const r = g && g.getBoundingClientRect();
      const drawn = r && inv ? (() => { const p = SB.apply(inv, r.left, r.top), z = SB.apply(inv, r.right, r.bottom); return { minX: p.x, minY: p.y, maxX: z.x, maxY: z.y }; })() : null;
      const unit = units.find((u) => u.ids.has(id));
      const frames = unit ? unit.entries.filter((e) => e[0] === 3 && Array.isArray(e[3])) : [];
      if (frames.length) {
        const bs = frames.map((e) => frameBox(sel, e));
        const f = { minX: Math.min(...bs.map((b) => b.minX)), minY: Math.min(...bs.map((b) => b.minY)), maxX: Math.max(...bs.map((b) => b.maxX)), maxY: Math.max(...bs.map((b) => b.maxY)) };
        // Sanity check against the drawing: a stroke, a tail or a text box
        // wider than its words make them differ, but not by 4×.
        const near = (a, b) => { const m = 381 * 6; a = Math.max(a, m); b = Math.max(b, m); return a / b < 4 && b / a < 4; };
        const ok = !drawn || (near(f.maxX - f.minX, drawn.maxX - drawn.minX) && near(f.maxY - f.minY, drawn.maxY - drawn.minY));
        if (ok) return Object.assign({ id }, f);
      }
      return drawn ? Object.assign({ id }, drawn) : null;
    }).filter(Boolean);
  }
  // A shape's frame in page units: its own size (8/9) for our shapes; Slides'
  // own shapes and text boxes have none and scale a 120000-unit square
  // (measured live: a 94 × 125 px can is that square scaled 0.381 × 0.508).
  const NATIVE_FRAME = 120000;
  function frameBox(resolved, e) {
    const M = SB.localToPage(resolved, e);
    const w0 = SB.getProp(e[4], 8), h0 = SB.getProp(e[4], 9);
    const own = w0 != null || h0 != null; // a line can be 0 high
    const w = own ? (w0 || 0) : NATIVE_FRAME, h = own ? (h0 || 0) : NATIVE_FRAME;
    const pts = [[0, 0], [w, 0], [w, h], [0, h]].map(([x, y]) => SB.apply(M, x, y));
    const xs = pts.map((q) => q.x), ys = pts.map((q) => q.y);
    return { minX: Math.min(...xs), minY: Math.min(...ys), maxX: Math.max(...xs), maxY: Math.max(...ys) };
  }
  function pageBox() {
    const page = SB.currentPageGroup();
    const bg = page && [...page.querySelectorAll('g[id$="-bg"]')][0];
    const inv = pageInv();
    const r = bg && bg.getBoundingClientRect();
    if (!r || !inv) return null;
    const a = SB.apply(inv, r.left, r.top), z = SB.apply(inv, r.right, r.bottom);
    return { minX: a.x, minY: a.y, maxX: z.x, maxY: z.y };
  }
  function moveUnits(sel, deltas) {
    const out = clone(sel);
    const kids = new Set();
    out.forEach((e) => { if (e[0] === 2) (e[2] || []).forEach((k) => kids.add(k)); });
    out.forEach((e) => {
      const d = deltas.get(e[1]);
      if (!d || kids.has(e[1]) || !Array.isArray(e[3])) return;
      e[3][4] = Math.round(e[3][4] + d.x);
      e[3][5] = Math.round(e[3][5] + d.y);
    });
    return out;
  }
  function alignOp(act) {
    return run('align', async () => {
      const sel = requireSelection();
      const boxes = unitBoxes(sel);
      const ref = boxes.length >= 2
        ? { minX: Math.min(...boxes.map((b) => b.minX)), minY: Math.min(...boxes.map((b) => b.minY)), maxX: Math.max(...boxes.map((b) => b.maxX)), maxY: Math.max(...boxes.map((b) => b.maxY)) }
        : pageBox();
      if (!ref) throw userError("Couldn't find the slide");
      const deltas = new Map();
      boxes.forEach((b) => {
        let dx = 0, dy = 0;
        if (act === 'alignLeft') dx = ref.minX - b.minX;
        if (act === 'alignRight') dx = ref.maxX - b.maxX;
        if (act === 'alignHCenter') dx = (ref.minX + ref.maxX) / 2 - (b.minX + b.maxX) / 2;
        if (act === 'alignTop') dy = ref.minY - b.minY;
        if (act === 'alignBottom') dy = ref.maxY - b.maxY;
        if (act === 'alignVMiddle') dy = (ref.minY + ref.maxY) / 2 - (b.minY + b.maxY) / 2;
        if (Math.abs(dx) > 0.5 || Math.abs(dy) > 0.5) deltas.set(b.id, { x: dx, y: dy });
      });
      if (!deltas.size) return;
      // Slides' own Align (two or more) or Center on page (one, center or
      // middle): one Slides step, nothing pasted, so images stay intact.
      // Its menus are made invisible while they're used.
      const native = boxes.length >= 2 ? ['Align', ALIGN_LABEL[act]]
        : act === 'alignHCenter' ? ['Center on page', 'Horizontally'] : act === 'alignVMiddle' ? ['Center on page', 'Vertically'] : null;
      if (native && await frozenWhile(deltas, () => slidesMenuPick(native[0], native[1], [...deltas.keys()]))) return;
      // One object to a slide edge: Slides has no command for that, so give
      // its Align something to align with for a moment (see alignToSlide).
      if (!native && boxes.length === 1 && await frozenWhile(deltas, () => alignToSlide(boxes[0].id, act))) return;
      if (hasImage(boxes.map((b) => b.id))) throw userError('Couldn’t align that image to the slide’s edge. Select something to align it with, or use center or middle.');
      await replaceSelection(sel, moveUnits(sel, deltas), { srcOf: {}, moves: deltas });
    });
  }
  function distributeOp(axis) {
    return run('distribute', async () => {
      const sel = requireSelection();
      const boxes = unitBoxes(sel);
      if (boxes.length < 3) throw userError('Select three or more objects to distribute');
      const lo = axis === 'h' ? 'minX' : 'minY', hi = axis === 'h' ? 'maxX' : 'maxY';
      boxes.sort((a, b) => (a[lo] + a[hi]) - (b[lo] + b[hi]));
      const span = boxes[boxes.length - 1][hi] - boxes[0][lo];
      const total = boxes.reduce((t, b) => t + (b[hi] - b[lo]), 0);
      const gap = (span - total) / (boxes.length - 1);
      const deltas = new Map();
      let at = boxes[0][hi] + gap;
      boxes.slice(1, -1).forEach((b) => {
        const d = at - b[lo];
        if (Math.abs(d) > 0.5) deltas.set(b.id, axis === 'h' ? { x: d, y: 0 } : { x: 0, y: d });
        at += (b[hi] - b[lo]) + gap;
      });
      if (!deltas.size) return;
      if (await frozenWhile(deltas, () => slidesMenuPick('Distribute', axis === 'h' ? 'Horizontally' : 'Vertically', [...deltas.keys()]))) return;
      if (hasImage(boxes.map((b) => b.id))) throw userError('Couldn’t distribute these with Slides’ own Distribute, and images can’t be moved another way');
      await replaceSelection(sel, moveUnits(sel, deltas), { srcOf: {}, moves: deltas });
    });
  }
  // A single object to the slide's left, right, top or bottom edge. Slides'
  // Align needs two objects, and moving an image by pasting its data back
  // breaks the picture. So: paste a 1 px square with no fill and no line
  // at that corner of the slide, select it with the object, use Slides'
  // own Align, then delete the square. All under the frozen copy, as one
  // undo step; nothing extra stays on the slide.
  async function alignToSlide(id, act) {
    const pb = pageBox();
    if (!pb) return false;
    const U = 381; // 1 px
    const far = act === 'alignRight' || act === 'alignBottom';
    const x = Math.round(far ? pb.maxX - U : pb.minX), y = Math.round(far ? pb.maxY - U : pb.minY);
    const sq = [3, SB.newId(), 1, [1, 0, 0, 1, x, y], [8, U, 9, U, 12, [[1, 1, [0, 2, 1, 6, 5, 0], [0, 0, U, 0, U, U, 0, U], [], 0]], 14, 0, 15, '#FFFFFF', 18, 0, 23, 0]];
    const before = new Set(SB.topLevelOrder());
    SB.paste([sq]);
    const sel = await SB.waitForSelection((r) => { const t = topIdsOf(r); return t.length === 1 && !before.has(t[0]); });
    const anchor = sel && topIdsOf(sel)[0];
    if (!anchor) return false;
    let ok = false;
    try {
      if (!(await selectIds([anchor, id]))) return false;
      ok = await slidesMenuPick('Align', ALIGN_LABEL[act], [id]);
    } finally {
      // Take the square away again: the object off the selection, delete
      // what's left (only if it's just the square).
      const p = visiblePoint(id);
      if (p && topIdsOf(SB.readSelection()).includes(id)) { clickAt(p, true); await sleep(60); }
      if (!sameSet(topIdsOf(SB.readSelection()), [anchor])) await selectIds([anchor]);
      if (sameSet(topIdsOf(SB.readSelection()), [anchor])) { SB.pressKey('Delete'); await sleep(150); }
      if (SB.elementFor(anchor)) console.warn('[svg2slides] align helper square left on the slide:', anchor);
      await selectIds([id]);
    }
    return ok;
  }

  // ── Mask image with shape ───────────────────────────────────────────────
  // What Slides' own Mask image does, with any shape: a masked image is a
  // shape with the picture as its fill (checked live: masking an image as
  // an oval turned its entry into an oval, type 8, with the picture's blob
  // (49), an image-fill flag (86 = 1) and the picture's size in pixels (87
  // high, 88 wide)). A custom shape (type 1) with our own path and the same
  // props shows the picture inside the path, and it survives deleting the
  // original and reloading. Where the picture sits is 84/85 (offset) and
  // 79/80 (size) as fractions of the path's exact box, so the picture stays
  // exactly where it was, uncropped and unstretched.
  //
  // The picture of an object: its image fill props and where the whole
  // picture sits on the page (from the drawn <image>).
  function pictureOf(resolved, id) {
    const e = resolved && entryById(resolved, id);
    if (!e || e[0] !== 3) return null;
    const props = e[4];
    const blob = SB.getProp(props, 49);
    if (typeof blob !== 'string' || !blob) return null;
    const filled = SB.getProp(props, 86) === 1;
    const natW = filled ? SB.getProp(props, 88) : SB.getProp(props, 8);
    const natH = filled ? SB.getProp(props, 87) : SB.getProp(props, 9);
    return { entry: e, blob, natW, natH };
  }
  function pictureRectOnPage(id) {
    const g = SB.elementFor(id);
    const im = g && g.querySelector('image');
    const inv = pageInv();
    if (!im || !inv) return null;
    const M = toPage(im, inv);
    if (!M) return null;
    if (Math.abs(M[1]) > 1e-6 * Math.abs(M[0]) || Math.abs(M[2]) > 1e-6 * Math.abs(M[3])) return { rotated: true };
    const x = parseFloat(im.getAttribute('x')) || 0, y = parseFloat(im.getAttribute('y')) || 0;
    const w = parseFloat(im.getAttribute('width')) || 0, h = parseFloat(im.getAttribute('height')) || 0;
    const a = SB.apply(M, x, y), b = SB.apply(M, x + w, y + h);
    return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(b.x - a.x), h: Math.abs(b.y - a.y) };
  }
  function maskOp() {
    return run('mask', async () => {
      const sel = requireSelection();
      const ids = topIdsOf(sel);
      if (ids.length !== 2) throw userError('Select an image and the shape to mask it with (two objects)');
      const order = SB.topLevelOrder();
      const [low, high] = zSort(ids, order);
      // The picture is the one with a picture; with two, the lower one
      // (the shape on top does the cutting, as in Illustrator and Figma).
      const picId = pictureOf(sel, low) ? low : pictureOf(sel, high) ? high : null;
      if (!picId) throw userError('Select an image and a shape to mask it with');
      const maskId = picId === low ? high : low;
      const pic = pictureOf(sel, picId);
      const rect = pictureRectOnPage(picId);
      if (!rect) throw userError('Couldn’t find where the picture is on the slide');
      if (rect.rotated) throw userError('Straighten the image first: masking a rotated image isn’t supported yet');
      const inv = pageInv();
      const paths = objectPaths(maskId, inv);
      if (!paths || !paths.length) {
        throw userError(hasRenderedText(maskId) ? 'Turn the text into shapes first (⌥⌘T), then mask with it' : 'The mask has to be a shape (the other object is an image too)');
      }
      const use = paths.some((p) => p.hasFill) ? paths.filter((p) => p.hasFill) : paths;
      const subs = use.flatMap((p) => p.subs).filter((sp) => sp.nodes.length >= 2);
      if (!subs.length) throw userError('That shape has nothing to mask with');
      // Page units, whole numbers, relative to the path's corner.
      const box0 = SB.subsBBox(subs);
      const ox = Math.round(box0.x), oy = Math.round(box0.y);
      const r = (v) => Math.round(v);
      const local = subs.map((sp) => ({ closed: true, nodes: sp.nodes.map((n) => ({
        x: r(n.x - ox), y: r(n.y - oy),
        in: n.in ? { x: r(n.in.x - ox), y: r(n.in.y - oy) } : null,
        out: n.out ? { x: r(n.out.x - ox), y: r(n.out.y - oy) } : null,
      })) }));
      const lb = SB.subsBBox(local);
      const box = { x: ox + lb.x, y: oy + lb.y, w: lb.w, h: lb.h };
      if (box.w < 1 || box.h < 1) throw userError('That shape is too thin to mask with');
      const { meta, coords } = SB.encodePath(local);
      const props = clone(pic.entry[4]);
      [8, 9, 12, 14, 79, 80, 84, 85, 86, 87, 88].forEach((k) => SB.removeProp(props, k));
      const fit = SB.imageFillProps(rect, box);
      SB.setProp(props, 8, Math.max(1, Math.round(lb.x + lb.w)));
      SB.setProp(props, 9, Math.max(1, Math.round(lb.y + lb.h)));
      SB.setProp(props, 12, [[1, 1, meta, coords, [], 0]]);
      SB.setProp(props, 86, 1);
      SB.setProp(props, 87, pic.natH);
      SB.setProp(props, 88, pic.natW);
      [84, 85, 79, 80].forEach((k) => SB.setProp(props, k, fit[k]));
      const id = SB.newId();
      const entry = [3, id, 1, [1, 0, 0, 1, ox, oy], props];
      // A copy of the picture alone: its wrapper and image clip let the
      // paste fetch the picture (see SB.withClip).
      let clip = null;
      if (await selectIds([picId])) clip = SB.readClip();
      if (!clip || !clip[Object.keys(clip).find((t) => /image-clip/.test(t))]) {
        await selectIds(ids);
        throw userError('Couldn’t get the picture from Slides to mask it. Try again, or copy and paste the image first.');
      }
      // Only the picture is replaced. The shape that did the cutting stays
      // the same object, on top, and the two are grouped: the shape above,
      // the masked picture right under it. The masked picture goes in at
      // the shape's place in the stack (counted after the picture is gone,
      // a shape that sat above it has moved down one), which pushes the
      // shape up by one.
      const pi = order.indexOf(picId), mi = order.indexOf(maskId);
      const picSel = SB.readSelection();
      if (!picSel || !sameSet(topIdsOf(picSel), [picId])) throw userError('Couldn’t select the picture to mask it');
      const had = new Set(order);
      await SB.withClip(clip, () => replaceSelection(picSel, [entry], { srcOf: { [id]: picId }, slotIndex: pi < mi ? mi - 1 : mi }));
      const made = SB.topLevelOrder().find((x) => !had.has(x));
      if (!made || !SB.elementFor(maskId)) return;
      // Group while the shape still has its fill (something to click), then
      // empty the fill of the shape inside the group, so the picture shows
      // through its outline.
      const t1 = performance.now();
      const both = await selectIds([made, maskId]);
      if (both) {
        keyCombo('g', 'KeyG', 71, Object.assign({ altKey: true }, PRIMARY));
        for (let i = 0; i < 25 && topIdsOf(SB.readSelection()).length !== 1; i++) await sleep(16);
      }
      const gid = both && topIdsOf(SB.readSelection()).length === 1 ? topIdsOf(SB.readSelection())[0] : null;
      // A mask made of several shapes (a group, outlined text): each one.
      const mg = SB.elementFor(maskId);
      const kids = mg ? [...mg.querySelectorAll('g[id^="editor-"]')].filter((x) => !/-paragraph-/.test(x.id) && !x.querySelector('g[id^="editor-"]:not([id*="-paragraph-"])')).map((x) => x.id.slice(7)) : [];
      const leaves = kids.length ? kids : [maskId];
      let alone = 0;
      const clear = (n) => /^\s*Transparent\s*$/.test(n.textContent || '');
      if (gid) {
        for (const id of leaves) if (await deepSelect(id, false) && await pickFromMenu('fill', clear)) alone++;
      } else if (await selectIds([maskId]) && await pickFromMenu('fill', clear)) alone = leaves.length;
      if (gid) { await clearSel(); await selectIds([gid]); }
      dbg('mask: both', both, 'group', gid, 'shapes emptied', alone, 'of', leaves.length, Math.round(performance.now() - t1) + 'ms');
    });
  }

  // ── Adjust the picture under its mask ───────────────────────────────────
  // The same gesture as cropping an image in Slides: double-click (or the
  // Mask button) and the whole picture shows, faded where the mask hides
  // it. Drag the picture to slide it under the mask, drag a corner to
  // resize it (proportions kept), arrow keys nudge. ↵, ✓ or a click away
  // keeps the change; Esc or ✕ puts it back. The mask itself stays put.
  // A masked picture is a shape whose fill is the picture: 79/80 are the
  // picture's width and height and 84/85 its left and top, as fractions of
  // the path's own box, so only those four numbers change.
  let adjust = null;
  function maskedPicture(sel) {
    const ids = topIdsOf(sel);
    if (ids.length !== 1) return null;
    const e = entryById(sel, ids[0]);
    if (!e) return null;
    // A group holding one masked picture (what Mask makes: the shape on
    // top, the picture under it) counts as that picture.
    if (e[0] === 2) {
      const inside = sel.filter((x) => x[0] === 3 && typeof SB.getProp(x[4], 49) === 'string' && SB.getProp(x[4], 86) === 1 && !!SB.getProp(x[4], 12));
      return inside.length === 1 ? inside[0] : null;
    }
    const isMasked = (x) => x[0] === 3 && typeof SB.getProp(x[4], 49) === 'string' && SB.getProp(x[4], 86) === 1 && !!SB.getProp(x[4], 12);
    return isMasked(e) ? e : null;
  }
  const subsD = (subs) => subs.map((sp) => {
    let d = '';
    sp.nodes.forEach((n, i) => {
      if (!i) { d += `M${n.x} ${n.y}`; return; }
      const a = sp.nodes[i - 1];
      d += a.out || n.in ? `C${(a.out || a).x} ${(a.out || a).y} ${(n.in || n).x} ${(n.in || n).y} ${n.x} ${n.y}` : `L${n.x} ${n.y}`;
    });
    if (sp.closed && sp.nodes.length > 1) {
      const a = sp.nodes[sp.nodes.length - 1], n = sp.nodes[0];
      if (a.out || n.in) d += `C${(a.out || a).x} ${(a.out || a).y} ${(n.in || n).x} ${(n.in || n).y} ${n.x} ${n.y}`;
      d += 'Z';
    }
    return d;
  }).join('');
  async function adjustMask() {
    if (adjust || busy || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
    await outOfText();
    const sel = SB.readSelection();
    const e = maskedPicture(sel);
    if (!e) { toast('Select one masked image to adjust the picture under its mask'); return; }
    const id = e[1];
    const g = SB.elementFor(id);
    const im = g && g.querySelector('image');
    const href = im && (im.getAttribute('href') || im.getAttributeNS('http://www.w3.org/1999/xlink', 'href'));
    const path = SB.getProp(e[4], 12);
    let subs = null;
    try { subs = SB.decodePath(path[0][2], path[0][3]); } catch { subs = null; }
    if (!href || !subs || !subs.length || !im.getScreenCTM()) { toast('Couldn’t read that picture to adjust it'); return; }
    const lb = SB.subsBBox(subs);
    const start = SB.pictureRect(e[4], lb);
    const rect = Object.assign({}, start);
    const NS = 'http://www.w3.org/2000/svg';
    const mk = (tag, attrs) => { const n = document.createElementNS(NS, tag); Object.entries(attrs || {}).forEach(([k, v]) => n.setAttribute(k, v)); return n; };
    const svg = mk('svg', { class: 'madj', tabindex: '-1' });
    const back = mk('rect', { x: 0, y: 0, width: '100%', height: '100%', fill: 'transparent' });
    const world = mk('g');
    const clipId = 'madj-clip-' + Date.now();
    const clip = mk('clipPath', { id: clipId });
    const d = subsD(subs);
    clip.append(mk('path', { d, 'clip-rule': 'evenodd' }));
    const ghost = mk('image', { href, preserveAspectRatio: 'none', opacity: '0.35', class: 'pic' });
    const inner = mk('g', { 'clip-path': `url(#${clipId})` });
    const full = mk('image', { href, preserveAspectRatio: 'none', class: 'pic' });
    inner.append(mk('path', { d, fill: '#fff', 'fill-rule': 'evenodd' }), full);
    const edge = mk('path', { d, class: 'edge' });
    const frame = mk('rect', { class: 'frame' });
    world.append(clip, ghost, inner, edge, frame);
    const handles = [0, 1, 2, 3].map((i) => mk('circle', { r: 5.5, class: 'h', 'data-h': i }));
    svg.append(back, world, ...handles);
    const pct = el('input', { type: 'number', min: '1', step: '1', 'aria-label': 'Picture size, percent of the size that just covers the mask' });
    const pbtn = (cls, tipText, key, dd) => {
      const b = el('button', { class: 'pb ' + cls, type: 'button', 'aria-label': tipText, 'data-tip': tipText, 'data-key': key });
      const ic = sv('svg', { viewBox: '0 0 20 20', 'aria-hidden': 'true' });
      ic.append(sv('path', { d: dd, fill: 'none', stroke: 'currentColor', 'stroke-width': '2.2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
      b.append(ic);
      return b;
    };
    const bFit = el('button', { class: 'tx', type: 'button', 'data-tip': 'Size the picture so it just covers the mask, centered' }, 'Fit');
    const bNo = pbtn('no', 'Cancel', 'Esc', 'M5.5 5.5l9 9M14.5 5.5l-9 9');
    const bOk = pbtn('ok', 'Keep', '↵', 'M4.5 10.5l3.6 3.6 7.4-8');
    const pill = el('div', { class: 'apill', role: 'group', 'aria-label': 'Picture under the mask' },
      el('span', { class: 'seg', 'data-tip': 'Picture size · 100% just covers the mask · ⌥-drag to scrub' }, el('span', { class: 'lb' }, 'Picture'), pct, el('span', { class: 'u' }, '%')),
      el('span', { class: 'seg' }, bFit), el('span', { class: 'seg' }, bNo, bOk));
    root.append(svg, pill);
    rk.attachTips(pill, 'above');
    const was = g.style.visibility;
    g.style.visibility = 'hidden';
    // The size at which the picture just covers the mask's box.
    const aspect = start.w / Math.max(start.h, 1e-9);
    const coverW = Math.max(lb.w, lb.h * aspect);
    // Path units → screen, from where Slides has drawn the picture itself
    // (so it holds inside a group, whatever the group's transform): the
    // picture's box in path units against the <image>'s own box.
    const num = (a) => parseFloat(im.getAttribute(a)) || 0;
    const R0 = { x: num('x'), y: num('y'), w: num('width') || 1, h: num('height') || 1 };
    const A = [R0.w / start.w, 0, 0, R0.h / start.h, R0.x - start.x * R0.w / start.w, R0.y - start.y * R0.h / start.h];
    const T = () => { const c = im.getScreenCTM(); return SB.matMul([c.a, c.b, c.c, c.d, c.e, c.f], A); };
    const paint = () => {
      const t = T();
      world.setAttribute('transform', `matrix(${t.join(' ')})`);
      [ghost, full].forEach((n) => { n.setAttribute('x', rect.x); n.setAttribute('y', rect.y); n.setAttribute('width', rect.w); n.setAttribute('height', rect.h); });
      frame.setAttribute('x', rect.x); frame.setAttribute('y', rect.y); frame.setAttribute('width', rect.w); frame.setAttribute('height', rect.h);
      const cs = [[rect.x, rect.y], [rect.x + rect.w, rect.y], [rect.x + rect.w, rect.y + rect.h], [rect.x, rect.y + rect.h]].map(([x, y]) => SB.apply(t, x, y));
      cs.forEach((c, i) => { handles[i].setAttribute('cx', c.x); handles[i].setAttribute('cy', c.y); });
      if (root.activeElement !== pct) pct.value = String(Math.round(rect.w / coverW * 100));
      const mb = [[lb.x, lb.y], [lb.x + lb.w, lb.y], [lb.x + lb.w, lb.y + lb.h], [lb.x, lb.y + lb.h]].map(([x, y]) => SB.apply(t, x, y));
      const all = cs.concat(mb), vis = SB.visibleWorkspaceRect();
      const midX = (Math.min(...mb.map((c) => c.x)) + Math.max(...mb.map((c) => c.x))) / 2;
      const half = (pill.offsetWidth || 240) / 2;
      pill.style.left = Math.max(vis.left + half + 8, Math.min(vis.right - half - 8, midX)) + 'px';
      pill.style.top = Math.min(vis.bottom - 44, Math.max(...all.map((c) => c.y)) + 18) + 'px';
    };
    const toLocal = (ev) => SB.apply(SB.matInv(T()), ev.clientX, ev.clientY);
    const scaleAbout = (w, cx, cy) => {
      const k = Math.max(w, 1) / rect.w;
      rect.x = cx - (cx - rect.x) * k; rect.y = cy - (cy - rect.y) * k; rect.w *= k; rect.h *= k;
    };
    let drag = null;
    const down = (ev) => {
      if (ev.button !== 0) return;
      ev.preventDefault(); ev.stopPropagation();
      svg.focus({ preventScroll: true });
      if (ev.target === back) { close(true); return; }
      const p = toLocal(ev);
      const h = ev.target.getAttribute && ev.target.getAttribute('data-h');
      drag = h !== null && h !== undefined && ev.target.classList.contains('h')
        ? { kind: 'size', i: +h, r0: Object.assign({}, rect) }
        : { kind: 'move', p, r0: Object.assign({}, rect) };
      svg.setPointerCapture(ev.pointerId);
    };
    const move = (ev) => {
      if (!drag) return;
      const p = toLocal(ev), r0 = drag.r0;
      if (drag.kind === 'move') {
        let dx = p.x - drag.p.x, dy = p.y - drag.p.y;
        if (ev.shiftKey) { if (Math.abs(dx) > Math.abs(dy)) dy = 0; else dx = 0; }
        rect.x = r0.x + dx; rect.y = r0.y + dy;
      } else {
        // The corner across from the one held stays where it is.
        const right = drag.i === 1 || drag.i === 2, bottom = drag.i >= 2;
        const ax = right ? r0.x : r0.x + r0.w, ay = bottom ? r0.y : r0.y + r0.h;
        const k = Math.max(Math.abs(p.x - ax) / r0.w, Math.abs(p.y - ay) / r0.h, 0.02);
        rect.w = r0.w * k; rect.h = r0.h * k;
        rect.x = right ? ax : ax - rect.w; rect.y = bottom ? ay : ay - rect.h;
      }
      paint();
    };
    const up = (ev) => { if (drag) { drag = null; try { svg.releasePointerCapture(ev.pointerId); } catch { /* not captured */ } } };
    const key = (ev) => {
      if (!adjust) return;
      const inPill = root.activeElement === pct;
      if (ev.key === 'Escape') { ev.preventDefault(); ev.stopPropagation(); close(false); return; }
      if (ev.key === 'Enter') { ev.preventDefault(); ev.stopPropagation(); if (inPill) pct.blur(); close(true); return; }
      if (inPill) { ev.stopPropagation(); return; }
      const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.key];
      ev.preventDefault(); ev.stopPropagation();
      if (!step) return;
      const t = T(), px = Math.hypot(t[0], t[1]) || 1, n = (ev.shiftKey ? 10 : 1) / px;
      rect.x += step[0] * n; rect.y += step[1] * n;
      paint();
    };
    const swallow = (ev) => { if (adjust) ev.stopPropagation(); };
    const repaint = () => { if (adjust) paint(); };
    async function close(keep) {
      if (!adjust) return;
      adjust = null;
      window.removeEventListener('keydown', key, true);
      window.removeEventListener('keyup', swallow, true);
      window.removeEventListener('resize', repaint);
      window.removeEventListener('wheel', repaint, true);
      svg.remove(); pill.remove();
      const moved = ['x', 'y', 'w', 'h'].some((k) => Math.abs(rect[k] - start[k]) > 1e-6 * Math.max(1, Math.abs(start[k])) + 1e-9);
      if (!keep || !moved) { g.style.visibility = was; SB.focusTextbox(); return; }
      await run('maskAdjust', async () => {
        try {
          // The whole top-level object goes back in one piece (the picture
          // alone, or the group it sits in with its shape), so a grouped
          // picture stays grouped.
          const top = SB.topLevelIdOf(id) || id;
          if (!sameSet(topIdsOf(SB.readSelection()), [top]) && !(await selectIds([top]))) throw userError('Couldn’t select the masked image again to save the change');
          const now = SB.readSelection();
          const cur = now && entryById(now, id);
          if (!cur || !maskedPicture(now)) throw userError('The masked image changed while it was being adjusted. Nothing was saved.');
          const fit = SB.imageFillProps(rect, lb);
          const out = now.map((x) => { if (x !== cur) return x; const c = clone(x); [84, 85, 79, 80].forEach((k) => SB.setProp(c[4], k, fit[k])); return c; });
          await replaceSelection(now, out);
        } finally {
          const still = SB.elementFor(id);
          if (still) still.style.visibility = was;
        }
      });
    }
    svg.addEventListener('pointerdown', down);
    svg.addEventListener('pointermove', move);
    svg.addEventListener('pointerup', up);
    svg.addEventListener('pointercancel', up);
    ['mousedown', 'mouseup', 'click', 'dblclick', 'contextmenu'].forEach((t) => svg.addEventListener(t, (ev) => { ev.preventDefault(); ev.stopPropagation(); }));
    pill.addEventListener('pointerdown', (ev) => ev.stopPropagation());
    pill.addEventListener('mousedown', (ev) => { if (ev.target !== pct) ev.preventDefault(); ev.stopPropagation(); });
    pct.addEventListener('focus', () => setTimeout(() => pct.select(), 0));
    const setPct = () => {
      const v = parseFloat(pct.value);
      if (!Number.isFinite(v) || v <= 0) return;
      scaleAbout(coverW * v / 100, lb.x + lb.w / 2, lb.y + lb.h / 2);
      paint();
    };
    pct.addEventListener('input', setPct);
    RK.scrub(pill.querySelector('.seg'), pct, { step: 1, min: 1, onValue: () => setPct() });
    bFit.addEventListener('click', () => {
      rect.w = coverW; rect.h = coverW / aspect;
      rect.x = lb.x + (lb.w - rect.w) / 2; rect.y = lb.y + (lb.h - rect.h) / 2;
      paint();
    });
    bNo.addEventListener('click', () => close(false));
    bOk.addEventListener('click', () => close(true));
    window.addEventListener('keydown', key, true);
    window.addEventListener('keyup', swallow, true);
    window.addEventListener('resize', repaint);
    window.addEventListener('wheel', repaint, true);
    adjust = { id, close };
    paint();
    svg.focus({ preventScroll: true });
    toast('Drag the picture under its mask · corners resize · ↵ keeps, Esc cancels', 5000);
  }

  // Images can't go through a copy and paste of their data (Slides drops
  // the picture), so anything that moves them uses Slides' own commands.
  const hasImage = (ids) => ids.some((id) => { const g = SB.elementFor(id); return !!(g && g.querySelector('image')); });
  const ALIGN_LABEL = { alignLeft: 'Left', alignHCenter: 'Center', alignRight: 'Right', alignTop: 'Top', alignVMiddle: 'Middle', alignBottom: 'Bottom' };
  // Arrange › <group> › <item>, with Slides' menus invisible. Labels as seen
  // live: Align › Left, Center, Right, Top, Middle, Bottom (two or more
  // selected); Distribute (three or more); Center on page › Horizontally,
  // Vertically.
  // Picks Arrange › group › label from Slides' own menu, unseen. Waits on
  // what Slides does rather than fixed pauses: the menu showing, its
  // submenu showing, then (with ids to watch) those objects moving.
  async function slidesMenuPick(group, label, watch = []) {
    const mb = document.getElementById('sketchy-arrange-menu');
    if (!mb) return false;
    const hide = document.createElement('style');
    hide.textContent = '.goog-menu, .goog-menu * { opacity: 0 !important; }';
    document.documentElement.appendChild(hide);
    const vis = () => [...document.querySelectorAll('.goog-menu')].filter((m) => m.getBoundingClientRect().width > 0 && getComputedStyle(m).display !== 'none' && getComputedStyle(m).visibility !== 'hidden');
    const hoverEl = (n) => {
      const r = n.getBoundingClientRect();
      const o = { bubbles: true, cancelable: true, view: window, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 };
      n.dispatchEvent(new MouseEvent('mouseover', o));
      n.dispatchEvent(new MouseEvent('mousemove', o));
    };
    const until = async (f, ms) => { const t = performance.now(); let v; while (!(v = f()) && performance.now() - t < ms) await sleep(16); return v; };
    const rectOf = (id) => { const g = SB.elementFor(id); const r = g && g.getBoundingClientRect(); return r ? r.left + ',' + r.top : ''; };
    const before = watch.map(rectOf);
    try {
      pressEl(mb);
      const top = await until(() => vis()[0], 600);
      const it = top && [...top.querySelectorAll('.goog-menuitem')].find((x) => x.textContent.trim().startsWith(group));
      if (!it || it.getAttribute('aria-disabled') === 'true') { if (top) pressEl(mb); return false; }
      hoverEl(it);
      const item = await until(() => {
        const sub = vis().find((m) => m !== top);
        return sub && [...sub.querySelectorAll('.goog-menuitem')].find((x) => x.textContent.trim().startsWith(label));
      }, 600);
      if (!item || item.getAttribute('aria-disabled') === 'true') { pressEl(mb); return false; }
      pressEl(item);
      SB.tick();
      if (watch.length) await until(() => watch.some((id, i) => rectOf(id) !== before[i]), 800);
      else await sleep(120);
      return true;
    } finally {
      setTimeout(() => hide.remove(), 250);
    }
  }

  // ── Text boxes (1.5) ────────────────────────────────────────────────────
  // A new text box with no padding that grows with its text, and Figma's
  // resizing modes for the selected text boxes (or shapes with text):
  //   Auto width   one line per paragraph: the box is as wide as its
  //                longest line and as tall as its lines. Slides has no
  //                such mode, so we do it: the widest line is measured off
  //                the canvas (the wrapped lines of a paragraph plus the
  //                spaces where it wraps) and the box is resized to it with
  //                Slides' own resize handle (SB.dragHandle: one step, 15
  //                ms, Slides refits the height). Its left, center or right
  //                edge stays put to match the text's alignment.
  //                While you type in one, Slides' frame is kept wide
  //                underneath (no wrapping) and hidden, and our own outline
  //                hugs the text every frame; when you stop, the box is
  //                resized once. Remembered per box on this computer.
  //   Auto height  Slides' "Resize the shape to fit text".
  //   Fixed size   Slides' "Don't resize".
  //   Shrink       Slides' "Shrink text to fit the shape".
  // Modes and padding change through Slides' Format options sheet, driven
  // unseen (SB.openFormatSheet), so each box stays the same object (id,
  // animation, link). A new box is a paste. Props: see slides-bridge.js.
  const FIT_ACT = { textAutoWidth: 'autoWidth', textAutoHeight: 'autoHeight', textFixed: 'fixed', textShrink: 'shrink' };
  const FIT_NAME = { autoWidth: 'Auto width', autoHeight: 'Auto height', fixed: 'Fixed size', shrink: 'Shrink text to fit' };
  const FIT_ICON = { autoWidth: 'textAutoWidth', autoHeight: 'textAutoHeight', fixed: 'textFixed', shrink: 'textShrink' };
  const FIT_CYCLE = ['autoWidth', 'autoHeight', 'fixed'];
  const TEXT_UNIT = 120000; // a text box's frame before its matrix
  const TYPING_ROOM = SB.UNITS_PER_IN * 10; // how much wider the hidden frame is while you type
  const DECK = (location.pathname.match(/\/presentation\/d\/([^/]+)/) || [])[1] || '';
  let autoW = new Set();
  try {
    chrome.storage.local.get('textAutoWidth', (v) => {
      const all = (v && v.textAutoWidth) || {};
      autoW = new Set([...(all[DECK] || []), ...autoW]);
    });
  } catch { /* not in the extension */ }
  function saveAutoW() {
    try {
      chrome.storage.local.get('textAutoWidth', (v) => {
        const all = (v && v.textAutoWidth) || {};
        if (autoW.size) all[DECK] = [...autoW].slice(-500); else delete all[DECK];
        chrome.storage.local.set({ textAutoWidth: all });
      });
    } catch { /* not in the extension */ }
  }
  function textIdsOf(sel) {
    return topIdsOf(sel).filter((id) => {
      const e = entryById(sel, id);
      return !!e && e[0] === 3 && (e[2] === SB.TEXT_BOX || hasRenderedText(id, true));
    });
  }
  function fitOf(e, id) {
    if (!e) return null; // typing in a box not read yet
    const f = Array.isArray(e[4]) ? SB.getProp(e[4], SB.FIT_KEY) : undefined;
    if (f === SB.FIT.grow) return autoW.has(id) ? 'autoWidth' : 'autoHeight';
    return f === SB.FIT.shrink ? 'shrink' : 'fixed';
  }
  function padOf(e) {
    const p = Array.isArray(e[4]) ? SB.getProp(e[4], SB.PAD_KEY) : null;
    return Array.isArray(p) && p.length === 4 ? p : [SB.DEFAULT_PAD, SB.DEFAULT_PAD, SB.DEFAULT_PAD, SB.DEFAULT_PAD];
  }
  const isGrow = (e) => Array.isArray(e[4]) && SB.getProp(e[4], SB.FIT_KEY) === SB.FIT.grow;
  // A box's frame width in page units: text boxes and Slides' own shapes
  // are a 120000-unit square under their matrix, our shapes carry 8/9.
  const frameW = (e) => ((Array.isArray(e[4]) && SB.getProp(e[4], 8)) || TEXT_UNIT) * e[3][0];
  const rotated = (e) => Math.abs(e[3][1]) > 1e-6 || Math.abs(e[3][2]) > 1e-6;
  async function withFormatSheet(fn) {
    const S = await SB.openFormatSheet();
    try {
      if (!S.sheet) throw userError('Couldn’t open Format options');
      S.fitting = await SB.sheetSection(S.sheet, 'Text fitting');
      if (!S.fitting || !SB.fitRadio(SB.FIT.fixed)) throw userError('This object has no text fitting');
      return await fn(S);
    } finally { await S.done(); }
  }
  const nextFrame = () => new Promise((r) => requestAnimationFrame(r));

  // ── Measuring the drawn text
  // Lines come from where the words sit, not from how Slides groups them
  // (letter-spaced text draws every word as a group of its own with the
  // same transform). In drawing order, a word whose middle is more than half
  // its height below the line so far starts a new line; superscript and
  // subscript stay. Screen pixels; `s` is pixels per page unit.
  function textLayout(id) {
    const ctm = SB.pageCTM();
    if (!ctm) return null;
    const s = Math.hypot(ctm[0], ctm[1]);
    const o = SB.apply(ctm, 0, 0);
    const lines = [], gaps = [];
    let cur = null, sample = null;
    textElements(id).forEach((t) => {
      const r = t.getBoundingClientRect();
      if (!r.width || !r.height) return;
      sample = sample || t;
      const p = t.closest('[id*="-paragraph-"]');
      const para = p ? p.id : '';
      const mid = r.top + r.height / 2;
      if (cur && cur.para === para && mid < cur.mid + cur.h / 2) {
        if (r.left - cur.last > 0.5) gaps.push(r.left - cur.last);
        cur.left = Math.min(cur.left, r.left);
        cur.right = Math.max(cur.right, r.right);
        cur.last = r.right;
        cur.h = Math.max(cur.h, r.height);
      } else {
        cur = { para, left: r.left, right: r.right, last: r.right, mid, h: r.height, top: r.top };
        lines.push(cur);
      }
    });
    return { s, o, lines, gaps, sample };
  }
  const wraps = (lines) => new Set(lines.map((l) => l.para)).size < lines.length;
  // The width of a space where a paragraph wraps: the typical gap between
  // words on a line, or the font's space when no line has two words.
  function spacePx(L) {
    if (L.gaps.length) {
      const g = L.gaps.slice().sort((a, b) => a - b);
      return g[Math.floor(g.length / 2)];
    }
    try {
      const cs = getComputedStyle(L.sample);
      const k = L.sample.getScreenCTM();
      const c = document.createElement('canvas').getContext('2d');
      c.font = `${cs.fontStyle} ${cs.fontWeight} ${parseFloat(cs.fontSize) * Math.hypot(k.a, k.b)}px ${cs.fontFamily}`;
      return c.measureText(' ').width;
    } catch { return 0; }
  }
  // The drawn lines in page units (tests and the sheet fallback).
  function drawnLines(id) {
    const L = textLayout(id);
    if (!L) return [];
    return L.lines.map((l) => ({ para: l.para, left: (l.left - L.o.x) / L.s, right: (l.right - L.o.x) / L.s, width: (l.right - l.left) / L.s }));
  }
  // How the text hangs in its frame. Slides gives each paragraph's alignment
  // as prop 12 on a text style entry over its end mark ([17, id, null, i,
  // i+1, [], [12, n]]: 1 left, 2 center, 3 right, 4 justified, which sits
  // left on one line). A box hugging its text has no room to show it, so the
  // data comes first; the drawn lines decide only when it's missing or mixed.
  const ALIGN_OF = { 0: 'left', 1: 'left', 2: 'center', 3: 'right', 4: 'left' };
  function textAlignOf(L, e, sel) {
    const said = new Set();
    (sel || []).forEach((x) => {
      if (x[0] !== 17 || x[1] !== e[1] || !Array.isArray(x[6])) return;
      const n = SB.getProp(x[6], 12);
      if (n !== undefined && ALIGN_OF[n]) said.add(ALIGN_OF[n]);
    });
    if (said.size === 1) return [...said][0];
    return drawnAlignOf(L, e);
  }
  // From the line with the most room.
  function drawnAlignOf(L, e) {
    const pad = padOf(e), left = e[3][4] * L.s + L.o.x, right = (e[3][4] + frameW(e)) * L.s + L.o.x;
    let best = null;
    L.lines.forEach((l) => {
      const gl = l.left - left - pad[3] * L.s, gr = right - pad[1] * L.s - l.right;
      if (!best || gl + gr > best.gl + best.gr) best = { gl, gr };
    });
    if (!best || best.gl + best.gr < 2) return 'left';
    return best.gl <= best.gr * 0.15 ? 'left' : best.gr <= best.gl * 0.15 ? 'right' : 'center';
  }
  // Page units the box needs to hold every paragraph on one line.
  function neededWidth(L, e) {
    const sp = spacePx(L), pad = padOf(e);
    const paras = new Map();
    L.lines.forEach((l) => paras.set(l.para, (paras.get(l.para) || []).concat([l.right - l.left])));
    let widest = 0;
    paras.forEach((ws) => { widest = Math.max(widest, ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1)); });
    return widest / L.s + pad[1] + pad[3]; // resizeTo rounds up to the pixel
  }
  // Resizes the selected box to `w` page units with Slides' handle, keeping
  // the edge its text hangs from.
  // Drags move whole pixels; each is rounded the way that leaves the box at
  // least `w` wide (from the center, a pixel of drag is two of width).
  function resizeTo(e, w, align, L) {
    const dx = (w - frameW(e)) * L.s, up = (v) => Math.ceil(v - 1e-6);
    if (Math.abs(dx) < 0.5) return true;
    if (align === 'right') return SB.dragHandle('left', -up(dx));
    if (align === 'center') return SB.dragHandle('right', up(dx / 2), { alt: true });
    return SB.dragHandle('right', up(dx));
  }

  // ── Auto width: one box, selected on its own
  async function fitWidth(id) {
    let e = entryById(SB.readSelection() || [], id);
    if (!e) return false;
    if (rotated(e)) { notes.add('Auto width leaves rotated boxes as they are'); return false; }
    if (!isGrow(e)) {
      await frozenWhile(null, () => withFormatSheet(async () => { SB.setFitRadio(SB.FIT.grow); }));
      e = entryById(SB.readSelection() || [], id);
      if (!e) return false;
    }
    let L = textLayout(id);
    if (!L || !L.lines.length) return false;
    const align = textAlignOf(L, e, SB.readSelection());
    if (!resizeTo(e, neededWidth(L, e), align, L)) return fitWidthBySheet(id);
    // Slides lays the text out again by the next frame. A wrap left over
    // (a word broken mid-way while the box was narrow) gets a little more.
    // Slides also snaps the edge to other objects' edges and centers (Snap to
    // guides, on by default): a drag that lands within a few px of one ends
    // on it, short of the text, and a 1px nudge snaps back. When a drag
    // leaves the width as it was, the next step is bigger, past the guide.
    let step = 1, w = frameW(e);
    for (let i = 0; i < 4; i++) {
      await nextFrame();
      L = textLayout(id);
      e = entryById(SB.readSelection() || [], id);
      if (!L || !e || !wraps(L.lines)) break;
      if (i && Math.abs(frameW(e) - w) * L.s < 0.5) step = step < 4 ? 4 : 8;
      w = frameW(e);
      if (!resizeTo(e, Math.max(neededWidth(L, e), w + step / L.s), align, L)) break;
    }
    return true;
  }
  // Fallback when Slides' handles can't be found: the sheet's Width and X
  // fields, in whatever unit the account shows (Joe's Work account shows
  // pixels): page units per field unit = frame width over the Width field.
  async function fitWidthBySheet(id) {
    return frozenWhile(null, () => withFormatSheet(async (S) => {
      const sel0 = SB.readSelection() || [];
      const e0 = entryById(sel0, id);
      const L = textLayout(id);
      if (!e0 || !L || !L.lines.length) return false;
      const align = textAlignOf(L, e0, sel0), w0 = frameW(e0), x0 = e0[3][4], w1 = neededWidth(L, e0);
      const size = await SB.sheetSection(S.sheet, 'Size & rotation');
      const field = (label) => SB.sheetField(S.sheet, size, label);
      const fw = field('Width');
      if (!fw) throw userError('Couldn’t find the width field');
      const per = parseFloat(fw.value) > 0 && w0 > 0 ? w0 / parseFloat(fw.value) : SB.UNITS_PER_IN;
      const locked = !!(field('Lock aspect ratio') && field('Lock aspect ratio').checked);
      if (locked) SB.setSheetCheck(field('Lock aspect ratio'), false);
      SB.setSheetNumber(fw, (Math.ceil((w1 / per) * 100) / 100).toFixed(2));
      if (align !== 'left') {
        const fx = SB.sheetField(S.sheet, await SB.sheetSection(S.sheet, 'Position'), 'X');
        const x1 = align === 'center' ? x0 + w0 / 2 - w1 / 2 : x0 + w0 - w1;
        if (fx && fx.value !== '') SB.setSheetNumber(fx, (parseFloat(fx.value) + (x1 - x0) / per).toFixed(2));
      }
      if (locked) SB.setSheetCheck(SB.sheetField(S.sheet, await SB.sheetSection(S.sheet, 'Size & rotation'), 'Lock aspect ratio'), true);
      return true;
    }));
  }
  async function applyFit(ids, mode) {
    touched = true;
    if (mode === 'autoWidth') {
      // One sheet visit sets resize-to-fit on every box that needs it.
      const sel = SB.readSelection() || [];
      if (ids.some((id) => { const e = entryById(sel, id); return e && !isGrow(e); })) {
        await frozenWhile(null, () => withFormatSheet(async () => { SB.setFitRadio(SB.FIT.grow); }));
      }
      for (const id of ids) {
        if (ids.length > 1) await selectIds([id]);
        await fitWidth(id);
      }
      if (ids.length > 1) await selectIds(ids);
    } else {
      await frozenWhile(null, () => withFormatSheet(async () => {
        SB.setFitRadio(mode === 'shrink' ? SB.FIT.shrink : mode === 'fixed' ? SB.FIT.fixed : SB.FIT.grow);
      }));
    }
    ids.forEach((id) => (mode === 'autoWidth' ? autoW.add(id) : autoW.delete(id)));
    saveAutoW();
  }
  function textFitOp(mode) {
    return run('text fit', async () => {
      await outOfText();
      const sel = SB.readSelection();
      const ids = textIdsOf(sel);
      if (!ids.length) throw userError('Select a text box first');
      if (mode === 'cycle') {
        const cur = fitOf(entryById(sel, ids[0]), ids[0]);
        mode = FIT_CYCLE[(FIT_CYCLE.indexOf(cur) + 1) % FIT_CYCLE.length];
      }
      await applyFit(ids, mode);
      notes.add(FIT_NAME[mode]);
      toastNotes();
    });
  }
  function noPaddingOp() {
    return run('text padding', async () => {
      await outOfText();
      const ids = textIdsOf(SB.readSelection());
      if (!ids.length) throw userError('Select a text box first');
      touched = true;
      await frozenWhile(null, () => withFormatSheet(async (S) => {
        [['Top'], ['Bottom'], ['Left', true], ['Right', true]].forEach(([label, last]) => {
          const f = SB.sheetField(S.sheet, S.fitting, label, last);
          if (f && parseFloat(f.value) !== 0) SB.setSheetNumber(f, '0');
        });
      }));
      // An auto-width box hugs its text again without the padding.
      const aw = ids.filter((id) => autoW.has(id));
      for (const id of aw) {
        if (ids.length > 1) await selectIds([id]);
        await nextFrame();
        await fitWidth(id);
      }
      if (aw.length && ids.length > 1) await selectIds(ids);
    });
  }

  // ── New text box: click (or press) where it goes. It's pasted with no
  // padding, resize-to-fit and Slides' own text box style (18 pt, theme
  // color 3, theme font), wide enough to type into without wrapping, and
  // opened for typing with its placeholder selected; the outline hugs the
  // text while you type and the box fits it when you stop.
  let placing = null;
  const freshWide = new Set();
  async function textNewOp() {
    if (placing) { placing.cancel(); return; }
    if (editingText()) { SB.focusTextbox(); SB.pressKey('Escape'); await sleep(60); }
    const v = SB.visibleWorkspaceRect();
    const ov = el('div', { class: 'tplace', role: 'presentation' });
    Object.assign(ov.style, { left: v.left + 'px', top: v.top + 'px', width: (v.right - v.left) + 'px', height: (v.bottom - v.top) + 'px' });
    const box = el('div', { class: 'tbox' });
    root.append(ov, box);
    rk.setOn('textNew', true);
    toast('Click to type · drag for a fixed size · Esc cancels', 5000);
    const docs = () => { const d = [document]; try { const f = SB.iframe(); if (f && f.contentDocument) d.push(f.contentDocument); } catch { /* cross-origin */ } return d; };
    const onKey = (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); cancel(); } };
    const cancel = () => {
      ov.remove();
      box.remove();
      docs().forEach((d) => d.removeEventListener('keydown', onKey, true));
      rk.setOn('textNew', false);
      if (hint) hint.classList.remove('show');
      placing = null;
    };
    docs().forEach((d) => d.addEventListener('keydown', onKey, true));
    // As in Figma: a click makes an auto width box, a drag a box of exactly
    // that size (fixed), and a click on existing text edits it there.
    let down = null;
    const rectOf = (e) => ({ x: Math.min(down.x, e.clientX), y: Math.min(down.y, e.clientY), w: Math.abs(e.clientX - down.x), h: Math.abs(e.clientY - down.y) });
    const dragged = (r) => r.w >= 4 || r.h >= 4;
    ov.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return;
      e.preventDefault(); e.stopPropagation();
      down = { x: e.clientX, y: e.clientY };
      try { ov.setPointerCapture(e.pointerId); } catch { /* synthetic */ }
    });
    ov.addEventListener('pointermove', (e) => {
      if (!down) return;
      const r = rectOf(e);
      if (!dragged(r)) { box.style.display = 'none'; return; }
      Object.assign(box.style, { display: 'block', left: r.x + 'px', top: r.y + 'px', width: r.w + 'px', height: r.h + 'px' });
    });
    ov.addEventListener('pointerup', (e) => {
      if (!down) return;
      e.preventDefault(); e.stopPropagation();
      const r = rectOf(e), at = down;
      down = null;
      cancel();
      if (dragged(r)) { placeTextBox(at, r); return; }
      const hit = textObjectAt(at.x, at.y);
      if (hit) SB.dblclickAt(at.x, at.y);
      else placeTextBox(at);
    });
    placing = { cancel };
  }
  // The object with text under a point, if any (the text tool edits it).
  function textObjectAt(x, y) {
    const page = SB.currentPageGroup();
    let n = document.elementFromPoint(x, y);
    while (n && n !== page && n !== document.body) {
      if (n.id && n.id.startsWith('editor-') && !/-paragraph-|-bg$/.test(n.id) && n.parentNode === page) {
        const id = n.id.slice('editor-'.length);
        if (!hasRenderedText(id, true)) return null;
        // On the text itself, as in Figma: the empty part of a box (and an
        // empty placeholder, whose prompt Slides draws as text) gets a new
        // box instead (seen live: a click low in an empty body placeholder
        // typed into it).
        const pad = 6;
        const onText = [...n.querySelectorAll('[id*="-paragraph-"]')].some((p) => {
          const r = p.getBoundingClientRect();
          return r.width > 0 && x >= r.left - pad && x <= r.right + pad && y >= r.top - pad && y <= r.bottom + pad;
        });
        return onText ? id : null;
      }
      n = n.parentNode;
    }
    return null;
  }
  // A new box is pasted holding one invisible character in Slides' own text
  // box style (18 pt, theme color 3, theme font), with no padding; Enter
  // opens it with that character selected and Backspace leaves it empty with
  // the caret in it, keeping the style (Slides won't take an empty paste).
  // Auto width boxes are pasted 10 in wide so nothing wraps while you type;
  // a box left empty is deleted when you leave it, as in Figma.
  const fresh = new Set();
  // The slide before each new box went in: leaving the box the first time
  // makes the box, its text and its fit one change, so one ⌘Z takes the
  // whole box away, as in Figma, never back to the wide box we typed into.
  const bornFrom = new Map();
  function placeTextBox(at, rect) {
    return run('new text box', async () => {
      const before = SB.slideSig();
      const ctm = SB.pageCTM();
      const inv = ctm && SB.matInv(ctm);
      if (!inv) throw userError('Open a slide first');
      const s = Math.hypot(ctm[0], ctm[1]);
      const fixed = !!rect;
      const p0 = SB.apply(inv, fixed ? rect.x : at.x, fixed ? rect.y : at.y);
      const id = SB.newId();
      const text = '​';
      const m = fixed
        ? [Math.max(rect.w, 8) / s / TEXT_UNIT, 0, 0, Math.max(rect.h, 8) / s / TEXT_UNIT, Math.round(p0.x), Math.round(p0.y)]
        : [TYPING_ROOM / TEXT_UNIT, 0, 0, 0.05, Math.round(p0.x), Math.round(p0.y)];
      const ents = [
        [3, id, SB.TEXT_BOX, m, [SB.FIT_KEY, fixed ? SB.FIT.fixed : SB.FIT.grow, SB.ANCHOR_KEY, 0, SB.PAD_KEY, [0, 0, 0, 0]]],
        [15, id, null, 0, text],
        [17, id, null, 0, text.length + 1, [], [4, [null, 3], 6, 18]],
      ];
      touched = true;
      const putBack = viewScroll();
      { const c = document.getElementById('workspace-container'); pinNext = c ? { x: c.scrollLeft, y: c.scrollTop } : null; }
      if (!fixed) liveStart(null, false); // the wide new box's frame is never seen
      SB.paste(ents, ents);
      const sel = await SB.waitForSelection((x) => x.some((o) => o[0] === 3 && o[2] === SB.TEXT_BOX));
      const made = sel && topIdsOf(sel)[0];
      if (!made) { liveStop(); throw userError('Slides didn’t take the new text box'); }
      fresh.add(made);
      if (before) bornFrom.set(made, before);
      if (!fixed) {
        liveStart(made, false);
        autoW.add(made);
        saveAutoW();
        freshWide.add(made);
      }
      SB.focusTextbox();
      SB.pressKey('Enter'); // opens it with the character selected
      SB.pressKey('Backspace'); // and leaves it empty, caret in place
      putBack();
      await nextFrame();
      putBack();
    });
  }
  // Leaving a new box empty deletes it. It's still selected (Escape, or a
  // click off caught below), so Delete takes it.
  function isEmptyBox(id) { return !!SB.elementFor(id) && !hasRenderedText(id, true); }
  function removeEmpty(id) {
    return run('empty text box', async () => {
      liveStop();
      if (sameSet(topIdsOf(SB.readSelection()), [id])) {
        SB.focusTextbox();
        SB.pressKey('Delete');
        autoW.delete(id);
        saveAutoW();
      }
    });
  }

  // ── Typing in an auto width box
  // Which box is being edited: while you type, Slides' selection layer
  // still draws that box's frame; the object whose top-left matches it is
  // the one (every box keeps a hidden caret, so carets don't tell).
  function editedObjectId() {
    const page = SB.currentPageGroup();
    const fr = SB.selectionFrame();
    if (!page || !fr) return null;
    let best = null, bestD = 6;
    page.querySelectorAll(':scope > g[id^="editor-"]').forEach((g) => {
      if (g.id.endsWith('-bg')) return; // (a new box being typed into can be empty)
      const r = g.getBoundingClientRect();
      const d = Math.abs(r.left - fr.left) + Math.abs(r.top - fr.top);
      if (d < bestD) { bestD = d; best = g.id.slice('editor-'.length); }
    });
    return best;
  }
  function caretPoint(id) {
    const g = SB.elementFor(id);
    const c = g && [...g.querySelectorAll('.docs-text-ui-cursor-blink')].map((n) => n.getBoundingClientRect()).find((r) => r.height > 2);
    return c ? { x: c.left + c.width / 2, y: c.top + c.height / 2 } : null;
  }
  // The outline: drawn over Slides' (hidden) frame, as wide as the text plus
  // padding, as tall as Slides' frame. Slides draws two frames: the selection
  // layer's (blue, with handles; the #workspace SVG that isn't the page's)
  // and, while you type, a light one in the box's own group (#8ab4f8). Both
  // are hidden by a stylesheet rule, not per frame, so a redraw of Slides'
  // can't show them for a frame. The rule goes up before the box is made
  // wide (a new box, a widen) and comes down only after the fit lands, so
  // the wide frame is never seen; the outline stays up through it all.
  // While you type (live.typing) the outline takes in the caret and the view
  // stays where it was: Slides scrolls to bring the hidden wide frame into
  // view, and that scroll is undone as long as the caret stays in sight. A
  // wheel or trackpad scroll of yours moves the pin.
  const LAYER_HIDE = '#workspace > svg:not(:has(g[id$="-bg"])) { visibility: hidden !important; }';
  const live = { id: null, raf: 0, box: null, pad: null, hide: null, pin: null, typing: false, until: 0, entering: false };
  let pinNext = null;
  function holdView() {
    const c = document.getElementById('workspace-container');
    if (!c || !live.pin) return;
    if (c.scrollLeft === live.pin.x && c.scrollTop === live.pin.y) return;
    // Between steps (a box wide underneath, no caret) the view simply stays.
    if (!live.typing) { c.scrollLeft = live.pin.x; c.scrollTop = live.pin.y; return; }
    const v = SB.visibleWorkspaceRect(), cp = caretPoint(live.id);
    const dx = c.scrollLeft - live.pin.x, dy = c.scrollTop - live.pin.y;
    if (cp && cp.x + dx > v.left + 16 && cp.x + dx < v.right - 16 && cp.y + dy > v.top + 16 && cp.y + dy < v.bottom - 16) {
      c.scrollLeft = live.pin.x;
      c.scrollTop = live.pin.y;
    } else live.pin = { x: c.scrollLeft, y: c.scrollTop };
  }
  let wheelAt = 0;
  document.addEventListener('wheel', () => {
    wheelAt = performance.now();
    const c = document.getElementById('workspace-container');
    if (live.pin && c) requestAnimationFrame(() => { if (live.pin) live.pin = { x: c.scrollLeft, y: c.scrollTop }; });
  }, { capture: true, passive: true });
  // Slides' own scrolls are undone in the scroll event, which runs before the
  // frame is painted; undone in the next rAF instead, one frame went out at
  // the scrolled position and the slide jumped. Your own scrolling is left be.
  document.addEventListener('scroll', (e) => {
    if (live.pin && e.target && e.target.id === 'workspace-container' && performance.now() - wheelAt > 200) holdView();
  }, true);
  function liveDraw() {
    live.raf = 0;
    if (!live.hide) return;
    // A veil left up by a step that didn't finish comes down by itself.
    if (!live.typing && !busy && performance.now() > live.until) { liveStop(); return; }
    holdView();
    if (live.id) {
      const fr = SB.selectionFrame();
      const g = SB.elementFor(live.id);
      if (fr && g) {
        const s = (SB.pageCTM() || [1])[0];
        let l = Infinity, r = -Infinity;
        textElements(live.id).forEach((t) => { const b = t.getBoundingClientRect(); if (b.width) { l = Math.min(l, b.left); r = Math.max(r, b.right); } });
        const c = live.typing && caretPoint(live.id);
        if (c) { l = Math.min(l, c.x - 1); r = Math.max(r, c.x + 1); }
        if (l < r) {
          const pad = live.pad || [0, 0, 0, 0];
          Object.assign(live.box.style, { display: 'block', left: (l - pad[3] * s) + 'px', top: fr.top + 'px', width: (r - l + (pad[1] + pad[3]) * s) + 'px', height: fr.height + 'px' });
        }
      }
    }
    live.raf = requestAnimationFrame(liveDraw);
  }
  // Hides Slides' frames (and draws the outline once the box is known).
  // typing: follow the caret and hold the view; otherwise the veil holds for
  // the step in hand (or 3 s at most).
  function liveStart(id, typing = true) {
    if (!live.hide) {
      live.hide = document.createElement('style');
      document.head.append(live.hide);
    }
    if (id && id !== live.id) {
      const e = entryById(SB.readSelection() || [], id);
      live.pad = e ? padOf(e) : null;
    }
    if (id) live.id = id;
    // Before the box is known (a paste on its way), every box's light frame.
    const light = live.id ? `[id="editor-${String(live.id).replace(/["\\]/g, '')}"]` : 'g[id^="editor-"]';
    live.hide.textContent = `${LAYER_HIDE} ${light} path[stroke="#8ab4f8"] { visibility: hidden !important; }`;
    if (live.id && !live.box) { live.box = el('div', { class: 'tlive' }); root.append(live.box); }
    // The view is held from the first step to the last: the pin is taken
    // once (before a paste or a widen, when pinNext says where) and kept.
    if (!live.pin) {
      const c = document.getElementById('workspace-container');
      live.pin = pinNext || (c ? { x: c.scrollLeft, y: c.scrollTop } : null);
    }
    pinNext = null;
    live.typing = typing;
    if (typing && live.id) catcherStart(live.id);
    live.until = performance.now() + 3000;
    if (!live.raf) liveDraw();
  }
  function liveStop() {
    if (live.raf) cancelAnimationFrame(live.raf);
    live.raf = 0;
    if (live.pin && !live.typing) holdView(); // once more, as the veil comes down
    if (live.box) live.box.remove();
    if (live.hide) live.hide.remove();
    live.box = live.hide = live.pin = null;
    live.id = null;
    live.typing = false;
  }
  // Editing an auto width box that's already fitted: make Slides' frame
  // wide underneath first, so nothing wraps while you type. The resize ends
  // editing, so it's done the moment editing starts and editing is picked
  // up again with a double-click at the caret.
  // Slides scrolls its workspace to show a frame made wider than the view;
  // the view is put back so nothing moves (and the caret point still holds).
  function viewScroll() {
    const c = document.getElementById('workspace-container');
    if (!c) return () => {};
    const x = c.scrollLeft, y = c.scrollTop;
    return () => { if (c.scrollLeft !== x) c.scrollLeft = x; if (c.scrollTop !== y) c.scrollTop = y; };
  }
  const mouse = { down: false };
  document.addEventListener('pointerdown', () => { mouse.down = true; }, true);
  document.addEventListener('pointerup', () => { mouse.down = false; }, true);
  function widenForTyping(id) {
    return run('text typing room', async () => {
      live.entering = true;
      try {
        for (let i = 0; i < 40 && mouse.down; i++) await sleep(15);
        await nextFrame(); // as when editing ends: let Slides finish entering
        const at = caretPoint(id);
        liveStart(id, false); // the widened frame is never seen
        const putBack = viewScroll();
        SB.focusTextbox();
        SB.pressKey('Escape');
        // Slides takes a moment to finish leaving the text. The widen is
        // checked, and tried once more if it didn't take.
        for (let attempt = 0; attempt < 2; attempt++) {
          await sleep(attempt ? 80 : 30);
          await nextFrame();
          const sel = SB.readSelection() || [];
          const e = entryById(sel, id);
          const L = textLayout(id);
          if (!e || !L || !L.lines.length || rotated(e)) break;
          const w0 = frameW(e);
          resizeTo(e, w0 + TYPING_ROOM, textAlignOf(L, e, sel), L);
          await nextFrame();
          const e1 = entryById(SB.readSelection() || [], id);
          if (!e1 || frameW(e1) > w0 + TYPING_ROOM / 2) break;
        }
        putBack();
        const t = at || (() => { const L2 = textLayout(id); const l = L2 && L2.lines[L2.lines.length - 1]; return l ? { x: l.right - 1, y: l.mid } : null; })();
        if (t) SB.dblclickAt(t.x, t.y);
        for (let i = 0; i < 20 && !editingText(); i++) await sleep(15);
        putBack();
      } finally { live.entering = false; }
      if (editingText()) { editId = id; liveStart(id); } else liveStop();
    });
  }
  // Fitting when editing ends.
  function refitAfterEdit(id, tries = 0, born = null) {
    if (busy) {
      if (tries < 40) return new Promise((done) => setTimeout(() => done(refitAfterEdit(id, tries + 1, born)), 50));
      if (!live.typing) liveStop();
      return;
    }
    return run('text fit', async () => {
      if (born) SB.macroFrom(born, () => !SB.elementFor(id));
      try { await refitNow(id); } finally { if (!live.typing) liveStop(); }
    });
  }
  async function refitNow(id) {
    {
      // Editing ends inside Slides' own key or click handling; Slides
      // finishes leaving the text a moment later.
      await sleep(30);
      await nextFrame();
      const before = topIdsOf(SB.readSelection());
      if (!sameSet(before, [id]) && !(await selectIds([id]))) return;
      const e = entryById(SB.readSelection() || [], id);
      if (!e || !isGrow(e)) { autoW.delete(id); saveAutoW(); return; }
      const putBack = viewScroll();
      await fitWidth(id);
      putBack();
      if (!sameSet(before, [id])) {
        if (before.length) await selectIds(before);
        else { SB.focusTextbox(); SB.pressKey('Escape'); }
      }
    }
  }
  // ── Clicking off, as in Figma
  // While you type in a new box or an auto width one, a click on the canvas
  // anywhere outside the text ends editing; the box is fitted (or deleted,
  // if it's still empty) and then the click is given to whatever is under
  // it. Without this, Slides would keep a click inside the hidden wide frame
  // in the box. A transparent layer over the canvas, around the text, takes
  // those clicks; the toolbar and menus are outside it, wheel scrolling is
  // passed on.
  const catcher = { id: null, raf: 0, parts: [], click: null, until: 0 };
  function catcherStart(id) {
    if (catcher.id === id && catcher.parts.length) return;
    catcherStop();
    catcher.id = id;
    catcher.parts = [0, 1, 2, 3].map(() => {
      const d = el('div', { class: 'tcatch' });
      d.addEventListener('pointerdown', catcherDown, true);
      d.addEventListener('wheel', (e) => {
        if (e.ctrlKey) return;
        const c = document.getElementById('workspace-container');
        if (c) { c.scrollLeft += e.deltaX; c.scrollTop += e.deltaY; }
        e.preventDefault();
      }, { passive: false });
      d.addEventListener('contextmenu', (e) => e.preventDefault());
      root.append(d);
      return d;
    });
    catcherDraw();
  }
  function catcherStop() {
    if (catcher.raf) cancelAnimationFrame(catcher.raf);
    catcher.raf = 0;
    catcher.parts.forEach((d) => d.remove());
    catcher.parts = [];
    catcher.id = null;
  }
  // Around the text: our outline while it's up, else Slides' own frame (a
  // fixed box shows its real size).
  function catcherDraw() {
    catcher.raf = 0;
    if (!catcher.id) return;
    if (!editingText() && !live.entering) { catcherStop(); return; }
    const v = SB.visibleWorkspaceRect();
    const lb = live.id === catcher.id && live.box && live.box.style.display === 'block' ? live.box.getBoundingClientRect() : null;
    const fr = lb || SB.selectionFrame();
    if (fr) {
      const p = 4, l = Math.max(v.left, fr.left - p), r = Math.min(v.right, fr.right + p), t = Math.max(v.top, fr.top - p), b = Math.min(v.bottom, fr.bottom + p);
      const set = (d, x0, y0, x1, y1) => Object.assign(d.style, { display: x1 > x0 && y1 > y0 ? 'block' : 'none', left: x0 + 'px', top: y0 + 'px', width: Math.max(0, x1 - x0) + 'px', height: Math.max(0, y1 - y0) + 'px' });
      set(catcher.parts[0], v.left, v.top, v.right, t);
      set(catcher.parts[1], v.left, b, v.right, v.bottom);
      set(catcher.parts[2], v.left, t, l, b);
      set(catcher.parts[3], r, t, v.right, b);
    }
    catcher.raf = requestAnimationFrame(catcherDraw);
  }
  function catcherDown(e) {
    e.preventDefault();
    e.stopPropagation();
    catcher.click = { x: e.clientX, y: e.clientY, button: e.button, shiftKey: e.shiftKey, metaKey: e.metaKey, ctrlKey: e.ctrlKey };
    catcher.until = performance.now() + 1500;
    catcherStop();
    SB.focusTextbox();
    SB.pressKey('Escape'); // editing ends; checkEdit fits or deletes, then replays
    setTimeout(replayClick, 1500); // in case nothing else does
  }
  // The caught click, given to whatever is under it now. If the button is
  // still held, the real release follows on its own.
  function replayClick() {
    const c = catcher.click;
    if (!c) return;
    catcher.click = null;
    if (c.button !== 0) return;
    const fire = (type, buttons, detail = 1) => {
      const t = document.elementFromPoint(c.x, c.y) || document.body;
      const o = { bubbles: true, cancelable: true, composed: true, clientX: c.x, clientY: c.y, button: 0, buttons, detail, view: window, shiftKey: c.shiftKey, metaKey: c.metaKey, ctrlKey: c.ctrlKey };
      t.dispatchEvent(new (type.startsWith('pointer') ? PointerEvent : MouseEvent)(type, o));
    };
    fire('pointerdown', 1); fire('mousedown', 1);
    if (!mouse.down) { fire('pointerup', 0); fire('mouseup', 0); fire('click', 0); }
  }

  let editId = null;
  function checkEdit() {
    if (live.entering || placing || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
    const editing = editingText();
    if (editing && !editId) {
      editId = editedObjectId();
      if (editId && fresh.has(editId)) catcherStart(editId);
      if (!editId || !autoW.has(editId)) return;
      if (freshWide.delete(editId)) { liveStart(editId); return; }
      const e = entryById(SB.readSelection() || [], editId);
      if (e && rotated(e)) return;
      widenForTyping(editId);
    } else if (!editing && editId) {
      const id = editId;
      editId = null;
      catcherStop();
      // A new box left empty goes, as in Figma. Once typed into, it's an
      // ordinary box.
      const born = fresh.delete(id) ? bornFrom.get(id) : null;
      bornFrom.delete(id);
      if (born && isEmptyBox(id)) {
        Promise.resolve(removeEmpty(id)).then(replayClick);
        return;
      }
      if (born && !(live.id === id || autoW.has(id))) SB.addMacroFrom('new text', born, () => !SB.elementFor(id));
      const was = live.id === id;
      if ((was || autoW.has(id)) && SB.elementFor(id)) {
        // The box is still wide: Slides' frame stays hidden and the outline
        // stays on the text until the fit lands.
        if (was) liveStart(id, false);
        Promise.resolve(refitAfterEdit(id, 0, born)).then(replayClick);
      } else { liveStop(); replayClick(); }
    }
  }
  // Slides adds its text handles to #workspace when editing starts and takes
  // them away when it ends: watch for that rather than poll.
  let editWatch = null;
  function watchEditing() {
    const ws = document.getElementById('workspace');
    if (!ws || editWatch) return;
    editWatch = new MutationObserver(() => { if (autoW.size) checkEdit(); });
    editWatch.observe(ws, { childList: true });
  }
  setInterval(() => { watchEditing(); if (autoW.size && !busy) checkEdit(); }, 400);

  // ── Slides' handles do what Figma's do
  // Dragging a side (or corner) handle of an auto width box sets its width,
  // so it becomes auto height: we stop fitting it. A double-click on the
  // frame's left or right edge (or a corner) sets auto width; on its top or
  // bottom edge, auto height. (Slides does nothing with a double-click on
  // its handles.) Only real pointer events count: our own drags are
  // synthetic.
  function frameEdgeAt(x, y, handlesOnly) {
    const layer = SB.selectionLayer(), fr = SB.selectionFrame();
    if (!layer || !fr) return null;
    const near = (a, b) => Math.abs(a - b) <= 7;
    const atL = near(x, fr.left), atR = near(x, fr.right), atT = near(y, fr.top), atB = near(y, fr.bottom);
    const inX = x > fr.left - 7 && x < fr.right + 7, inY = y > fr.top - 7 && y < fr.bottom + 7;
    if ((atL || atR) && (atT || atB)) return 'corner';
    if (handlesOnly) {
      const midY = near(y, fr.top + fr.height / 2) || Math.abs(y - (fr.top + fr.height / 2)) <= 12;
      const midX = Math.abs(x - (fr.left + fr.width / 2)) <= 12;
      if ((atL || atR) && midY) return atL ? 'left' : 'right';
      if ((atT || atB) && midX) return atT ? 'top' : 'bottom';
      return null;
    }
    if ((atL || atR) && inY) return atL ? 'left' : 'right';
    if ((atT || atB) && inX) return atT ? 'top' : 'bottom';
    return null;
  }
  const inLayer = (t) => { const l = SB.selectionLayer(); return !!l && !!t && l.contains(t); };
  let userResize = null;
  document.addEventListener('pointerdown', (e) => {
    userResize = null;
    if (!e.isTrusted || e.button !== 0 || busy || !autoW.size || !inLayer(e.target)) return;
    const edge = frameEdgeAt(e.clientX, e.clientY, true);
    if (!edge || edge === 'top' || edge === 'bottom') return;
    const sel = SB.readSelection() || [];
    const ids = textIdsOf(sel);
    if (ids.length !== 1 || !autoW.has(ids[0])) return;
    userResize = { id: ids[0], w0: frameW(entryById(sel, ids[0])) };
  }, true);
  document.addEventListener('pointerup', (e) => {
    const r = userResize;
    userResize = null;
    if (!r || !e.isTrusted) return;
    setTimeout(async () => {
      await nextFrame();
      const e1 = entryById(SB.readSelection() || [], r.id);
      const ctm = SB.pageCTM();
      if (!e1 || !ctm || Math.abs(frameW(e1) - r.w0) * Math.hypot(ctm[0], ctm[1]) < 1) return;
      autoW.delete(r.id);
      saveAutoW();
      refreshSelection();
      toast(FIT_NAME.autoHeight, 1500);
    }, 40);
  }, true);
  document.addEventListener('dblclick', (e) => {
    if (!e.isTrusted || busy || !inLayer(e.target)) return;
    const edge = frameEdgeAt(e.clientX, e.clientY, false);
    if (!edge) return;
    if (textIdsOf(SB.readSelection() || []).length !== 1) return;
    textFitOp(edge === 'top' || edge === 'bottom' ? 'autoHeight' : 'autoWidth');
  }, true);

  // ── Text pill (1.5): size, line height, letter spacing, padding, fit ───
  // A small pill just above the selected text box, in the extension's pill
  // style. No apply button: a value lands when you press Enter, leave the
  // field or let go of a scrub (drag a field's icon sideways). Each value is
  // written through Slides' own control (the font size box, Format › Line &
  // paragraph spacing › Custom spacing, Format › Text › Letter spacing ›
  // Custom spacing, the Format options padding fields), so every change is
  // one ordinary undo step. Auto-width boxes are fitted again afterward.
  // Data: size = prop 6 on the style runs, letter spacing = 72 [0, pt],
  // line spacing = 11 (percent) on each paragraph's end mark, padding = 53.
  const PILL_FIELDS = [
    { key: 'size', tip: 'Font size', unit: 'pt', step: 1, per: 0.25, min: 1, max: 400, icon: [['M2.5 4h8v1.75H7.4V16H5.6V5.75H2.5Z'], ['M11.5 9h6.5v1.5h-2.5V16H14v-5.5h-2.5Z']] },
    { key: 'line', tip: 'Line height', unit: '×', step: 0.05, per: 0.01, min: 0.5, max: 4, icon: [['M3 3.5h14V5H3Zm0 11.5h14v1.5H3Z'], ['M10 6.5l2.6 2.6h-1.85v1.8h1.85L10 13.5l-2.6-2.6h1.85V9.1H7.4Z']] },
    { key: 'spacing', tip: 'Letter spacing', unit: 'pt', step: 0.5, per: 0.1, min: -20, max: 100, icon: [['M2.5 4h1.5v12H2.5Zm13.5 0h1.5v12H16Z'], ['M10 4.5l3.4 9.5h-1.6l-.7-2.1H8.9L8.2 14H6.6Zm-.7 6h1.4L10 8.1Z']] },
    { key: 'pad', tip: 'Padding (all sides)', unit: 'in', step: 0.01, per: 0.002, min: 0, max: 2, icon: [['M3 3h14v14H3Zm1.5 1.5v11h11v-11Z', { 'fill-rule': 'evenodd' }], ['M7.5 7.5h5v5h-5Z', { opacity: '.5' }]] },
  ];
  const H_ALIGN = [['left', 'Left', 'alignTextLeft', 1], ['center', 'Center', 'alignTextCenter', 2], ['right', 'Right', 'alignTextRight', 3], ['justify', 'Justified', 'alignTextJustify', 4]];
  const V_ALIGN = [['top', 'Top', 'anchorTop', 0], ['middle', 'Middle', 'anchorMiddle', 1], ['bottom', 'Bottom', 'anchorBottom', 2]];
  const CASES = [['upper', 'UPPERCASE', 'AA'], ['lower', 'lowercase', 'aa'], ['title', 'Title Case', 'Aa']];
  const PILL_FITS = [['textAutoWidth', 'autoWidth', 'Auto width'], ['textAutoHeight', 'autoHeight', 'Auto height'], ['textFixed', 'fixed', 'Fixed size'], ['textShrink', 'shrink', 'Shrink text on overflow (Slides’ default for titles)']];
  let textPill = null;
  let pillPinned = false;
  try { chrome.storage.local.get('textPillOpen', (v) => { pillPinned = !!(v && v.textPillOpen); }); } catch { /* storage unavailable */ }
  const savePill = () => { try { chrome.storage.local.set({ textPillOpen: pillPinned }); } catch { /* storage unavailable */ } };

  // The selected text boxes' values, or null where they differ.
  function textStyleOf(sel, ids) {
    const one = (vals) => (vals.length && vals.every((v) => v === vals[0]) ? vals[0] : null);
    const runs = (sel || []).filter((x) => x[0] === 17 && ids.includes(x[1]) && Array.isArray(x[6]));
    const sizes = runs.map((x) => SB.getProp(x[6], 6)).filter((v) => v !== undefined);
    const lines = runs.map((x) => SB.getProp(x[6], 11)).filter((v) => v !== undefined).map((v) => Math.round(v) / 100);
    const tracks = runs.filter((x) => SB.getProp(x[6], 6) !== undefined).map((x) => { const t = SB.getProp(x[6], 72); return Array.isArray(t) ? t[1] : 0; });
    const pads = ids.map((id) => { const e = entryById(sel, id); return e ? padOf(e) : null; }).filter(Boolean);
    const padIn = pads.map((p) => (p.every((v) => v === p[0]) ? Math.round(p[0] / SB.UNITS_PER_IN * 100) / 100 : NaN));
    // Alignment: 12 on each paragraph's end mark (absent = left), anchor 44
    // on the box (absent = top).
    const hs = runs.map((x) => SB.getProp(x[6], 12)).filter((v) => v !== undefined).map((v) => (H_ALIGN.find((h) => h[3] === v) || H_ALIGN[0])[0]);
    const vs = ids.map((id) => { const e = entryById(sel, id); const a = e && Array.isArray(e[4]) ? SB.getProp(e[4], SB.ANCHOR_KEY) : undefined; return (V_ALIGN.find((v) => v[3] === a) || V_ALIGN[0])[0]; });
    return {
      hAlign: hs.length ? one(hs) : 'left',
      vAlign: one(vs),
      size: one(sizes),
      line: lines.length ? one(lines) : 1,
      spacing: one(tracks),
      pad: padIn.some((v) => Number.isNaN(v)) ? null : one(padIn),
    };
  }

  function toggleTextPill() {
    if (textPill) { pillPinned = false; savePill(); closeTextPill(); return; }
    pillPinned = true; savePill();
    openTextPill();
  }
  function closeTextPill() {
    if (!textPill) return;
    textPill.node.remove();
    textPill.pops.forEach((p) => p.fly.remove());
    window.removeEventListener('pointerdown', textPill.offFly, true);
    textPill = null;
    rk.setOn('textPill', false);
  }
  // A field as wide as its number, so the unit sits right after it.
  function fitInput(inp) { inp.style.width = Math.max(1.2, (inp.value || inp.placeholder || '').length + 0.3) + 'ch'; }
  // Scrubbing the size: the text scales on the slide as you drag (a preview
  // drawn over Slides' own; the real change lands on release).
  function previewSize(ids, k) {
    ids.forEach((id) => {
      const g = SB.elementFor(id);
      if (!g) return;
      const paras = [...document.querySelectorAll('[id^="editor-' + id + '-paragraph-"]')];
      if (!paras.length) return;
      if (k === null) { paras.forEach((p) => { p.style.transform = ''; p.style.transformOrigin = ''; p.style.transformBox = ''; }); return; }
      if (!g._pv) {
        // Around the text's top edge, on the side it's aligned to.
        let x0 = Infinity, x1 = -Infinity, y0 = Infinity;
        paras.forEach((p) => { try { const b = p.getBBox(); x0 = Math.min(x0, b.x); x1 = Math.max(x1, b.x + b.width); y0 = Math.min(y0, b.y); } catch { /* not drawn */ } });
        const st = textStyleOf(selCache.get(id) || [], [id]);
        g._pv = { x: st.hAlign === 'center' ? (x0 + x1) / 2 : st.hAlign === 'right' ? x1 : x0, y: y0 };
      }
      paras.forEach((p) => { p.style.transformBox = 'view-box'; p.style.transformOrigin = g._pv.x + 'px ' + g._pv.y + 'px'; p.style.transform = 'scale(' + k + ')'; });
    });
    if (k === null) ids.forEach((id) => { const g = SB.elementFor(id); if (g) delete g._pv; });
  }
  function openTextPill() {
    if (textPill) return;
    const fields = new Map();
    const node = el('div', { class: 'tpill', role: 'toolbar', 'aria-label': 'Text' });
    const fitBtns = new Map();
    PILL_FIELDS.forEach((f, i) => {
      const inp = el('input', { type: 'number', step: 'any', inputmode: 'decimal', 'aria-label': f.tip });
      const grip = el('span', { class: 'grip', 'data-tip': f.tip + ' · drag sideways to change' }, icon(f.icon));
      const wrap = el('label', { class: 'pf' }, grip, inp, el('span', { class: 'u' }, f.unit));
      fields.set(f.key, { f, inp, grip, start: '' });
      inp.addEventListener('input', () => fitInput(inp));
      inp.addEventListener('focus', () => { fields.get(f.key).start = inp.value; setTimeout(() => inp.select(), 0); });
      inp.addEventListener('keydown', (e) => {
        e.stopPropagation();
        if (e.key === 'Enter') { e.preventDefault(); inp._done = true; inp.blur(); commitPill(f.key, inp.value); }
        else if (e.key === 'Escape') { e.preventDefault(); inp._done = true; inp.value = fields.get(f.key).start; inp.blur(); SB.focusTextbox(); }
      });
      inp.addEventListener('keyup', (e) => e.stopPropagation());
      inp.addEventListener('blur', () => {
        const rec = fields.get(f.key);
        if (!inp._done && inp.value !== rec.start && inp.value !== '') commitPill(f.key, inp.value);
        inp._done = false;
      });
      // Scrub: drag the icon sideways. The number follows the pointer; the
      // value is written once, on release.
      grip.addEventListener('pointerdown', (e) => {
        if (e.button !== 0) return;
        e.preventDefault(); e.stopPropagation();
        const v0 = parseFloat(inp.value);
        if (!isFinite(v0)) return;
        try { grip.setPointerCapture(e.pointerId); } catch { /* fine */ }
        const x0 = e.clientX;
        let moved = false;
        const pvIds = f.key === 'size' ? lastSel.slice() : [];
        const move = (ev) => {
          const raw = v0 + (ev.clientX - x0) * f.per * (ev.shiftKey ? 10 : 1);
          const v = Math.min(f.max, Math.max(f.min, Math.round(raw / f.step) * f.step));
          moved = moved || Math.abs(ev.clientX - x0) > 2;
          inp.value = String(Number(v.toFixed(2)));
          fitInput(inp);
          if (pvIds.length && v0 > 0) previewSize(pvIds, v / v0);
        };
        const up = () => {
          grip.removeEventListener('pointermove', move);
          grip.removeEventListener('pointerup', up);
          grip.removeEventListener('pointercancel', up);
          // The preview goes before Slides redraws at the new size, so the
          // two never stack.
          previewSize(pvIds, null);
          if (moved && parseFloat(inp.value) !== v0) commitPill(f.key, inp.value);
        };
        grip.addEventListener('pointermove', move);
        grip.addEventListener('pointerup', up);
        grip.addEventListener('pointercancel', up);
      });
      if (i) node.append(el('span', { class: 'gap' }));
      node.append(wrap);
    });
    node.append(el('span', { class: 'fsep' }));
    // Two pop-outs, each showing its current setting: paragraph alignment
    // (left, center, right, justified; ⌥⇧A cycles) and the anchor inside
    // the box (top, middle, bottom; ⌥⇧B cycles).
    const alignBtns = new Map();
    const pops = [];
    const makePop = (axis, list, tip, key) => {
      const btn = el('div', { class: 'btn more', role: 'button', 'aria-haspopup': 'true', 'data-tip': tip, 'data-key': key, 'aria-label': tip }, RK.icon(list[0][2]));
      const fly = el('div', { class: 'tfly', role: 'toolbar', 'aria-label': tip });
      list.forEach(([k, name, ic]) => {
        const sc = axis === 'h' ? SB.SHORTCUT_LABEL['textAlign' + name.replace('Justified', 'Justify')] : '';
        const b = el('div', { class: 'btn', role: 'button', 'data-tip': (axis === 'h' ? (k === 'justify' ? 'Justify' : 'Align ' + name.toLowerCase()) : 'Anchor ' + name.toLowerCase()), 'data-key': sc || undefined, 'aria-label': name }, RK.icon(ic));
        b.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); fly.classList.remove('show'); commitAlign(axis, k); });
        alignBtns.set(axis + k, b);
        fly.append(b);
      });
      btn.addEventListener('pointerdown', (e) => {
        e.preventDefault(); e.stopPropagation();
        pops.forEach((p) => { if (p.fly !== fly) p.fly.classList.remove('show'); });
        if (fly.classList.toggle('show')) {
          const r = btn.getBoundingClientRect();
          fly.style.left = Math.max(4, r.left - 8) + 'px';
          fly.style.top = (r.bottom + 8) + 'px';
        }
      });
      fly.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); });
      fly.addEventListener('pointerdown', (e) => e.stopPropagation());
      pops.push({ axis, btn, fly, list });
      node.append(btn);
    };
    makePop('h', H_ALIGN, 'Paragraph alignment', SB.SHORTCUT_LABEL.textAlignCycle);
    makePop('v', V_ALIGN, 'Text anchor (top, middle, bottom)', SB.SHORTCUT_LABEL.textAnchorCycle);
    // Case: Slides' Format › Text › Capitalization. It rewrites the letters
    // (there's no all-caps style to toggle), so ⌘Z is the way back.
    {
      const btn = el('div', { class: 'btn more txt', role: 'button', 'aria-haspopup': 'true', 'data-tip': 'Change case', 'aria-label': 'Change case' }, 'Aa');
      const fly = el('div', { class: 'tfly', role: 'toolbar', 'aria-label': 'Change case' });
      CASES.forEach(([k, name, label]) => {
        const b = el('div', { class: 'btn txt', role: 'button', 'data-tip': name, 'aria-label': name }, label);
        b.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); fly.classList.remove('show'); commitCase(k); });
        alignBtns.set('c' + k, b);
        fly.append(b);
      });
      btn.addEventListener('pointerdown', (e) => {
        e.preventDefault(); e.stopPropagation();
        pops.forEach((p) => { if (p.fly !== fly) p.fly.classList.remove('show'); });
        if (fly.classList.toggle('show')) {
          const r = btn.getBoundingClientRect();
          fly.style.left = Math.max(4, r.left - 8) + 'px';
          fly.style.top = (r.bottom + 8) + 'px';
        }
      });
      fly.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); });
      fly.addEventListener('pointerdown', (e) => e.stopPropagation());
      pops.push({ axis: 'c', btn, fly, list: CASES });
      node.append(btn);
    }
    const offFly = (e) => {
      const path = e.composedPath ? e.composedPath() : [];
      pops.forEach((p) => { if (!path.includes(p.fly) && !path.includes(p.btn)) p.fly.classList.remove('show'); });
    };
    window.addEventListener('pointerdown', offFly, true);
    node.append(el('span', { class: 'fsep' }));
    PILL_FITS.forEach(([act, mode, tip]) => {
      const b = el('div', { class: 'btn', role: 'button', 'data-act': act, 'data-tip': tip, 'data-key': SB.SHORTCUT_LABEL.textFitCycle || undefined, 'aria-label': tip }, RK.icon(act));
      b.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); command(act); });
      fitBtns.set(mode, b);
      node.append(b);
    });
    node.addEventListener('mousedown', (e) => { if (e.target.tagName !== 'INPUT') e.preventDefault(); e.stopPropagation(); });
    node.addEventListener('pointerdown', (e) => e.stopPropagation());
    root.append(node, ...pops.map((p) => p.fly));
    rk.attachTips(node, 'above');
    pops.forEach((p) => rk.attachTips(p.fly, 'below'));
    textPill = {
      node, fields, fitBtns, pops, offFly,
      // Values and the lit fit mode from the current selection.
      sync() {
        if (!textPill) return;
        const now = selNow();
        const sel = now.sel;
        const ids = now.typing ? now.ids : textIdsOf(sel);
        if (!ids.length) { if (!editingText()) closeTextPill(); return; }
        const v = textStyleOf(sel, ids);
        // Typing in a box never read: Slides' own size box still knows.
        if (now.typing && v.size === null) {
          const fs = parseFloat((document.querySelector('#fontSizeSelect input') || {}).value);
          if (isFinite(fs)) v.size = fs;
        }
        fields.forEach((rec, key) => {
          if (root.activeElement === rec.inp) return;
          const val = v[key];
          rec.inp.value = val === null || val === undefined ? '' : String(val);
          rec.inp.placeholder = val === null ? '–' : '';
          fitInput(rec.inp);
        });
        const modes = new Set(ids.map((id) => fitOf(entryById(sel, id), id)));
        modes.delete(null);
        const fit = modes.size === 1 ? [...modes][0] : null;
        fitBtns.forEach((b, mode) => b.classList.toggle('on', mode === fit));
        alignBtns.forEach((b, k) => b.classList.toggle('on', k === 'h' + v.hAlign || k === 'v' + v.vAlign));
        pops.forEach((p) => { if (p.axis === 'c') return; const cur = v[p.axis === 'h' ? 'hAlign' : 'vAlign']; p.btn.replaceChildren(RK.icon((p.list.find((x) => x[0] === cur) || p.list[0])[2])); });
        // Case from the words themselves.
        const words = ids.flatMap((id) => (sel || []).filter((x) => x[0] === 15 && x[1] === id).map((x) => x[4] || '')).join(' ');
        const caseNow = !/[A-Za-z]/.test(words) ? null : words === words.toUpperCase() ? 'upper' : words === words.toLowerCase() ? 'lower'
          : words.split(/\s+/).filter(Boolean).every((w) => !/[a-z]/.test(w[0])) ? 'title' : null;
        CASES.forEach(([k]) => { const b = alignBtns.get('c' + k); if (b) b.classList.toggle('on', k === caseNow); });
        textPill.position();
      },
      // Just above the box's frame, inside the visible canvas.
      position() {
        if (!textPill) return;
        const fr = SB.selectionFrame();
        const r = SB.visibleWorkspaceRect();
        if (!fr) { node.style.display = 'none'; return; }
        node.style.display = '';
        const w = node.offsetWidth, h = node.offsetHeight;
        const left = Math.max(r.left + 4, Math.min(r.right - w - 4, fr.left));
        // Above (clear of the rotation handle, about 24px over the frame) or
        // below: whichever hides less of the slide's other objects; above
        // when it's a tie. Worked out again only when the frame moves.
        const key = [fr.left, fr.top, fr.right, fr.bottom, w].map(Math.round).join(',');
        if (key !== textPill.placedFor) {
          textPill.placedFor = key;
          const above = fr.top - h - 34, below = fr.bottom + 14;
          const fits = (t) => t >= r.top + 4 && t + h <= r.bottom - 4;
          const hidden = (t) => {
            const page = SB.currentPageGroup();
            if (!page) return 0;
            const sel = new Set(lastSel);
            let a = 0;
            page.querySelectorAll(':scope > g[id^="editor-"]').forEach((g) => {
              const id = g.id.slice('editor-'.length);
              if (g.id.endsWith('-bg') || sel.has(id)) return;
              const b = g.getBoundingClientRect();
              const x = Math.min(b.right, left + w) - Math.max(b.left, left), y = Math.min(b.bottom, t + h) - Math.max(b.top, t);
              if (x > 0 && y > 0) a += x * y;
            });
            return a;
          };
          let top;
          if (!fits(above)) top = below;
          else if (!fits(below)) top = above;
          else top = hidden(below) < hidden(above) ? below : above;
          textPill.top = top;
        }
        node.style.left = left + 'px';
        node.style.top = Math.max(r.top + 4, Math.min(r.bottom - h - 4, textPill.top)) + 'px';
        // Tips away from the box, so they don't cover its text.
        node.dataset.tipSide = textPill.top < fr.top ? 'above' : 'below';
      },
    };
    rk.setOn('textPill', true);
    textPill.sync();
    (function follow() { if (!textPill) return; textPill.position(); requestAnimationFrame(follow); })();
  }

  // Format › … › Custom spacing, unseen: opens Slides' dialog along the
  // menu path and gives back its surface.
  async function formatDialog(path) {
    if (!(await formatMenu(path))) return null;
    const shownEl = (n) => n && n.getBoundingClientRect().width > 0 && getComputedStyle(n).visibility !== 'hidden' && getComputedStyle(n).display !== 'none';
    const t = performance.now();
    let dlg;
    while (!(dlg = [...document.querySelectorAll('.javascriptMaterialdesignGm3WizDialog-dialog__surface')].find(shownEl)) && performance.now() - t < 1800) await sleep(16);
    return dlg || null;
  }
  // Format › … along the menu path, unseen; true once the last item is pressed.
  // Slides builds a submenu the first time it opens, which can take longer
  // than a later open: a walk that finds nothing closes the menus and goes
  // again, with more patience.
  async function formatMenu(path) {
    for (let attempt = 0; attempt < 2; attempt++) {
      const r = await formatMenuOnce(path, attempt ? 1600 : 900);
      if (r !== null) return r;
      await closeSlidesMenus();
      await sleep(60);
    }
    return false;
  }
  // true: pressed; false: the item is there but off; null: not found in time.
  async function formatMenuOnce(path, wait) {
    const shownEl = (n) => n && n.getBoundingClientRect().width > 0 && getComputedStyle(n).visibility !== 'hidden' && getComputedStyle(n).display !== 'none';
    const until = async (f, ms) => { const t = performance.now(); let v; while (!(v = f()) && performance.now() - t < ms) await sleep(16); return v; };
    const menus = () => [...document.querySelectorAll('.goog-menu')].filter(shownEl);
    const itemIn = (m, label) => m && [...m.querySelectorAll('.goog-menuitem')].find((it) => shownEl(it) && (it.textContent || '').replace(/\s+/g, ' ').trim().startsWith(label));
    const fm = document.getElementById('docs-format-menu');
    if (!fm) return false;
    // Slides opens its menus for the document it thinks is active, and a
    // pill field may have the keyboard: give it to the slide first, and the
    // menu a few tries.
    let menu = null;
    for (let attempt = 0; attempt < 3 && !menu; attempt++) {
      if (root && root.activeElement && root.activeElement.blur) root.activeElement.blur();
      SB.focusTextbox();
      await sleep(attempt ? 80 : 20);
      pressEl(fm);
      menu = await until(() => menus().find((m) => itemIn(m, path[0])), attempt ? 600 : 400);
      if (!menu) { await closeSlidesMenus(); }
    }
    for (let i = 0; menu && i < path.length; i++) {
      const it = itemIn(menu, path[i]);
      if (!it) return null;
      if (it.getAttribute('aria-disabled') === 'true') return false;
      if (i === path.length - 1) { pressEl(it); return true; }
      const o = { bubbles: true, cancelable: true, view: window };
      it.dispatchEvent(new MouseEvent('mouseover', o));
      it.dispatchEvent(new MouseEvent('mousemove', o));
      menu = await until(() => menus().find((m) => m !== menu && itemIn(m, path[i + 1])), wait);
    }
    return null;
  }
  async function dialogSet(dlg, value, index = 0) {
    const inp = dlg.querySelectorAll('input')[index];
    if (!inp) return false;
    inp.focus();
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(inp, String(value));
    inp.dispatchEvent(new Event('input', { bubbles: true }));
    inp.dispatchEvent(new Event('change', { bubbles: true }));
    await sleep(30);
    const ok = [...dlg.querySelectorAll('button')].find((b) => b.textContent.trim() === 'Apply');
    if (!ok || ok.disabled) return false;
    ok.click();
    const t = performance.now();
    while (dlg.getBoundingClientRect().width > 0 && performance.now() - t < 800) await sleep(16);
    return true;
  }
  // Closes any Slides menu left open (a press on the page, off the canvas).
  async function closeSlidesMenus() {
    const open = () => [...document.querySelectorAll('.goog-menu')].filter((m) => m.getBoundingClientRect().width > 0 && getComputedStyle(m).visibility !== 'hidden' && getComputedStyle(m).display !== 'none');
    if (!open().length) return;
    const o = { bubbles: true, cancelable: true, view: window, clientX: 4, clientY: Math.round(window.innerHeight / 2), button: 0 };
    document.body.dispatchEvent(new MouseEvent('mousedown', o));
    document.body.dispatchEvent(new MouseEvent('mouseup', o));
    for (let t = performance.now(); open().length && performance.now() - t < 400;) await sleep(16);
  }
  const PILL_HIDE = '.goog-menu, .goog-menu *, [class*="javascriptMaterialdesignGm3WizDialog"], [class*="javascriptMaterialdesignGm3WizDialog"] *, .modal-dialog-bg { opacity: 0 !important; transition: none !important; }';

  function commitCase(key) {
    const item = CASES.find((c) => c[0] === key);
    if (!item) return undefined;
    return run('text case', async () => {
      await outOfText();
      const ids = textIdsOf(SB.readSelection());
      if (!ids.length) throw userError('Select a text box first');
      touched = true;
      const hide = document.createElement('style');
      hide.textContent = PILL_HIDE;
      document.documentElement.appendChild(hide);
      try {
        await frozenWhile(null, async () => {
          if (!(await formatMenu(['Text', 'Capitalization', item[1]]))) throw menuError('Capitalization');
        });
      } finally { await closeSlidesMenus(); setTimeout(() => hide.remove(), 150); }
      SB.focusTextbox();
      await sleep(150);
      const aw = ids.filter((id) => autoW.has(id));
      for (const id of aw) {
        if (ids.length > 1) await selectIds([id]);
        await nextFrame();
        await fitWidth(id);
      }
      if (aw.length && ids.length > 1) await selectIds(ids);
    });
  }
  // ⌥⇧A / ⌥⇧B: the next paragraph alignment or anchor for the selected boxes.
  const typedAlign = new Map();
  async function cycleAlign(axis) {
    // Paragraph alignment while typing stays in the text, as Slides' own
    // ⌘⇧L/E/R do (it applies to the paragraphs under the caret).
    const typing = axis === 'h' && editingText();
    if (!typing) await outOfText();
    const cur = selNow();
    const sel = cur.sel;
    const ids = cur.typing ? cur.ids : textIdsOf(sel);
    if (!ids.length) { toast('Select a text box first'); return undefined; }
    const list = axis === 'h' ? H_ALIGN : V_ALIGN;
    // While typing the copy can't say what the last press set: remember it.
    const now = (typing && typedAlign.get(ids[0])) || textStyleOf(sel, ids)[axis === 'h' ? 'hAlign' : 'vAlign'];
    const next = list[(list.findIndex((x) => x[0] === now) + 1) % list.length];
    await commitAlign(axis, next[0], typing);
    if (typing) typedAlign.set(ids[0], next[0]); else typedAlign.clear();
    toast((axis === 'h' ? 'Align ' : 'Anchor ') + next[1].toLowerCase(), 1200);
    return undefined;
  }
  // Slides' own paragraph keys (⌘⇧L/E/R/J), which work in every interface
  // language; the Format menu is found by its English words (seen live:
  // Slides takes these keys from us, for the caret's paragraph while typing
  // and for the whole box when it's selected).
  const NATIVE_ALIGN = { left: 'L', center: 'E', right: 'R', justify: 'J' };
  function nativeAlign(key) {
    const L = NATIVE_ALIGN[key], tb = SB.textbox();
    if (!L || !tb) return false;
    const o = Object.assign({ key: L, code: 'Key' + L, keyCode: L.charCodeAt(0), which: L.charCodeAt(0), shiftKey: true, bubbles: true, cancelable: true }, SB.IS_MAC ? { metaKey: true } : { ctrlKey: true });
    tb.dispatchEvent(new KeyboardEvent('keydown', o));
    tb.dispatchEvent(new KeyboardEvent('keyup', o));
    return true;
  }
  // Menus are walked by their English names: say so plainly elsewhere.
  const notEnglish = () => !/^en\b/i.test(document.documentElement.lang || 'en');
  const menuError = (what) => userError(notEnglish()
    ? `${what} works only with Slides in English for now. Use Slides’ Format menu instead`
    : `Couldn’t reach Slides’ ${what.toLowerCase()} here`);
  // Format › Align & indent › Left … Bottom. A vertical anchor turns Slides'
  // resize-to-fit off, so each box's fit mode is put back afterward.
  function commitAlign(axis, key, inText = false) {
    const item = (axis === 'h' ? H_ALIGN : V_ALIGN).find((x) => x[0] === key);
    if (!item) return undefined;
    if (inText && editingText()) {
      return run('text align', async () => {
        touched = true;
        const hide = document.createElement('style');
        hide.textContent = PILL_HIDE;
        document.documentElement.appendChild(hide);
        try {
          if (axis === 'h') { SB.focusTextbox(); nativeAlign(key); }
          else if (!(await formatMenu(['Align & indent', item[1]]))) throw menuError('Anchor');
        } finally { await closeSlidesMenus(); setTimeout(() => hide.remove(), 150); }
        SB.focusTextbox();
      });
    }
    return run('text align', async () => {
      await outOfText();
      const sel0 = SB.readSelection();
      const ids = textIdsOf(sel0);
      if (!ids.length) throw userError('Select a text box first');
      const modes = new Map(ids.map((id) => [id, fitOf(entryById(sel0, id), id)]));
      touched = true;
      const hide = document.createElement('style');
      hide.textContent = PILL_HIDE;
      document.documentElement.appendChild(hide);
      try {
        await frozenWhile(null, async () => {
          // Paragraph alignment: Slides' own key first, checked; the menu if
          // the key didn't take.
          if (axis === 'h') {
            const was = textStyleOf(sel0, ids).hAlign;
            SB.focusTextbox(); nativeAlign(key);
            for (let t = performance.now(); performance.now() - t < 600;) {
              // Slides' key is one undo step when it changed something (and
              // the fit after it another): counted, so one ⌘Z undoes both.
              if (textStyleOf(SB.readSelection(), ids).hAlign === key) { if (was !== key) SB.tick(); return; }
              await sleep(40);
            }
          }
          if (!(await formatMenu(['Align & indent', item[1]]))) throw menuError(axis === 'h' ? 'Alignment' : 'Anchor');
        });
      } finally { await closeSlidesMenus(); setTimeout(() => hide.remove(), 150); }
      SB.focusTextbox();
      for (let t = performance.now(); performance.now() - t < 700;) {
        const v = textStyleOf(SB.readSelection(), ids);
        if ((axis === 'h' ? v.hAlign : v.vAlign) === key) break;
        await sleep(40);
      }
      if (axis === 'v') {
        // Slides turns resize-to-fit off when the anchor changes: put back
        // what each box had (grow for auto width/height, shrink for titles).
        const sel1 = SB.readSelection() || [];
        const lost = ids.filter((id) => modes.get(id) !== 'fixed' && fitOf(entryById(sel1, id), id) === 'fixed');
        const want = [...new Set(lost.map((id) => (modes.get(id) === 'shrink' ? SB.FIT.shrink : SB.FIT.grow)))];
        if (want.length === 1) await frozenWhile(null, () => withFormatSheet(async () => { SB.setFitRadio(want[0]); }));
        else if (want.length > 1) {
          for (const id of lost) {
            await selectIds([id]);
            await frozenWhile(null, () => withFormatSheet(async () => { SB.setFitRadio(modes.get(id) === 'shrink' ? SB.FIT.shrink : SB.FIT.grow); }));
          }
          await selectIds(ids);
        }
      }
      const aw = ids.filter((id) => autoW.has(id));
      for (const id of aw) {
        if (ids.length > 1) await selectIds([id]);
        await nextFrame();
        await fitWidth(id);
      }
      if (aw.length && ids.length > 1) await selectIds(ids);
    });
  }
  function commitPill(key, raw) {
    const f = PILL_FIELDS.find((x) => x.key === key);
    const v = parseFloat(raw);
    if (!f || !isFinite(v)) { if (textPill) textPill.sync(); return undefined; }
    const val = Math.min(f.max, Math.max(f.min, v));
    return run('text style', async () => {
      await outOfText();
      const ids = textIdsOf(SB.readSelection());
      if (!ids.length) throw userError('Select a text box first');
      const was = key === 'pad' ? null : textStyleOf(SB.readSelection(), ids)[key];
      touched = true;
      const hide = document.createElement('style');
      hide.textContent = PILL_HIDE;
      document.documentElement.appendChild(hide);
      try {
        await frozenWhile(null, async () => {
          if (key === 'size') {
            const inp = document.querySelector('#fontSizeSelect input');
            if (!inp) throw userError('Couldn’t reach Slides’ font size here');
            // Focus opens Slides' size list under the box; it's closed again
            // (Escape, then a press outside) before the menus are shown again.
            inp.focus();
            Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(inp, String(val));
            inp.dispatchEvent(new Event('input', { bubbles: true }));
            const k = { key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true, cancelable: true };
            ['keydown', 'keypress', 'keyup'].forEach((t) => inp.dispatchEvent(new KeyboardEvent(t, k)));
            await sleep(30);
            const esc = { key: 'Escape', code: 'Escape', keyCode: 27, which: 27, bubbles: true, cancelable: true };
            ['keydown', 'keyup'].forEach((t) => inp.dispatchEvent(new KeyboardEvent(t, esc)));
            inp.blur();
            await closeSlidesMenus();
          } else if (key === 'line' || key === 'spacing') {
            const dlg = await formatDialog(key === 'line' ? ['Line & paragraph spacing', 'Custom spacing'] : ['Text', 'Letter spacing', 'Custom spacing']);
            if (!dlg || !(await dialogSet(dlg, val))) throw menuError(key === 'line' ? 'Line spacing' : 'Letter spacing');
          } else if (key === 'pad') {
            await withFormatSheet(async (S) => {
              // Sheet fields use the account's unit: find it from the box's width.
              const e = entryById(SB.readSelection() || [], ids[0]);
              const size = await SB.sheetSection(S.sheet, 'Size & rotation');
              const fw = SB.sheetField(S.sheet, size, 'Width');
              const per = e && fw && parseFloat(fw.value) > 0 ? frameW(e) / parseFloat(fw.value) : SB.UNITS_PER_IN;
              const out = String(Math.round((val * SB.UNITS_PER_IN / per) * 100) / 100);
              const fitting = await SB.sheetSection(S.sheet, 'Text fitting');
              [['Top'], ['Bottom'], ['Left', true], ['Right', true]].forEach(([label, last]) => {
                const fld = SB.sheetField(S.sheet, fitting, label, last);
                if (fld) SB.setSheetNumber(fld, out);
              });
            });
          }
        });
      } finally { await closeSlidesMenus(); setTimeout(() => hide.remove(), 150); }
      SB.focusTextbox();
      // Slides applies the value a moment later; the refit waits for it.
      const landed = () => { const v = textStyleOf(SB.readSelection(), ids); return key === 'pad' || v[key] === null || Math.abs(v[key] - val) < 0.011; };
      for (let t = performance.now(); !landed() && performance.now() - t < 900;) await sleep(40);
      // The size field and the spacing dialogs are one undo step each when
      // the value changed (padding counts its own, field by field): counted,
      // so one ⌘Z undoes the value and the fit after it together (seen live:
      // it undid only the fit, and 4 pt spacing wrapped in the old width).
      if (key !== 'pad' && landed() && (was === null || was === undefined || Math.abs(was - val) >= 0.011)) SB.tick();
      // Auto-width boxes hug their text again.
      await nextFrame();
      const aw = ids.filter((id) => autoW.has(id));
      for (const id of aw) {
        if (ids.length > 1) await selectIds([id]);
        await nextFrame();
        await fitWidth(id);
      }
      if (aw.length && ids.length > 1) await selectIds(ids);
    });
  }

  // ── Style label ─────────────────────────────────────────────────────────
  // Slides' named styles are its placeholders: a title or body box takes its
  // look from the matching box on its layout (and that from the master). The
  // copy says which kind and which one (props 54/55); the Layout menu says
  // which layout the slide uses. From the two, a rough role: "Slide title"
  // on Title and body, "Big number" on Big number. A small blue tab on the
  // box's edge names it; clicking it offers a reset to that style and a jump
  // to the style in the theme builder. Layers shows the same names.
  const PH_KIND = { 1: 'Body', 2: 'Chart', 3: 'Clip art', 4: 'Title', 5: 'Diagram', 6: 'Date', 7: 'Footer', 8: 'Header', 9: 'Media',
    10: 'Content', 11: 'Picture', 12: 'Slide number', 13: 'Subtitle', 14: 'Table', 15: 'Title', 16: 'Slide image' };
  // Slides' stock layouts (any theme that keeps their names), by kind. One
  // name per kind: both body boxes of a two-column slide are just body.
  const PH_ROLE = {
    'Title slide': { 4: 'Deck title', 15: 'Deck title', 13: 'Deck subtitle' },
    'Section header': { 4: 'Section title', 15: 'Section title' },
    'Title and body': { 15: 'Slide title', 1: 'Body text' },
    'Title and two columns': { 15: 'Slide title', 1: 'Body text' },
    'Title only': { 15: 'Slide title' },
    'One column text': { 15: 'Column heading', 1: 'Column text' },
    'Main point': { 15: 'Main point' },
    'Section title and description': { 15: 'Section title', 13: 'Section subtitle', 1: 'Description' },
    'Caption': { 1: 'Caption' },
    'Big number': { 15: 'Big number', 1: 'Number label' },
  };
  const phByPage = new Map(); // page id → Map(object id → { kind, index })
  const layoutByPage = new Map(); // page id → layout name
  function phRole(ph, layout) {
    const kind = PH_KIND[ph.kind] || 'Placeholder';
    const named = layout && PH_ROLE[layout];
    const role = (named && named[ph.kind]) || kind;
    return { role, kind };
  }
  // What a placeholder sets for itself, in words: [{ name, text, box }].
  const OWN_TEXT = { 6: ['size', (v) => v + ' pt'], 11: ['line', (v) => Math.round(v) / 100 + '×'], 12: ['alignment', (v) => ({ 1: 'left', 2: 'center', 3: 'right', 4: 'justified' })[v] || 'aligned'],
    72: ['spacing', (v) => (Array.isArray(v) ? v[1] : v) + ' pt'], 0: ['bold'], 1: ['italic'], 2: ['underline'], 3: ['strikethrough'], 4: ['color'], 5: ['font'], 7: ['highlight'] };
  const OWN_BOX = { 44: ['anchor', (v) => ({ 0: 'top', 1: 'middle', 2: 'bottom' })[v] || ''], 53: ['padding', (v) => (Array.isArray(v) ? Math.round(v[0] / SB.UNITS_PER_IN * 100) / 100 + ' in' : '')],
    165: ['fit', (v) => ({ 0: 'fixed', 1: 'shrink', 2: 'grow' })[v] || ''] };
  function ownStyleOf(id) {
    const out = new Map();
    (ownCache.get(id) || []).forEach((e) => {
      const props = e[0] === 3 ? e[4] : e[6];
      if (!Array.isArray(props)) return;
      const table = e[0] === 3 ? OWN_BOX : OWN_TEXT;
      for (let i = 0; i + 1 < props.length; i += 2) {
        const def = table[props[i]];
        if (!def || out.has(def[0])) continue;
        const v = def[1] ? def[1](props[i + 1]) : '';
        out.set(def[0], { name: def[0], text: v ? def[0] + ' ' + v : def[0], box: e[0] === 3 });
      }
    });
    return [...out.values()];
  }
  function phOf(id) {
    const page = SB.currentPageGroup();
    const m = page && phByPage.get(page.id);
    return (m && m.get(id)) || null;
  }
  function notePlaceholders(ids, found, replace) {
    const page = SB.currentPageGroup();
    if (!page) return;
    const m = replace ? new Map() : (phByPage.get(page.id) || new Map());
    ids.forEach((id) => { if (found.has(id)) m.set(id, found.get(id)); else m.delete(id); });
    phByPage.set(page.id, m);
  }
  // The slide's layout, from the Layout menu opened out of sight (~50 ms,
  // the selection stays). Once per slide.
  let layoutReading = null;
  function readLayoutName() {
    const page = SB.currentPageGroup();
    if (!page) return Promise.resolve(null);
    if (layoutByPage.has(page.id)) return Promise.resolve(layoutByPage.get(page.id));
    if (layoutReading) return layoutReading;
    // In the theme builder the header names the layout ("Editing: Simple
    // Light - Title and body").
    if (inThemeBuilder()) {
      const h = [...document.querySelectorAll('div, span')].find((e) => !e.children.length && /^Editing: /.test(e.textContent || ''));
      const t = h ? h.textContent.replace(/^Editing: /, '') : '';
      const name = t.includes(' - ') ? t.slice(t.lastIndexOf(' - ') + 3).trim() : null;
      if (name) layoutByPage.set(page.id, name);
      return Promise.resolve(name);
    }
    if (busy || editingText()) return Promise.resolve(null);
    layoutReading = (async () => {
      const btn = document.getElementById('slideLayoutMenuButton');
      if (!btn) return null;
      const shown = (n) => n && n.getBoundingClientRect().width > 0;
      const hide = document.createElement('style');
      hide.textContent = '.goog-menu, .goog-menu * { opacity: 0 !important; transition: none !important; }';
      document.documentElement.appendChild(hide);
      let name = null;
      try {
        pressEl(btn);
        for (let i = 0; i < 20 && !name; i++) {
          await sleep(25);
          const l = document.querySelector('.punch-layouts-palette .goog-palette-cell-selected .punch-layouts-palette-label');
          if (shown(l)) name = l.textContent.trim();
        }
        if (btn.classList.contains('goog-toolbar-menu-button-open')) pressEl(btn);
        await sleep(60);
        await closeSlidesMenus();
      } finally { setTimeout(() => hide.remove(), 100); }
      SB.focusTextbox();
      if (name && SB.currentPageGroup() === page) layoutByPage.set(page.id, name);
      return name;
    })().finally(() => { layoutReading = null; });
    return layoutReading;
  }

  // Escape closes our pop-outs and the style menu first. Slides may see the
  // key too and drop the selection: it comes back.
  function onEscapeMenus(e) {
    if (e.key !== 'Escape' || !root) return;
    const open = [...root.querySelectorAll('.tfly.show, .slmenu.show')];
    if (!open.length) return;
    open.forEach((n) => n.classList.remove('show'));
    e.preventDefault();
    e.stopImmediatePropagation();
    const keep = lastSel.slice();
    setTimeout(async () => {
      if (busy || !keep.length || editingText() || topIdsOf(SB.readSelection()).length) return;
      if (keep.every((id) => SB.elementFor(id))) { await selectIds(keep); refreshSelection(); }
    }, 120);
  }
  window.addEventListener('keydown', onEscapeMenus, true);
  const hookIframeEsc = () => {
    const ifr = SB.iframe && SB.iframe();
    const w = ifr && ifr.contentWindow;
    if (w && !w.__svg2sEsc) { w.__svg2sEsc = true; w.addEventListener('keydown', onEscapeMenus, true); }
  };
  setTimeout(hookIframeEsc, 1500);
  // A new layout picked for the slide: read it again.
  document.addEventListener('mouseup', (e) => {
    if (!e.isTrusted || !(e.target instanceof Element) || !e.target.closest('.punch-layouts-palette')) return;
    const page = SB.currentPageGroup();
    if (page) { layoutByPage.delete(page.id); phByPage.delete(page.id); themeCache.delete(page.id); }
  }, true);
  const styleLabel = { node: null, menu: null, id: null, ph: null, raf: 0 };
  function styleLabelUpdate(ctx, ids) {
    // While typing the copy reads nothing: keep the box we had.
    const id = ids.length === 1 ? ids[0] : (editingText() && styleLabel.id ? styleLabel.id : null);
    const ph = id && (ctx === 'text' || ctx === 'shape') ? phOf(id) : null;
    if (!ph || collapsed) { styleLabelHide(); return; }
    styleLabel.id = id; styleLabel.ph = ph;
    if (!styleLabel.node) {
      const node = el('div', { class: 'slabel', role: 'button', 'aria-haspopup': 'true' });
      node.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); });
      node.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); toggleStyleMenu(); });
      node.addEventListener('pointerenter', () => { readLayoutName().then(() => styleLabelText()); });
      root.append(node);
      rk.attachTips(node, 'above');
      styleLabel.node = node;
      (function follow() {
        if (!styleLabel.node) return;
        styleLabelPosition();
        styleLabel.raf = requestAnimationFrame(follow);
      })();
    }
    styleLabelText();
    const page = SB.currentPageGroup();
    if (page && !layoutByPage.has(page.id) && !editingText()) setTimeout(() => readLayoutName().then(() => { styleLabelText(); if (panel && panel.classList.contains('show')) renderList(true); }), 250);
  }
  function styleLabelText() {
    if (!styleLabel.node || !styleLabel.ph) return;
    const page = SB.currentPageGroup();
    const layout = page ? layoutByPage.get(page.id) : null;
    const { role, kind } = phRole(styleLabel.ph, layout);
    const own = ownStyleOf(styleLabel.id);
    styleLabel.node.replaceChildren(role, ...(own.length ? [el('span', { class: 'dot' })] : []));
    styleLabel.node.classList.toggle('edited', own.length > 0);
    styleLabel.node.setAttribute('aria-label', role + ' style' + (own.length ? ', changed on this box' : ''));
    styleLabel.node.dataset.tip = kind + ' placeholder' + (layout ? ' on the “' + layout + '” layout' : '') + '. '
      + (own.length ? 'Changed here: ' + own.map((o) => o.text).join(', ') + '.' : 'Matches the theme.') + ' Click for style options.';
  }
  function styleLabelPosition() {
    const n = styleLabel.node;
    const fr = SB.selectionFrame();
    if (!fr) { n.style.display = 'none'; return; }
    n.style.display = '';
    const r = SB.visibleWorkspaceRect();
    // On the frame's top edge, just right of the corner handle: a tab
    // poking out of the box.
    const top = fr.top - n.offsetHeight;
    n.style.left = Math.max(r.left + 2, fr.left + 10) + 'px';
    n.style.top = Math.max(r.top + 2, top) + 'px';
    if (styleLabel.menu && styleLabel.menu.classList.contains('show')) {
      const b = n.getBoundingClientRect();
      styleLabel.menu.style.left = b.left + 'px';
      styleLabel.menu.style.top = (b.bottom + 4) + 'px';
    }
  }
  function styleLabelHide() {
    if (styleLabel.node) { cancelAnimationFrame(styleLabel.raf); styleLabel.node.remove(); styleLabel.node = null; }
    if (styleLabel.menu) { styleLabel.menu.remove(); styleLabel.menu = null; }
    styleLabel.id = null; styleLabel.ph = null;
  }
  function toggleStyleMenu() {
    if (styleLabel.menu && styleLabel.menu.classList.contains('show')) { styleLabel.menu.classList.remove('show'); return; }
    readLayoutName().then(() => {
      if (!styleLabel.node || !styleLabel.ph) return;
      styleLabelText();
      const page = SB.currentPageGroup();
      const layout = page ? layoutByPage.get(page.id) : null;
      const { role, kind } = phRole(styleLabel.ph, layout);
      if (!styleLabel.menu) {
        const m = el('div', { class: 'slmenu', role: 'menu' });
        m.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); });
        m.addEventListener('pointerdown', (e) => e.stopPropagation());
        window.addEventListener('pointerdown', (e) => {
          const path = e.composedPath ? e.composedPath() : [];
          if (styleLabel.menu && !path.includes(styleLabel.menu) && !path.includes(styleLabel.node)) styleLabel.menu.classList.remove('show');
        }, true);
        root.append(m);
        styleLabel.menu = m;
      }
      const item = (label, sub, fn) => {
        const b = el('div', { class: 'it', role: 'menuitem' }, el('span', { class: 't' }, label), sub ? el('span', { class: 's' }, sub) : '');
        b.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); styleLabel.menu.classList.remove('show'); fn(); });
        return b;
      };
      const ph = styleLabel.ph;
      const own = ownStyleOf(styleLabel.id);
      const ownText = own.filter((o) => !o.box), ownBox = own.filter((o) => o.box);
      const resetSub = !ownText.length ? 'Text already matches the theme'
        : 'Clears ' + ownText.map((o) => o.name).join(', ') + (ownBox.length ? '; keeps ' + ownBox.map((o) => o.name).join(', ') : '');
      styleLabel.menu.replaceChildren(
        el('div', { class: 'hd' }, el('span', { class: 't' }, role), el('span', { class: 's' }, kind + ' placeholder' + (layout ? ' · ' + layout + ' layout' : '')),
          el('span', { class: 's own' }, own.length ? 'Changed here: ' + own.map((o) => o.text).join(', ') : 'Matches the theme')),
        item('Reset to ' + role.toLowerCase() + ' style', resetSub, () => resetToThemeStyle()),
        item('Edit ' + role.toLowerCase() + ' style in the theme', 'Changes every ' + (layout ? '“' + layout + '” ' : '') + 'slide', () => openThemeBuilder(null, ph)));
      styleLabel.menu.classList.add('show');
      hookIframeEsc();
      if (rk.hideTip) rk.hideTip();
      styleLabelPosition();
    });
  }
  function resetToThemeStyle() {
    return run('reset to theme style', async () => {
      await outOfText();
      const ids = topIdsOf(SB.readSelection());
      if (!ids.length) throw userError('Select the box first');
      const hide = document.createElement('style');
      hide.textContent = PILL_HIDE;
      document.documentElement.appendChild(hide);
      try {
        await frozenWhile(null, async () => {
          if (!(await formatMenu(['Clear formatting']))) throw menuError('Clear formatting');
        });
      } finally { await closeSlidesMenus(); setTimeout(() => hide.remove(), 150); }
      SB.focusTextbox();
      touched = true;
    });
  }
  // In the theme builder (open on the slide's layout): the layout's own box
  // of the same kind, found by selecting everything on the layout.
  async function layoutPlaceholderId(ph) {
    const tb = SB.textbox();
    const spot = emptyCanvasPoint();
    if (!tb || !spot) return null;
    clickAt(spot, false);
    await sleep(60);
    SB.focusTextbox();
    const o = Object.assign({ key: 'a', code: 'KeyA', keyCode: 65, which: 65, bubbles: true, cancelable: true }, SB.IS_MAC ? { metaKey: true } : { ctrlKey: true });
    tb.dispatchEvent(new KeyboardEvent('keydown', o));
    tb.dispatchEvent(new KeyboardEvent('keyup', o));
    for (let i = 0; i < 10; i++) {
      await sleep(i ? 60 : 120);
      SB.readSelection();
      const found = SB.placeholdersInLastRead();
      let hit = null;
      found.forEach((v, id) => { if (!hit && v.kind === ph.kind && v.index === ph.index) hit = id; });
      if (!hit) found.forEach((v, id) => { if (!hit && PH_KIND[v.kind] === PH_KIND[ph.kind]) hit = id; });
      if (hit) return hit;
    }
    return null;
  }

  // ── Command palette ─────────────────────────────────────────────────────
  let pal = null;
  function openPalette() {
    if (pal) { pal.close(); return; }
    const sel = SB.readSelection();
    const n = topIdsOf(sel).length;
    const cmds = RK.commandList([
      { act: 'icons', label: 'Icons: search 550,000 and place', group: 'Insert', key: SB.SHORTCUT_LABEL.icons, icon: 'icons' },
      { act: 'insertFile', label: 'Insert SVG files…', group: 'Insert', key: '', icon: 'icons' },
      { act: 'textNew', label: 'New text box', group: 'Insert', key: SB.SHORTCUT_LABEL.textNew, icon: 'textNew' },
      { act: 'edit', label: 'Edit Shape', group: 'Draw and edit', key: 'Double-click', icon: 'edit' },
      { act: 'pen', label: 'Pen: draw new shapes (or edit the selected ones)', group: 'Draw and edit', key: SB.SHORTCUT_LABEL.pen, icon: 'pen' },
      { act: 'layers', label: panel && panel.classList.contains('show') ? 'Hide layers' : 'Show layers', group: 'Panels', key: SB.SHORTCUT_LABEL.layers, icon: 'layers' },
      { act: 'toggleRail', label: rail && rail.classList.contains('min') ? 'Show the toolbar' : 'Hide the toolbar', group: 'Panels', key: SB.SHORTCUT_LABEL.toggleRail, icon: 'logo' },
      { act: 'themeBuilder', label: 'Theme builder (layouts and master)', group: 'Panels', key: SB.SHORTCUT_LABEL.themeBuilder, icon: 'logo' },
      { act: 'restoreText', label: 'Turn shapes back into text', group: 'Turn into shapes', key: SB.SHORTCUT_LABEL.outlineText, icon: 'restoreText' },
      // Each mode by its own name: typing "auto width" found only the
      // cycle, and Enter turned an auto width box into auto height (seen
      // live).
      { act: 'textAutoWidth', label: 'Auto width (box hugs the text)', group: 'Text box', icon: 'textAutoWidth' },
      { act: 'textAutoHeight', label: 'Auto height (fixed width, grows down)', group: 'Text box', icon: 'textAutoHeight' },
      { act: 'textFixed', label: 'Fixed size', group: 'Text box', icon: 'textFixed' },
      { act: 'textFitCycle', label: 'Text resizing: next mode', group: 'Text box', key: SB.SHORTCUT_LABEL.textFitCycle, icon: 'textAutoWidth' },
    ]).map((c) => Object.assign(c, { enabled: ['icons', 'insertFile', 'layers', 'toggleRail', 'themeBuilder', 'pen', 'fill', 'fillColor', 'textNew', 'replaceColor'].includes(c.act) || n > 0 }));
    // Escape that closes the palette can reach Slides too and drop the
    // selection (seen live): closed without running anything, the
    // selection comes back.
    const prior = topIdsOf(sel);
    let ran = false;
    pal = RK.palette(root, cmds, (act) => { ran = true; SB.focusTextbox(); command(act); }, {
      rect: SB.visibleWorkspaceRect(),
      onClose: () => {
        pal = null;
        SB.focusTextbox();
        setTimeout(async () => {
          if (ran || busy || !prior.length || editingText() || topIdsOf(SB.readSelection()).length) return;
          if (prior.every((id) => SB.elementFor(id))) { await selectIds(prior); refreshSelection(); }
        }, 120);
      },
    });
  }

  // Shortcuts that work with nothing selected.
  const ANYTIME = new Set(['palette', 'toggleRail', 'layers', 'icons', 'insertFile', 'themeBuilder', 'pen', 'fillColor', 'fill', 'textNew', 'replaceColor']);
  // Shortcuts that also work while typing in a text box (they leave the
  // text first). ⌥⇧ letters would otherwise type a character there.
  const IN_TEXT = new Set(['textNew', 'textFitCycle', 'textAlignCycle', 'textAnchorCycle']);

  // ── ⌘Z / ⌘⇧Z over our multi-step changes ──────────────────────────────
  // See SB.beginMacro: right after one of ours, one press walks Slides'
  // own history back (or forward) over all of its steps.
  function undoKind(e) {
    const prim = SB.IS_MAC ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey;
    if (!prim || e.altKey) return null;
    if (e.code === 'KeyZ') return e.shiftKey ? 'redo' : 'undo';
    if (e.code === 'KeyY' && !e.shiftKey) return 'redo'; // Slides' own redo is ⌘Y on Mac too
    return null;
  }
  // A click that only put the caret in text (an empty placeholder takes it
  // on a single click) mustn't change what ⌘Z does: until something is typed
  // there, our last change is still the one ⌘Z undoes (seen live: a click
  // off into the body placeholder, then ⌘Z, undid only half of a spacing
  // change).
  let lastPress = 0, lastTyped = 0;
  const TYPING_FREE = new Set(['Shift', 'Meta', 'Control', 'Alt', 'CapsLock', 'Escape', 'Tab', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End', 'PageUp', 'PageDown']);
  function noteTyping(e) {
    if (!e.isTrusted) return;
    if (e.type === 'paste' || e.type === 'cut' || e.type === 'drop') { lastTyped = performance.now(); return; }
    if (TYPING_FREE.has(e.key) || undoKind(e)) return;
    if ((e.metaKey || e.ctrlKey) && !/^(v|x|Backspace|Delete)$/i.test(e.key)) return;
    lastTyped = performance.now();
  }
  function notePress(e) { if (e.isTrusted) lastPress = performance.now(); }
  function undoRedoKey(e) {
    const k = undoKind(e);
    if (!k) return false;
    let except = null;
    if (editingText()) {
      except = lastTyped < lastPress ? editedObjectId() : null;
      if (!except) return false;
    }
    const can = () => (k === 'undo' ? SB.canUndoMacro(except) : SB.canRedoMacro(except));
    dbg('undo key', k, 'busy', busy, 'except', except, 'can', can(), SB.undoDebug && SB.undoDebug());
    if (except && !busy && !SB.isReplaying() && !SB.isRecording() && !can()) return false;
    const stop = () => { e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation(); };
    // Still finishing one of ours: wait for it, then decide.
    if (SB.isReplaying() || busy || SB.isRecording()) {
      stop();
      (async () => {
        for (let i = 0; i < 200 && (SB.isReplaying() || busy || SB.isRecording()); i++) await sleep(30);
        // Slides writes the last step into its own history a beat after
        // our change ends; an undo sent sooner is lost (seen live, 0.3 s
        // after Thicker stroke).
        await sleep(350);
        if (can()) {
          busy = true;
          try { await frozenWhile(null, () => (k === 'undo' ? SB.undoMacro(except) : SB.redoMacro(except))); } finally { busy = false; scheduleRefresh(150); }
        } else {
          SB.nativeUndo(k === 'redo');
        }
      })();
      return true;
    }
    if (!can()) return false;
    stop();
    busy = true;
    frozenWhile(null, () => (k === 'undo' ? SB.undoMacro(except) : SB.redoMacro(except))).finally(() => { busy = false; scheduleRefresh(150); });
    return true;
  }
  // Slides' toolbar Undo / Redo buttons get the same treatment.
  function onUndoButton(e) {
    if (!e.isTrusted || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
    const b = e.target.closest && e.target.closest('#undoButton, #redoButton, [aria-label^="Undo ("], [aria-label^="Redo ("]');
    if (!b || b.closest('#svg2slides-shape-tools')) return;
    const redo = /redo/i.test(b.id || b.getAttribute('aria-label') || '');
    if (e.type === 'click') { if (b._svgxTake) { b._svgxTake = false; e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation(); } return; }
    if (e.type === 'mousedown') b._svgxTake = !busy && !SB.isReplaying() && (redo ? SB.canRedoMacro() : SB.canUndoMacro());
    if (!b._svgxTake) return;
    e.preventDefault();
    e.stopPropagation();
    e.stopImmediatePropagation();
    if (e.type === 'mouseup') {
      busy = true;
      frozenWhile(null, () => (redo ? SB.redoMacro() : SB.undoMacro())).finally(() => { busy = false; scheduleRefresh(150); });
    }
  }

  // ── Theme objects (from the slide's layout or master) ───────────────────
  // Slides draws them on the slide like its own objects, but edits made to
  // them there don't stick. Slides' Select all (⌘A) takes only the slide's
  // own objects (checked live: it left out the one master object), so one
  // quiet ⌘A per slide sorts them; anything that appears later is the
  // slide's own.
  const themeCache = new Map(); // page id → { own: Set, seen: Set }
  let probing = null;
  function isThemeObject(id) {
    const page = SB.currentPageGroup();
    const c = page && themeCache.get(page.id);
    if (!c) return false;
    let top = id;
    const anc = ancestorsOf(id);
    if (anc.length) top = anc[0];
    return c.seen.has(top) && !c.own.has(top);
  }
  // Known for this slide, and no objects have appeared since (a theme
  // edit can add theme objects too, so new ones are checked again).
  function themeKnown() {
    const page = SB.currentPageGroup();
    const c = page && themeCache.get(page.id);
    if (!c) return false;
    const order = SB.topLevelOrder();
    const fresh = order.filter((id) => !c.seen.has(id));
    if (!fresh.length) return true;
    // New objects above the slide's backmost own object are the slide's own
    // (theme objects are always drawn underneath); only a new one at the
    // very back needs another look.
    const firstOwn = order.findIndex((id) => c.own.has(id));
    if (firstOwn >= 0 && fresh.every((id) => order.indexOf(id) > firstOwn)) {
      fresh.forEach((id) => { c.seen.add(id); c.own.add(id); });
      return true;
    }
    themeCache.delete(page.id);
    return false;
  }
  function markTheme(id) {
    const page = SB.currentPageGroup();
    if (!page) return;
    const anc = ancestorsOf(id);
    const top = anc.length ? anc[0] : id;
    const c = themeCache.get(page.id) || { own: new Set(SB.topLevelOrder().filter((x) => x !== top)), seen: new Set(SB.topLevelOrder()) };
    c.own.delete(top);
    c.seen.add(top);
    themeCache.set(page.id, c);
  }
  function probeTheme() {
    if (probing) return probing;
    const page = SB.currentPageGroup();
    if (!page || themeCache.has(page.id) || editingText() || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return Promise.resolve();
    probing = (async () => {
      const wasBusy = busy;
      busy = true;
      try {
        const prior = topIdsOf(SB.readSelection());
        const seen = new Set(SB.topLevelOrder());
        let own = null, allPh = null, allIds = [];
        const hash0 = location.hash;
        // Wherever the keyboard was (the filmstrip, say), it goes back there.
        const focus0 = document.activeElement;
        await frozenWhile(null, async () => {
          const tb = SB.textbox();
          if (!tb) return;
          // ⌘A goes wherever Slides thinks the keyboard is: after a slide
          // change that's the filmstrip, where it selects every slide (and
          // jumps to the last one). A click on empty canvas first makes the
          // slide the place (and clears the selection).
          const spot = emptyCanvasPoint();
          if (!spot) return;
          clickAt(spot, false);
          await sleep(60);
          SB.focusTextbox();
          const o = Object.assign({ key: 'a', code: 'KeyA', keyCode: 65, which: 65, bubbles: true, cancelable: true }, SB.IS_MAC ? { metaKey: true } : { ctrlKey: true });
          tb.dispatchEvent(new KeyboardEvent('keydown', o));
          tb.dispatchEvent(new KeyboardEvent('keyup', o));
          // Read until two reads agree: on a busy slide Slides is still
          // selecting when the first read comes back, and a short read made
          // ordinary objects look like theme objects.
          let last = null;
          for (let i = 0; i < 12; i++) {
            await sleep(i ? 60 : 120);
            const read = topIdsOf(SB.readSelection());
            const ids = read.slice().sort().join(' ');
            if (ids && ids === last) { allPh = SB.placeholdersInLastRead(); allIds = read; break; }
            last = ids;
          }
          own = new Set(last ? last.split(' ') : []);
          // Put the selection back as it was.
          if (prior.length) await selectIds(prior);
          else { SB.pressKey('Escape'); await sleep(30); }
        });
        const ifr = SB.iframe();
        if (focus0 && focus0 !== ifr && focus0 !== document.body && focus0.isConnected && !(host && host.contains(focus0))) { try { focus0.focus(); } catch { /* gone */ } }
        // Only keep a clean answer: same slide, and only this slide's objects.
        if (own && own.size && SB.currentPageGroup() === page && location.hash === hash0 && [...own].every((id) => seen.has(id))) {
          // Theme objects are drawn under the slide's own, so they can only
          // be at the back of the stack: anything left out above the
          // slide's backmost own object was a misread, not the theme.
          const order = SB.topLevelOrder();
          const firstOwn = order.findIndex((id) => own.has(id));
          order.forEach((id, i) => { if (i > firstOwn) own.add(id); });
          themeCache.set(page.id, { own, seen });
          if (allPh) notePlaceholders(allIds, allPh, true);
        }
        else if (location.hash !== hash0) { location.hash = hash0; }
      } finally {
        busy = wasBusy;
        probing = null;
      }
      if (panel && panel.classList.contains('show')) renderList(true);
      updateHover();
    })();
    return probing;
  }

  // A point that clicks nothing: the gray margin around the slide, else a
  // bare part of the slide's background.
  function emptyCanvasPoint() {
    const page = SB.currentPageGroup();
    if (!page) return null;
    const pr = page.getBoundingClientRect();
    const vis = SB.visibleWorkspaceRect();
    const isEmpty = (x, y) => {
      if (x < vis.left + 2 || x > vis.right - 2 || y < vis.top + 2 || y > vis.bottom - 2) return null;
      const t = document.elementFromPoint(x, y);
      if (!t || (host && host.contains(t)) || t.closest('#svg2slides-freeze')) return null;
      const obj = t.closest && t.closest('g[id^="editor-"]');
      if (obj && obj !== page && !/-bg$/.test(obj.id)) return null; // an object
      if (!document.getElementById('workspace') || !document.getElementById('workspace').contains(t)) return null;
      return { x, y, t };
    };
    const tries = [[pr.left - 10, pr.top + pr.height / 2], [pr.right + 10, pr.top + pr.height / 2], [pr.left + pr.width / 2, pr.top - 10], [pr.left + pr.width / 2, pr.bottom + 10]];
    for (let gy = 1; gy < 8; gy++) for (let gx = 1; gx < 8; gx++) tries.push([pr.left + (pr.width * gx) / 8, pr.top + (pr.height * gy) / 8]);
    for (const [x, y] of tries) { const p = isEmpty(x, y); if (p) return p; }
    return null;
  }

  // Two-step answers: the first click says what's going on, a second click
  // on the same thing within a few seconds does it.
  // While armed, the row (and the outline on the slide, if showing) says
  // what the next click will do.
  let ask = null, askT = null;
  function askTwice(kind, id, msg) {
    const now = Date.now();
    clearTimeout(askT);
    if (ask && ask.kind === kind && ask.id === id && now < ask.until) { ask = null; showArmed(null); return true; }
    ask = { kind, id, until: now + 5000, msg };
    toast(msg, 5000);
    showArmed(ask);
    askT = setTimeout(() => { ask = null; showArmed(null); }, 5000);
    return false;
  }
  const ARMED_LABEL = { theme: 'Click again → theme builder', small: 'Click again → zoom in' };
  function showArmed(a) {
    if (!list) return;
    list.querySelectorAll('.row.armed').forEach((r) => { r.classList.remove('armed'); const nm = r.querySelector('.nm'); if (nm && nm._was !== undefined) { nm.textContent = nm._was; delete nm._was; } });
    if (a) {
      const r = list.querySelector(`.row[data-id="${a.id}"]`);
      const nm = r && r.querySelector('.nm');
      if (r && nm) { r.classList.add('armed'); nm._was = nm.textContent; nm.textContent = ARMED_LABEL[a.kind] || nm.textContent; }
    }
    if (hoverBox && hoverBox._id) paintHover(hoverBox._id);
  }

  // Theme builder (View › Theme builder), on the layout or master that
  // holds `objId`. Slides' theme filmstrip names its pages and their objects
  // filmstrip-master-<id> and filmstrip-layout-<n>-<id> (seen live), and
  // #slide=id.<page> opens any of them; a slide id goes back.
  let returnTo = null, returnSel = null;
  const inThemeBuilder = () => !!document.querySelector('g[id^="filmstrip-layout-"], g[id^="filmstrip-master-"]') &&
    [...document.querySelectorAll('g[id^="filmstrip-layout-"], g[id^="filmstrip-master-"]')].some((g) => g.getBoundingClientRect().width > 0);
  async function openThemeBuilder(objId, ph) {
    if (busy) return;
    busy = true;
    toast(objId || ph ? 'Opening the theme builder on its layout…' : 'Opening the theme builder…', 6000);
    try {
      const page = SB.currentPageGroup();
      themeCache.clear(); // the theme may change; sort the slides again after
      if (!inThemeBuilder()) {
        returnTo = page ? page.id.slice('editor-'.length) : null;
        returnSel = lastSel.slice();
        // Through Slides' View menu, kept out of sight.
        const hideMenus = document.createElement('style');
        hideMenus.textContent = '.goog-menu, .goog-menu * { opacity: 0 !important; }';
        document.documentElement.appendChild(hideMenus);
        try {
          const vm = document.getElementById('docs-view-menu');
          if (!vm) throw userError('Couldn’t find Slides’ View menu');
          // Slides opens its menus for the document it thinks is active:
          // start from the slide (a click in our panel leaves it elsewhere),
          // close any menu already open, and give the menu a few tries.
          const findItem = () => [...document.querySelectorAll('.goog-menuitem')].find((i) => i.getBoundingClientRect().width > 0 && /^Theme builder/.test(i.textContent.replace(/\s+/g, ' ').trim()));
          // Called from a Layers click, the rest of that click (mouseup,
          // click) would land after the menu opens and close it: let it pass.
          await sleep(150);
          let item = null;
          for (let attempt = 0; attempt < 3 && !item; attempt++) {
            SB.focusTextbox();
            SB.pressKey('Escape');
            await sleep(60);
            pressEl(vm);
            for (let i = 0; i < 12 && !item; i++) { await sleep(60); item = findItem(); }
            if (!item) { pressEl(vm); await sleep(120); }
          }
          if (!item) throw userError('Couldn’t open Theme builder from Slides’ View menu');
          pressEl(item);
        } finally {
          setTimeout(() => hideMenus.remove(), 300);
        }
        for (let i = 0; i < 60 && !inThemeBuilder(); i++) await sleep(80);
        if (!inThemeBuilder()) throw userError('The theme builder didn’t open');
      }
      // A placeholder's style: the theme builder opens on the slide's
      // layout; its box of the same kind is the one to select.
      if (!objId && ph) {
        await sleep(300);
        busy = false;
        const hit = await layoutPlaceholderId(ph);
        busy = true;
        if (!hit) { toast('In the theme builder, on this slide’s layout: its ' + (PH_KIND[ph.kind] || 'placeholder').toLowerCase() + ' box holds the style', 5000); return; }
        objId = hit;
      }
      if (!objId) return;
      // The layout or master that holds the object.
      const tag = [...document.querySelectorAll('g[id^="filmstrip-layout-"], g[id^="filmstrip-master-"]')].find((g) => g.id.endsWith('-' + objId));
      let root = tag;
      for (let p = tag && tag.parentNode && tag.parentNode.closest('g[id^="filmstrip-"]'); p; p = p.parentNode && p.parentNode.closest('g[id^="filmstrip-"]')) root = p;
      const pageId = root ? root.id.replace(/^filmstrip-(master|layout-\d+)-/, '') : null;
      if (pageId && (!SB.currentPageGroup() || SB.currentPageGroup().id !== 'editor-' + pageId)) {
        location.hash = '#slide=id.' + pageId;
        for (let i = 0; i < 40 && !(SB.currentPageGroup() && SB.currentPageGroup().id === 'editor-' + pageId); i++) await sleep(80);
      }
      // Let the page finish drawing, then select the object, checking it
      // took (Slides can still be settling the new page).
      let ok = false;
      for (let tries = 0; tries < 3 && !ok; tries++) {
        await sleep(tries ? 400 : 300);
        const g = SB.elementFor(objId);
        if (!g || !g.getBoundingClientRect().width) continue;
        busy = false;
        ok = await selectIds([objId]);
        busy = true;
      }
      if (!ok) toast('In the theme builder: couldn’t select it for you, but it’s on this page');
      else toast('Editing the theme. ' + SB.SHORTCUT_LABEL.themeBuilder + ' takes you back to the slide.', 4000);
    } catch (err) {
      toast(err && err.userMessage ? err.userMessage : 'Couldn’t open the theme builder');
    } finally {
      busy = false;
      refreshSelection();
    }
  }
  function toggleThemeBuilder() {
    if (inThemeBuilder()) {
      if (returnTo) {
        location.hash = '#slide=id.' + returnTo;
        // Back to the box you left from, selected again.
        const back = returnSel, page = 'editor-' + returnTo;
        returnSel = null;
        if (back && back.length) (async () => {
          for (let i = 0; i < 40 && !(SB.currentPageGroup() && SB.currentPageGroup().id === page && !inThemeBuilder()); i++) await sleep(80);
          await sleep(250);
          if (!busy && back.every((id) => SB.elementFor(id))) { await selectIds(back); refreshSelection(); }
        })();
      } else toast('Close the theme builder with the × at its top right');
      return;
    }
    return openThemeBuilder(null);
  }

  // Objects too small to click at this zoom: zoom in on them.
  function screenSize(id) {
    const g = SB.elementFor(id);
    const r = g && g.getBoundingClientRect();
    return r ? Math.max(r.width, r.height) : 0;
  }
  // Its size on screen, or null if it can't be measured. Slides redraws
  // objects (text especially) by taking them out and putting them back, so
  // a single look can find nothing there and call it tiny.
  async function screenSizeSettled(id) {
    for (let i = 0; i < 4; i++) {
      const g = SB.elementFor(id);
      if (g && g.isConnected) {
        const r = g.getBoundingClientRect();
        const n = Math.max(r.width, r.height);
        if (n >= 6) return n;
        // Measure what's drawn too: a group's box can lag its contents.
        const kids = [...g.querySelectorAll('path, image, text, rect, ellipse, line, polyline, polygon')];
        const m = kids.reduce((a, k) => { const q = k.getBoundingClientRect(); return Math.max(a, q.width, q.height); }, n);
        if (m >= 6) return m;
        if (i === 3) return m;
      }
      await sleep(50);
    }
    return null;
  }
  async function zoomTo(id) {
    const g = SB.elementFor(id);
    const ctm = SB.pageCTM();
    const inv = ctm && SB.matInv(ctm);
    if (!g || !inv) return false;
    const r = g.getBoundingClientRect();
    const a = SB.apply(inv, r.left, r.top), z = SB.apply(inv, r.right, r.bottom);
    const vis = SB.visibleWorkspaceRect();
    const size = Math.max(1, Math.max(r.width, r.height));
    const pct0 = SB.zoomPctFromCTM(ctm);
    const want = Math.min(SB.ZOOM_MAX, Math.max(pct0, pct0 * (Math.min(vis.right - vis.left, vis.bottom - vis.top) * 0.25) / size));
    await SB.matchSlidesView(Math.round(want), { x: (a.x + z.x) / 2, y: (a.y + z.y) / 2 }, (vis.left + vis.right) / 2, (vis.top + vis.bottom) / 2);
    await sleep(250);
    return true;
  }

  // ── ⌘-click: pick the object itself, even deep inside groups ───────────
  // Figma's deep select. The innermost object under the pointer is selected
  // directly (⇧ too adds it). Slides never sees the ⌘-click.
  const primaryHeld = (e) => (SB.IS_MAC ? e.metaKey : e.ctrlKey);
  let deepGesture = false;
  function innermostAt(target) {
    const page = SB.currentPageGroup();
    if (!page || !target || !page.contains(target)) return null;
    let g = target.closest && target.closest('g[id^="editor-"]');
    while (g && g !== page && !/^editor-[^-]+$/.test(g.id)) g = g.parentNode && g.parentNode.closest('g[id^="editor-"]');
    return g && g !== page ? g.id.slice('editor-'.length) : null;
  }
  // ⌘-clicks are handled one after another, never dropped, so a second
  // click that lands while the first is still being worked out counts.
  let deepQueue = Promise.resolve();
  function onDeepClick(e) {
    if (!e.isTrusted || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
    if (e.type === 'pointerdown' || e.type === 'mousedown') {
      if (e.button !== 0 || !primaryHeld(e) || e.altKey) { if (e.type === 'pointerdown') deepGesture = false; return; }
      const id = innermostAt(e.target);
      if (!id) { if (e.type === 'pointerdown') deepGesture = false; return; }
      e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
      if (e.type === 'pointerdown') {
        deepGesture = true;
        const at = { x: e.clientX, y: e.clientY, t: e.target }, add = e.shiftKey;
        deepQueue = deepQueue.then(async () => {
          for (let i = 0; i < 100 && busy && !probing; i++) await sleep(30);
          if (!themeKnown()) await probeTheme();
          if (isThemeObject(id)) {
            if (askTwice('theme', id, 'Part of the theme, so changes here won’t stick. ⌘-click it again to edit it in the theme builder.')) await openThemeBuilder(id);
            return;
          }
          busy = true;
          try { await deepSelect(id, add, at); } finally { busy = false; refreshSelection(); }
        }).catch(() => {});
      }
      return;
    }
    if (!deepGesture) return;
    e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
    if (e.type === 'click') deepGesture = false;
  }

  // ── ⌘ held over the slide: outline what a ⌘-click would pick ───────────
  let hoverBox = null, hoverPt = null;
  function paintHover(id) {
    if (!hoverBox) return;
    const g = id && SB.elementFor(id);
    const r = g && g.getBoundingClientRect();
    if (!r || !r.width) { hoverBox.style.display = 'none'; hoverBox._id = null; return; }
    const theme = isThemeObject(id);
    const armed = !!(ask && ask.id === id && ask.kind === 'theme' && Date.now() < ask.until);
    hoverBox._id = id;
    hoverBox.className = 'hov' + (theme ? ' theme' : '') + (armed ? ' armed' : '');
    hoverBox.style.cssText = `display:block;left:${r.left - 2}px;top:${r.top - 2}px;width:${r.width + 4}px;height:${r.height + 4}px;`;
    hoverBox.firstChild.textContent = theme ? (armed ? '⌘-click again: edit in theme builder' : 'Theme object · ⌘-click twice to edit it') : (names[id] || describe(id).label);
  }
  function updateHover(e) {
    if (!hoverBox || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
    if (e && e.clientX !== undefined) hoverPt = { x: e.clientX, y: e.clientY, meta: primaryHeld(e) };
    if (!hoverPt || !hoverPt.meta) { hoverBox.style.display = 'none'; hoverBox._id = null; return; }
    const t = document.elementFromPoint(hoverPt.x, hoverPt.y);
    const id = innermostAt(t);
    if (id && !themeKnown() && !probing) probeTheme();
    paintHover(id);
  }

  // ── Paste SVG code ──────────────────────────────────────────────────────
  // Copied SVG markup pasted onto the slide goes through the same flow as a
  // dropped file: the ghost follows the pointer, click to place. Text boxes
  // being typed in still get the code as text.
  let lastPointer = null;
  document.addEventListener('pointermove', (e) => { lastPointer = { x: e.clientX, y: e.clientY }; }, true);
  function looksLikeSvg(t) {
    const s2 = (t || '').trim();
    return s2.length < 5e6 && /^(<\?xml[\s\S]*?\?>\s*)?(<!--[\s\S]*?-->\s*)*(<!DOCTYPE[^>]*>\s*)?<svg[\s>]/i.test(s2) && /<\/svg>\s*$/i.test(s2);
  }
  const editingText = () => !!document.querySelector('.docs-text-selectionhandle');
  function onPasteSvg(e) {
    if (!e.isTrusted || editingText() || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
    const cd = e.clipboardData;
    if (!cd || [...cd.types].includes(SB.MIME)) return;
    const txt = cd.getData('text/plain');
    if (!looksLikeSvg(txt) || typeof beginInsertFlow !== 'function') return;
    e.preventDefault();
    e.stopPropagation();
    e.stopImmediatePropagation();
    const vis = SB.visibleWorkspaceRect();
    const inside = lastPointer && lastPointer.x > vis.left && lastPointer.x < vis.right && lastPointer.y > vis.top && lastPointer.y < vis.bottom;
    const p = inside ? lastPointer : { x: (vis.left + vis.right) / 2, y: (vis.top + vis.bottom) / 2 };
    const name = ((txt.match(/<title>([^<]{1,60})<\/title>/i) || [])[1] || 'pasted').replace(/[^\w -]+/g, '').trim() || 'pasted';
    beginInsertFlow([new File([txt], name + '.svg', { type: 'image/svg+xml' })], p.x, p.y);
  }

  // ── Slides' own commands ───────────────────────────────────────────────

  // Edit Shape from the rail: the same editor the double-click opens.
  // Slides' own shapes, lines and WordArt convert first (Cancel restores).
  function editShape(tool) {
    const E = self.SVG2S_EDIT;
    if (!E || busy || E.isOpen()) return;
    const sel = SB.readSelection();
    const shapes = (sel || []).filter((x) => x[0] === 3);
    // Nothing selected: draw new shapes with the pen. The pen also draws
    // fresh over anything it can't add to (a picture, text): it is how a
    // mask is drawn over a photo, so it must not say no there (seen live: a
    // picture selected, the pen refused with Edit Shape's message).
    if (!shapes.length || (tool === 'pen' && !shapes.every(SB.isEditableShape))) { E.openEditor([], { blank: true, tool: 'pen' }); return; }
    if (shapes.every(SB.isEditableShape)) { E.openEditor(sel, { tool }); return; }
    if (shapes.every((x) => SB.isEditableShape(x) || SB.convertibleKind(sel, x))) { E.convertAndOpen(sel, { tool }); return; }
    toast("Images, video and charts can't be edited as shapes");
  }

  function groupOp(want) {
    return run('group', async () => {
      const sel = requireSelection();
      const ids = topIdsOf(sel);
      const single = ids.length === 1 ? entryById(sel, ids[0]) : null;
      if (want === 'ungroup' && !(single && single[0] === 2)) throw userError('Select a group to ungroup');
      if (want === 'group' && ids.length < 2) throw userError('Select two or more objects to group');
      if (want === 'group') {
        // Slides won't group a layout placeholder (title, subtitle, body):
        // Arrange › Group stays gray. A copy pasted from the resolved data
        // is the same box with the same text and no tie to the layout, so
        // swap each placeholder for that first (checked live).
        const ph = SB.placeholderIds(SB.readSelectionRaw()).filter((id) => ids.includes(id));
        if (ph.length) {
          const others = ids.filter((id) => !ph.includes(id));
          const before = new Set(SB.topLevelOrder());
          if (!(await selectIds(ph))) throw userError('Couldn’t select the placeholder text to group it');
          const phSel = SB.readSelection();
          if (!phSel || !(await replaceSelection(phSel, phSel))) throw userError('Couldn’t turn the placeholder into a text box to group it');
          const made = SB.topLevelOrder().filter((id) => !before.has(id));
          if (made.length !== ph.length || !(await selectIds([...others, ...made]))) throw userError(`Couldn’t select everything again. Select the objects and press Group once more.`);
          notes.add(ph.length === 1 ? 'The placeholder became a plain text box, since Slides can’t group placeholders' : 'The placeholders became plain text boxes, since Slides can’t group placeholders');
          keyCombo('g', 'KeyG', 71, Object.assign({ altKey: true }, PRIMARY));
          await sleep(250);
          if (topIdsOf(SB.readSelection()).length !== 1) throw userError('Slides wouldn’t group that selection');
          return;
        }
      }
      if (single && single[0] === 2) {
        keyCombo('G', 'KeyG', 71, Object.assign({ altKey: true, shiftKey: true }, PRIMARY));
      } else if (ids.length >= 2) {
        keyCombo('g', 'KeyG', 71, Object.assign({ altKey: true }, PRIMARY));
      } else {
        throw userError('Select two or more objects to group');
      }
      await sleep(250);
    });
  }

  // ── Memory: what our own results were made from ─────────────────────────
  // Keyed by path fingerprint (SB.pathFingerprint): ids change on paste,
  // geometry doesn't. Kept in chrome.storage on this computer.
  //   text:  outlined glyphs → the original text object (font, size, place)
  //   align: an inside/outside stroke → the shape's own outline + position
  const MEM_KEY = 'svgxMemory';
  let memory = {};
  try { chrome.storage.local.get(MEM_KEY, (v) => { memory = (v && v[MEM_KEY]) || {}; }); } catch { /* storage unavailable */ }
  let memT = null;
  function remember(fp, rec) {
    if (!fp) return;
    memory[fp] = Object.assign({ at: Date.now() }, rec);
    const keys = Object.keys(memory);
    if (keys.length > 400) keys.sort((a, b) => memory[a].at - memory[b].at).slice(0, keys.length - 400).forEach((k) => delete memory[k]);
    clearTimeout(memT);
    memT = setTimeout(() => { try { chrome.storage.local.set({ [MEM_KEY]: memory }); } catch { /* storage unavailable */ } }, 300);
  }
  const recall = (fp) => (fp && memory[fp]) || null;
  // Page-unit box of a shape entry, from its payload (w/h through its
  // page transform).
  function entryBox(resolved, e) {
    const M = SB.localToPage(resolved, e);
    const w = SB.getProp(e[4], 8) || 0, h = SB.getProp(e[4], 9) || 0;
    const pts = [[0, 0], [w, 0], [w, h], [0, h]].map(([x, y]) => SB.apply(M, x, y));
    const xs = pts.map((q) => q.x), ys = pts.map((q) => q.y);
    return { minX: Math.min(...xs), minY: Math.min(...ys), maxX: Math.max(...xs), maxY: Math.max(...ys) };
  }
  // The selected outlined text, if we made it: { rec, entry, unitTop }.
  function outlinedTextIn(sel) {
    for (const e of sel || []) {
      if (e[0] !== 3) continue;
      const rec = recall(SB.pathFingerprint(e));
      if (rec && rec.kind === 'text') return { rec, entry: e };
    }
    return null;
  }

  // ── Slides' own commands ───────────────────────────────────────────────
  // Rotate, resize, arrange: Slides' shortcuts, sent as synthetic keys
  // (verified live, Nov 19 2026). Fill, stroke color and weight: Slides'
  // own toolbar menus, opened and picked from with synthetic clicks.
  const NATIVE = {
    rotL15: ['ArrowLeft', 'ArrowLeft', 37, { altKey: true }], rotR15: ['ArrowRight', 'ArrowRight', 39, { altKey: true }],
    rotL1: ['ArrowLeft', 'ArrowLeft', 37, { altKey: true, shiftKey: true }], rotR1: ['ArrowRight', 'ArrowRight', 39, { altKey: true, shiftKey: true }],
    scaleUp: ['k', 'KeyK', 75, SB.IS_MAC ? { metaKey: true, ctrlKey: true } : { ctrlKey: true, altKey: true }],
    scaleDown: ['j', 'KeyJ', 74, SB.IS_MAC ? { metaKey: true, ctrlKey: true } : { ctrlKey: true, altKey: true }],
  };
  function nativeCommand(act) {
    if (!topIdsOf(SB.readSelection()).length) { toast('Select something first'); return; }
    SB.focusTextbox();
    if (NATIVE[act]) keyCombo(...NATIVE[act]);
    else SB.pressArrange(act);
    scheduleRefresh(200);
  }
  function pressEl(n) {
    const r = n.getBoundingClientRect();
    const o = { bubbles: true, cancelable: true, view: window, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2, button: 0 };
    n.dispatchEvent(new MouseEvent('mouseover', o));
    n.dispatchEvent(new MouseEvent('mousedown', o));
    n.dispatchEvent(new MouseEvent('mouseup', o));
    n.dispatchEvent(new MouseEvent('click', o));
  }
  function openSlidesMenu() {
    return [...document.querySelectorAll('.goog-menu')].find((m) => m.getBoundingClientRect().width > 0 && getComputedStyle(m).display !== 'none' && getComputedStyle(m).visibility !== 'hidden');
  }
  function toolbarButton(id) {
    const b = document.getElementById(id);
    return b && b.getBoundingClientRect().width > 0 ? b : null;
  }
  const MENU_IDS = { fill: 'fillColorMenuButton', stroke: 'lineColorMenuButton', weight: 'lineWidthMenuButton' };
  function showSlidesMenu(which) {
    const b = toolbarButton(MENU_IDS[which]);
    if (!b) { toast(which === 'fill' ? 'Select a shape to change its fill' : 'Select a shape or line to change its stroke'); return; }
    pressEl(b);
  }
  async function pickFromMenu(which, test) {
    const b = toolbarButton(MENU_IDS[which]);
    if (!b) return false;
    const hide = document.createElement('style');
    hide.textContent = '.goog-menu, .goog-menu * { opacity: 0 !important; transition: none !important; }';
    document.documentElement.appendChild(hide);
    try {
      pressEl(b);
      let m = null;
      for (let i = 0; i < 40 && !(m = openSlidesMenu()); i++) await sleep(16);
      const item = m && [...m.querySelectorAll('[aria-label], .goog-menuitem')].find(test);
      if (!item) { if (m) pressEl(b); return false; }
      pressEl(item.closest('.goog-menuitem') || item);
      SB.tick();
      await sleep(60);
      return true;
    } finally { hide.remove(); }
  }
  // ── Fill, stroke and text color ────────────────────────────────────────
  // The panel itself is RK.paintPanel (shared with Edit Shape). This is
  // what it reads from and writes to the slide. Nothing is deleted to
  // change a color:
  //   solid color, opacity   Slides' own custom color dialog, driven
  //                           unseen (toolbar button → "+" → hex field,
  //                           which takes #rrggbbaa → OK). The object
  //                           stays the object: same id, animation, link.
  //   none                    Slides' own "Transparent".
  //   gradient                Slides' paint format: a copy of the shape
  //                           with the new fill is pasted, its format
  //                           copied (⌘⌥C), the copy removed, and the
  //                           format pasted onto the original (⌘⌥V).
  //                           Paint format also evens out mixed text
  //                           styles, so a shape whose text has more than
  //                           one style is replaced the old way instead
  //                           (delete and paste; that loses an animation),
  //                           and the panel says so.
  // All checked live, Nov 22 2026. What Slides stores: fill on 14, color
  // 15, opacity 16; stroke on 18, color 19, opacity 20, weight 22;
  // gradient kind 60 (1 linear, 2 radial), stops 61 [[hex, 0..1], …] which
  // must start at 0 and end at 1, angle 62 in radians clockwise from
  // left→right, radial start 73 (0 middle, 1–4 the corners); text color is
  // prop 4 of a run's style record [17, id, null, from, to, [], props].
  let cpop = null;
  const RECENT_KEY = 'paintRecent';
  let recentColors = [];
  try { chrome.storage.local.get(RECENT_KEY, (v) => { recentColors = (v && v[RECENT_KEY]) || []; }); } catch { /* storage unavailable */ }
  const normHex = RK.normHex, mixHex = RK.mixHex;
  function noteRecent(list) {
    const used = list.map((h) => normHex(h)).filter(Boolean).map((c) => c.hex);
    if (!used.length) return;
    recentColors = [...new Set([...used, ...recentColors])].slice(0, 9);
    try { chrome.storage.local.set({ [RECENT_KEY]: recentColors }); } catch { /* storage unavailable */ }
  }
  // The stops as Slides wants them: in order, first at 0, last at 1.
  function slidesStops(stops) {
    const st = stops.slice().sort((a, b) => a.pos - b.pos).map((x) => [x.hex, Math.round(Math.min(1, Math.max(0, x.pos)) * 1e4) / 1e4]);
    if (st[0][1] > 0) st.unshift([st[0][0], 0]);
    if (st[st.length - 1][1] < 1) st.push([st[st.length - 1][0], 1]);
    return st;
  }
  const paintable = (e) => e[0] === 3 && typeof SB.getProp(e[4], 49) !== 'string';
  function readPaint(e, which) {
    const p = e[4];
    if (which === 'stroke') {
      const c = SB.getProp(p, 19), on = SB.getProp(p, 18);
      const a = SB.getProp(p, 20);
      return { mode: on === 0 || typeof c !== 'string' ? 'none' : 'solid', hex: typeof c === 'string' ? c.toUpperCase() : '#000000', alpha: typeof a === 'number' ? a : 1 };
    }
    const c = SB.getProp(p, 15), a = SB.getProp(p, 16), kind = SB.getProp(p, 60), raw = SB.getProp(p, 61);
    const out = { mode: 'solid', hex: typeof c === 'string' ? c.toUpperCase() : '#4285F4', alpha: typeof a === 'number' ? a : 1 };
    if (SB.getProp(p, 14) === 0 || (typeof c !== 'string' && !kind)) out.mode = 'none';
    else if ((kind === 1 || kind === 2) && Array.isArray(raw) && raw.length >= 2) {
      out.mode = kind === 1 ? 'linear' : 'radial';
      out.stops = raw.map((x) => ({ hex: String(x[0]).toUpperCase(), pos: +x[1] || 0 }));
      out.angle = Math.round(((SB.getProp(p, 62) || 0) * 180 / Math.PI) * 10) / 10;
      out.center = SB.getProp(p, 73) || 0;
    }
    return out;
  }
  function writePaint(props, which, st) {
    if (which === 'stroke') {
      [18, 19, 20].forEach((k) => SB.removeProp(props, k));
      if (st.mode === 'none') { props.push(18, 0); return; }
      SB.sharpen(props);
      props.push(18, 1, 19, st.hex);
      if (st.alpha < 0.995) props.push(20, Math.round(st.alpha * 100) / 100);
      const w = SB.getProp(props, 22);
      if (!(typeof w === 'number' && w > 0)) SB.setProp(props, 22, 381);
      return;
    }
    [14, 15, 16, 60, 61, 62, 73, 145].forEach((k) => SB.removeProp(props, k));
    if (st.mode === 'none') { props.push(14, 0); return; }
    if (st.mode === 'solid') {
      props.push(14, 1, 15, st.hex);
      if (st.alpha < 0.995) props.push(16, Math.round(st.alpha * 100) / 100);
      return;
    }
    const stops = slidesStops(st.stops);
    props.push(14, 1, 145, 1, 15, stops[0][0]);
    if (st.alpha < 0.995) props.push(16, Math.round(st.alpha * 100) / 100);
    props.push(60, st.mode === 'linear' ? 1 : 2, 61, stops, 62, st.mode === 'linear' ? Math.round((((st.angle % 360) + 360) % 360) * Math.PI / 180 * 1e4) / 1e4 : 1.5708);
    if (st.mode === 'radial') props.push(73, st.center || 0);
  }
  // The colors a slide draws with, most used first, read object by
  // object (so a picture's hidden base color and selection marks stay out).
  function colorsUnder(roots, cap) {
    const seen = new Map();
    const add = (h) => { if (h) seen.set(h, (seen.get(h) || 0) + 1); };
    roots.forEach(([root, kind]) => {
      const objSel = kind === 'film' ? '[id^="filmstrip-slide-"]' : 'g[id^="editor-"]';
      root.querySelectorAll(objSel).forEach((g) => {
        if (/-bg$|-paragraph-\d+$/.test(g.id)) return;
        if ([...g.querySelectorAll(objSel)].some((c) => !/-bg$|-paragraph-\d+$/.test(c.id))) return;
        const c = colorsOfObject(g, objSel);
        add(c.fill); add(c.stroke); c.texts.forEach(add); c.stops.forEach(add);
      });
    });
    return [...seen.entries()].sort((a, b) => b[1] - a[1]).map((x) => x[0]).slice(0, cap);
  }
  function slideColors() {
    const page = SB.currentPageGroup();
    return page ? colorsUnder([[page, 'page']], 27) : [];
  }
  // Every slide's colors without opening any: the filmstrip draws them all.
  function deckColors() {
    const page = SB.currentPageGroup();
    return colorsUnder([...(page ? [[page, 'page']] : []), ...[...document.querySelectorAll('.punch-filmstrip-thumbnail')].map((t) => [t, 'film'])], 45);
  }
  // ── Live preview ────────────────────────────────────────────────────────
  // While the panel is open the slide shows the color in hand: the drawn
  // paths are repainted in place (Slides draws each shape as a path with
  // fill, fill-opacity, stroke and stroke-opacity attributes). Nothing in
  // the deck changes until ✓; ✕ puts the attributes back. The one-step
  // undo compares pictures of the slide, so it is told to hold off
  // (SB.holdSig) while the slide is wearing a preview.
  let preview = null;
  function drawnPath(id) {
    const g = SB.elementFor(id);
    if (!g) return null;
    // An object's own paths, in order: (a highlight while it is selected,)
    // the drawn shape, then its hit area (fill and stroke opacity 0). The
    // drawn one is the path just before the hit area.
    const own = [...g.querySelectorAll('path')].filter((p) => p.parentNode.closest('g[id^="editor-"]') === g);
    const hit = own.findIndex((p) => p.getAttribute('fill-opacity') === '0' && p.getAttribute('stroke-opacity') === '0');
    if (hit > 0) return own[hit - 1];
    return own.filter((p) => p.getAttribute('opacity') !== '0' && p.hasAttribute('fill')).pop() || null;
  }
  function previewAttr(node, name, value) {
    if (!preview) { preview = { saved: new Map(), defs: [] }; SB.holdSig(true); }
    if (!preview.saved.has(node)) preview.saved.set(node, {});
    const rec = preview.saved.get(node);
    if (!(name in rec)) rec[name] = name === 'style.fill' ? node.style.fill : node.getAttribute(name);
    if (name === 'style.fill') node.style.fill = value;
    else if (value === null) node.removeAttribute(name);
    else node.setAttribute(name, value);
  }
  function clearPreview() {
    if (!preview) return;
    preview.saved.forEach((rec, node) => Object.entries(rec).forEach(([name, v]) => {
      if (name === 'style.fill') node.style.fill = v;
      else if (v === null) node.removeAttribute(name);
      else node.setAttribute(name, v);
    }));
    preview.defs.forEach((d) => d.remove());
    preview = null;
    SB.holdSig(false);
  }
  function previewPaint(which, st, ids) {
    ids.forEach((id, i) => {
      const p = drawnPath(id);
      if (!p) return;
      if (which === 'stroke') {
        if (st.mode === 'none') { previewAttr(p, 'stroke-opacity', '0'); return; }
        previewAttr(p, 'stroke', st.hex);
        previewAttr(p, 'stroke-opacity', String(st.alpha));
        if (!(parseFloat(p.getAttribute('stroke-width')) > 0)) previewAttr(p, 'stroke-width', '381');
        return;
      }
      if (st.mode === 'none') { previewAttr(p, 'fill-opacity', '0'); return; }
      previewAttr(p, 'fill-opacity', String(st.alpha));
      if (st.mode === 'solid') { previewAttr(p, 'fill', st.hex); return; }
      let bb = null;
      try { bb = p.getBBox(); } catch { bb = null; }
      if (!bb || !(bb.width > 0) || !(bb.height > 0)) return;
      const stops = slidesStops(st.stops);
      const geo = SB.gradientGeometry({ kind: st.mode === 'linear' ? 1 : 2, angle: (((st.angle % 360) + 360) % 360) * Math.PI / 180, center: st.center || 0 }, bb.x, bb.y, bb.width, bb.height);
      const gid = 'svg2s-preview-' + i;
      const old = preview && preview.defs.find((d) => d.id === gid);
      if (old) { old.remove(); preview.defs.splice(preview.defs.indexOf(old), 1); }
      const gr = sv(geo.tag, Object.assign({ id: gid, gradientUnits: 'userSpaceOnUse' }, geo.attrs));
      stops.forEach(([c, o]) => gr.append(sv('stop', { offset: o, 'stop-color': c })));
      previewAttr(p, 'fill', `url(#${gid})`);
      p.parentNode.insertBefore(gr, p);
      preview.defs.push(gr);
    });
  }
  // Replace a color: every drawn use of `from` on this slide wears the new one.
  function previewReplace(st) {
    clearPreview();
    const page = SB.currentPageGroup();
    if (!page || !st.from) return;
    page.querySelectorAll('path, text').forEach((n) => {
      if (n.tagName === 'text') { const c = normHex(hex(getComputedStyle(n).fill) || ''); if (c && c.hex === st.from) previewAttr(n, 'style.fill', st.hex); return; }
      if (n.getAttribute('fill-opacity') === '0' && n.getAttribute('stroke-opacity') === '0') return;
      const f = normHex(hex(n.getAttribute('fill') || '') || ''), k = normHex(hex(n.getAttribute('stroke') || '') || '');
      if (f && f.hex === st.from) { previewAttr(n, 'fill', st.hex); if (st.alpha < 0.995) previewAttr(n, 'fill-opacity', String(st.alpha)); }
      if (k && k.hex === st.from && !SELECTION_BLUE.test(n.getAttribute('stroke') || '')) previewAttr(n, 'stroke', st.hex);
    });
  }
  // Highlighted text: Slides draws the highlight as rects inside the
  // paragraph's group, beside the words (each run of words is a <text>).
  // The words under a highlight wear the color. A word only partly
  // highlighted is shown whole or not at all (more than half decides).
  // The selected text boxes' color, and a preview of a new one on all their text.
  function textColorOf() {
    const ids = textIdsOf(SB.readSelection());
    const t = ids.length ? textElements(ids[0])[0] : null;
    return t ? hex(getComputedStyle(t).fill) : null;
  }
  function previewBoxText(st) {
    clearPreview();
    textIdsOf(SB.readSelection()).forEach((id) => textElements(id).forEach((t) => previewAttr(t, 'style.fill', st.hex)));
  }
  function previewText(st) {
    clearPreview();
    const page = SB.currentPageGroup();
    if (!page) return;
    page.querySelectorAll('g[id*="-paragraph-"]').forEach((para) => {
      const marks = [...para.querySelectorAll('rect')].filter((r) => !r.closest('.sketchy-text-content')).map((r) => r.getBoundingClientRect()).filter((b) => b.width > 3 && b.height > 3);
      if (!marks.length) return;
      para.querySelectorAll('text').forEach((t) => {
        const b = t.getBoundingClientRect();
        if (!b.width) return;
        const cy = b.top + b.height / 2;
        const covered = marks.reduce((sum, m) => (cy < m.top || cy > m.bottom ? sum : sum + Math.max(0, Math.min(b.right, m.right) - Math.max(b.left, m.left))), 0);
        if (covered > b.width / 2) previewAttr(t, 'style.fill', st.hex);
      });
    });
  }
  // Stroke weight as it is typed or scrubbed in the toolbar's field.
  let weightIds = null;
  function previewWeight(v) {
    const px = parseFloat(v);
    if (!Number.isFinite(px) || px < 0) return;
    if (!weightIds) weightIds = (SB.readSelection() || []).filter(paintable).map((e) => e[1]);
    weightIds.forEach((id) => {
      const p = drawnPath(id);
      if (!p) return;
      if (px === 0) { previewAttr(p, 'stroke-opacity', '0'); return; }
      if (!p.getAttribute('stroke') || p.getAttribute('stroke') === 'none') previewAttr(p, 'stroke', lastStroke || '#000000');
      if (p.getAttribute('stroke-opacity') !== '1') previewAttr(p, 'stroke-opacity', '1');
      previewAttr(p, 'stroke-width', String(Math.max(1, Math.round(px * 381))));
    });
  }

  // ✓: the still copy is taken while the slide still wears the preview (so
  // nothing jumps back), then the preview comes off and the real change
  // is made underneath.
  async function commitWithPreview(fn) {
    if (!preview) return fn();
    await freeze(null);
    clearPreview();
    try { return await fn(); } finally { await thaw(); }
  }

  function closePaint() {
    if (!cpop) return;
    const c = cpop;
    cpop = null;
    c.done(false); // also takes any preview off the slide
  }
  // Is a stretch of text highlighted (the cursor is in a text box with a
  // range selected)? A copy then carries the words and no object data.
  function textRangeSelected() {
    const tb = SB.textbox();
    if (!tb) return false;
    const dt = new DataTransfer();
    tb.dispatchEvent(new ClipboardEvent('copy', { clipboardData: dt, bubbles: true, cancelable: true }));
    return !dt.getData(SB.MIME) && dt.getData('text/plain').replace(/\n$/, '').length > 0;
  }

  // Slides' own custom color dialog, unseen: `which` is fill, stroke or
  // text. Acts on whatever is selected (objects, or a highlighted stretch
  // of text). The fill dialog's hex field takes #rrggbbaa; the border and
  // text ones take #rrggbb only (no opacity there). Returns true once the
  // dialog has closed on OK. Checked live for all three, Nov 22 2026.
  const COLOR_BUTTON = { fill: 'fillColorMenuButton', stroke: 'lineColorMenuButton', text: 'textColorButton' };
  async function nativeColor(which, st) {
    const b = toolbarButton(COLOR_BUTTON[which]);
    if (!b) { dbg('color dialog:', which, 'toolbar button not showing'); return false; }
    const hide = document.createElement('style');
    hide.textContent = '.goog-menu, .goog-menu *, .docs-material-gm-dialog, .docs-material-gm-dialog *, .modal-dialog-bg, .docs-material-gm-dialog-bg { opacity: 0 !important; transition: none !important; }';
    document.documentElement.appendChild(hide);
    const shown = (n) => n && n.getBoundingClientRect().width > 0 && getComputedStyle(n).display !== 'none' && getComputedStyle(n).visibility !== 'hidden';
    const until = async (f, ms) => { const t = performance.now(); let v; while (!(v = f()) && performance.now() - t < ms) await sleep(16); return v; };
    const field = () => [...document.querySelectorAll('input.docs-material-hex-input')].filter(shown).pop(); // earlier dialogs stay in the page, hidden
    // A color menu still up from the step before would be taken for this
    // button's (seen live: a text color went on as a fill). A press on
    // the page closes any that are open; this button's own menu is the one
    // showing once the button reports itself expanded.
    const shownMenus = () => [...document.querySelectorAll('.goog-menu')].filter(shown);
    const closeMenus = async () => {
      if (!shownMenus().length) return;
      const o = { bubbles: true, cancelable: true, view: window, clientX: 4, clientY: Math.round(window.innerHeight / 2), button: 0 };
      document.body.dispatchEvent(new MouseEvent('mousedown', o));
      document.body.dispatchEvent(new MouseEvent('mouseup', o));
      await until(() => !shownMenus().length, 300);
    };
    try {
      await closeMenus();
      pressEl(b);
      const menu = await until(() => b.getAttribute('aria-expanded') === 'true' && shownMenus().find((m) => m.querySelector('.docs-customcolorpalette-add-custom-color-button')), 700);
      if (!menu) { dbg('color dialog:', which, 'menu did not open'); return false; }
      // The fill menu opens on whichever of Solid / Gradient was used last.
      const solid = [...menu.querySelectorAll('[role="tab"]')].find((t) => /^\s*Solid\s*$/.test(t.textContent || ''));
      if (solid && solid.getAttribute('aria-selected') !== 'true') { pressEl(solid); await sleep(60); }
      // The menu holds one "+" per tab; only the Solid tab's is showing now.
      const add = [...menu.querySelectorAll('.docs-customcolorpalette-add-custom-color-button')].find(shown);
      if (!add) { pressEl(b); return false; }
      pressEl(add);
      const inp = await until(field, 900);
      if (!inp) return false;
      const withAlpha = inp.value.trim().length > 7;
      inp.focus();
      inp.value = (withAlpha ? hex8(st) : st.hex).toLowerCase();
      inp.dispatchEvent(new InputEvent('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      inp.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, key: 'f' }));
      await sleep(80);
      const dlg = inp.closest('.docs-material-gm-dialog') || inp.closest('[role="dialog"]') || document;
      const ok = [...dlg.querySelectorAll('.docs-material-button, button, [role="button"]')].find((n) => shown(n) && /^\s*OK\s*$/.test(n.textContent || ''));
      if (!ok) return false;
      pressEl(ok);
      SB.tick();
      await until(() => !field(), 900);
      await sleep(30);
      await closeMenus();
      return !field();
    } finally {
      // Never leave a dialog or menu open and invisible.
      const left = field();
      if (left) {
        const dlg = left.closest('.docs-material-gm-dialog') || document;
        const cancel = [...dlg.querySelectorAll('.docs-material-button, button, [role="button"]')].find((n) => /^\s*Cancel\s*$/.test(n.textContent || ''));
        if (cancel) pressEl(cancel);
      }
      hide.remove();
    }
  }
  const hex8 = (st) => st.hex + Math.round(Math.min(1, Math.max(0, st.alpha)) * 255).toString(16).padStart(2, '0');
  // Text of one object: are its letters all one style? (Paint format would
  // make them so.) Paragraph-only records (alignment, spacing) don't count.
  const CHAR_KEYS = new Set([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
  function charRuns(resolved, id) {
    return resolved.filter((e) => e[0] === 17 && e[1] === id && Array.isArray(e[6]) && e[6].some((k, i) => i % 2 === 0 && CHAR_KEYS.has(k)));
  }
  const oneTextStyle = (resolved, id) => new Set(charRuns(resolved, id).map((e) => JSON.stringify(e[6]))).size <= 1;
  // Give one object a look through Slides' paint format: paste `model` (a
  // copy of it with the new look), copy its format, remove it, paste the
  // format on the original. The original is never deleted.
  async function paintFormat(id, model) {
    SB.exactMacro(); // paste, delete, paste format: all three have to be undone
    SB.paste(model);
    const shapeId = model.find((e) => e[0] === 3)[1];
    const temp = await SB.waitForSelection((x) => x.filter((e) => e[0] === 3).length === 1 && !entryById(x, id));
    if (!temp) return false;
    keyCombo('c', 'KeyC', 67, Object.assign({ altKey: true }, PRIMARY), true);
    await sleep(120);
    const tempId = topIdsOf(temp)[0];
    SB.pressKey('Delete');
    for (let i = 0; i < 12 && SB.elementFor(tempId); i++) await sleep(40);
    if (SB.elementFor(tempId)) return false;
    if (!(await selectIds([id]))) return false;
    keyCombo('v', 'KeyV', 86, Object.assign({ altKey: true }, PRIMARY));
    await sleep(220);
    void shapeId;
    return true;
  }
  // A stand-alone copy of one shape (and its text) at the top level.
  function modelOf(resolved, e, change) {
    const c = clone(e);
    const id = SB.newId();
    c[1] = id;
    c[3] = SB.localToPage(resolved, e) || c[3];
    change(c[4]);
    return [c, ...resolved.filter((x) => (x[0] === 15 || x[0] === 17) && x[1] === e[1]).map((x) => { const t = clone(x); t[1] = id; return t; })];
  }
  function applyPaintState(which, st) {
    // The in-between states (menus, a copy pasted and removed, the
    // selection moving) happen under a still copy of the slide.
    return run(which === 'text' ? 'text color' : which === 'fill' ? 'fill' : 'stroke color', () => frozenWhile(null, async () => {
      touched = true;
      if (which === 'text') {
        SB.focusTextbox();
        if (!(await nativeColor('text', st))) throw userError('Couldn’t reach Slides’ text color here. Use the Slides menu.');
        noteRecent([st.hex]);
        return;
      }
      const sel = requireSelection();
      const ids = topIdsOf(sel);
      const shapes = sel.filter(paintable);
      if (!shapes.length) throw userError('Nothing selected can take a ' + (which === 'fill' ? 'fill' : 'stroke'));
      // A picture in the selection (a masked image grouped with its shape):
      // Slides' fill would land on the picture too and wipe it out, so the
      // shapes are done one at a time and the picture is left alone.
      const withPicture = sel.some((e) => e[0] === 3 && !paintable(e));
      if (withPicture && which === 'fill' && st.mode !== 'none') throw userError('A fill here would cover the masked image. Click the shape inside the group to fill it on its own.');
      const onEach = async (fn) => {
        if (!withPicture) return fn();
        for (const e of shapes) { if (!(await quickSelect([e[1]]))) return false; if (!(await fn())) return false; }
        await quickSelect(ids);
        return true;
      };
      // Slides' border dialog has no opacity, so a see-through stroke goes the paint-format way below.
      if (st.mode === 'solid' && (which === 'fill' || st.alpha >= 0.995)) {
        if (!(await onEach(() => nativeColor(which, st)))) throw userError('Couldn’t reach Slides’ color dialog here (is its toolbar button hidden under ⋮?). Use the Slides menu.');
        noteRecent([st.hex]);
        return;
      }
      if (st.mode === 'none') {
        if (!(await onEach(() => pickFromMenu(which, (n) => /^\s*Transparent\s*$/.test(n.textContent || ''))))) throw userError('Couldn’t turn the ' + (which === 'fill' ? 'fill' : 'stroke') + ' off here. Use the Slides menu.');
        return;
      }
      // Gradient: paint format where the text allows it.
      // One way or the other for the whole selection, never both: the two
      // are undone differently (see SB.exactMacro).
      const mixed = shapes.some((e) => !oneTextStyle(sel, e[1]));
      const safe = mixed ? [] : shapes;
      const rest = mixed ? shapes : [];
      await frozenWhile(null, async () => {
        for (const e of safe) {
          const ok = await paintFormat(e[1], modelOf(sel, e, (props) => writePaint(props, which, st)));
          if (!ok) throw userError('Slides wouldn’t take the change on one of the shapes');
        }
      });
      if (rest.length) {
        if (!(await selectIds(rest.map((e) => e[1])))) throw userError('Couldn’t select the shapes with mixed text to change them');
        const part = requireSelection();
        const out = part.map((e) => { if (!paintable(e)) return e; const c = clone(e); writePaint(c[4], which, st); return c; });
        await replaceSelection(part, out);
        notes.add(rest.length === 1 ? 'One shape has text in more than one style, so it was replaced to take the gradient (an animation on it is lost)' : `${rest.length} shapes have text in more than one style, so they were replaced to take the gradient (animations on them are lost)`);
      } else {
        await selectIds(ids);
      }
      noteRecent(st.mode === 'solid' ? [st.hex] : st.stops.map((x) => x.hex));
      toastNotes();
    }));
  }

  // ── Replace a color everywhere on the slide (or the deck) ─────────────
  // With nothing selected the panel asks which color to change and what
  // to. Every use of it changes: fills, strokes, gradient stops and text.
  //
  // What uses a color is read from the drawing, not by selecting
  // everything and copying it: Slides draws each object as a group with
  // the object's id, on the open slide (g#editor-<id>) and, for every
  // slide in the deck, in the filmstrip (#filmstrip-slide-<n>-<id> inside
  // a thumbnail that carries data-slide-page-id). So which slides use a
  // color, and which objects on them, is known before anything is
  // touched; slides that don't use it are never opened, and on a slide
  // only the objects that do are selected. (Checked live, Nov 22 2026.)
  const sameHex = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toUpperCase() === b.toUpperCase();
  const hexOf = (raw) => { const c = raw && !/^url\(/.test(raw) ? normHex(hex(raw) || '') : null; return c ? c.hex : null; };
  // One object's colors. `objSel` matches object groups under `root`.
  function colorsOfObject(g, objSel) {
    const mine = (n) => { let p = n.parentNode.closest(objSel); while (p && /-paragraph-\d+$/.test(p.id)) p = p.parentNode.closest(objSel); return p === g; };
    const out = { fill: null, stroke: null, texts: [], stops: [] };
    // A picture (plain or masked) has a base color under it that never shows: not a use.
    if ([...g.querySelectorAll('image')].some(mine)) return out;
    const paths = [...g.querySelectorAll('path')].filter(mine).filter((p) => !(p.getAttribute('fill-opacity') === '0' && p.getAttribute('stroke-opacity') === '0') && p.getAttribute('opacity') !== '0' && !SELECTION_BLUE.test(p.getAttribute('stroke') || ''));
    const p = paths.filter((x) => x.hasAttribute('fill') || x.hasAttribute('stroke')).pop();
    if (p) {
      const f = p.getAttribute('fill') || '';
      const m = /^url\(["']?#([^"')]+)/.exec(f);
      if (m) { const gr = (g.ownerSVGElement || document).querySelector('[id="' + m[1] + '"]') || document.getElementById(m[1]); if (gr) out.stops = [...gr.querySelectorAll('stop')].map((st) => hexOf(st.getAttribute('stop-color'))).filter(Boolean); }
      else if (p.getAttribute('fill-opacity') !== '0') out.fill = hexOf(f);
      if (p.getAttribute('stroke-opacity') !== '0' && parseFloat(p.getAttribute('stroke-width')) > 0) out.stroke = hexOf(p.getAttribute('stroke') || '');
    }
    out.texts = [...g.querySelectorAll('text')].filter(mine).map((t) => hexOf(t.style.fill || t.getAttribute('fill') || '')).filter(Boolean);
    return out;
  }
  // Every object under `root` that draws with `from`, by what it uses it for.
  function usesOf(root, from, kind) {
    const objSel = kind === 'film' ? '[id^="filmstrip-slide-"]' : 'g[id^="editor-"]';
    const strip = kind === 'film' ? /^filmstrip-slide-\d+-/ : /^editor-/;
    const res = { fills: [], strokes: [], wholeText: [], partText: [], grads: [], known: false };
    root.querySelectorAll(objSel).forEach((g) => {
      if (g === root || /-bg$|-paragraph-\d+$/.test(g.id)) return;
      res.known = true;
      if ([...g.querySelectorAll(objSel)].some((c) => !/-bg$|-paragraph-\d+$/.test(c.id))) return; // a group: its children carry the paint
      const id = g.id.replace(strip, '');
      const c = colorsOfObject(g, objSel);
      if (sameHex(c.fill, from)) res.fills.push(id);
      if (sameHex(c.stroke, from)) res.strokes.push(id);
      if (c.stops.some((x) => sameHex(x, from))) res.grads.push(id);
      if (c.texts.some((x) => sameHex(x, from))) (c.texts.every((x) => sameHex(x, from)) ? res.wholeText : res.partText).push(id);
    });
    res.count = res.fills.length + res.strokes.length + res.wholeText.length + res.partText.length + res.grads.length;
    return res;
  }
  // The deck, slide by slide: { pageId, uses } in filmstrip order. A
  // thumbnail Slides hasn't drawn yet (far down a long deck) is "unknown"
  // and gets opened to be sure.
  function deckUses(from) {
    return [...document.querySelectorAll('.punch-filmstrip-thumbnail')].map((t) => ({ pageId: t.getAttribute('data-slide-page-id'), uses: usesOf(t, from, 'film') }));
  }
  const currentPageId = () => { const g = SB.currentPageGroup(); return g ? g.id.replace(/^editor-/, '') : null; };
  // Open a slide by its id (the address bar's #slide=id.…), which is quick
  // and leaves the keyboard with the canvas, unlike a filmstrip click.
  async function openSlide(pageId) {
    if (currentPageId() === pageId) return true;
    location.hash = '#slide=id.' + pageId;
    for (let k = 0; k < 150 && currentPageId() !== pageId; k++) await sleep(20);
    if (currentPageId() !== pageId) return false;
    // Its objects are drawn a moment after the page appears.
    const page = SB.currentPageGroup();
    let last = -1;
    for (let k = 0; k < 20; k++) { const n = page.querySelectorAll('g[id^="editor-"]').length; if (n === last) break; last = n; await sleep(30); }
    return true;
  }
  const clearSel = async () => { if (!SB.readSelection() && !textRangeSelected()) return; SB.focusTextbox(); SB.pressKey('Escape'); await sleep(25); if (SB.readSelection()) { SB.pressKey('Escape'); await sleep(25); } };
  // Several top-level objects at once: click the first, shift-click the
  // rest without stopping to read the selection in between, check once.
  async function quickSelect(ids) {
    const inner = ids.some((id) => ancestorsOf(id).length);
    if (ids.length > 1 && !inner) {
      const pts = ids.map((id) => visiblePoint(id));
      if (pts.every(Boolean)) {
        await clearSel();
        clickAt(pts[0], false);
        for (let i = 1; i < pts.length; i++) clickAt(pts[i], true);
        await sleep(40);
        await outOfText();
        if (sameSet(topIdsOf(SB.readSelection()), ids)) return true;
      }
    }
    await clearSel();
    return selectIds(ids);
  }
  async function replaceOnSlide(from, st) {
    const page = SB.currentPageGroup();
    if (!page) return 0;
    const t0 = performance.now();
    const u = usesOf(page, from, 'page');
    dbg('replace on', page.id, 'fills', u.fills.length, 'strokes', u.strokes.length, 'text', u.wholeText.length, 'part text', u.partText.length, 'gradients', u.grads.length);
    if (!u.count) return 0;
    let n = 0;
    // Objects at the top level go together; an object inside a group can't
    // be selected along with anything outside it, so those go one by one.
    const each = async (list, which) => {
      const tops = list.filter((id) => !ancestorsOf(id).length), inner = list.filter((id) => ancestorsOf(id).length);
      for (const group of [tops, ...inner.map((id) => [id])]) {
        if (!group.length) continue;
        const picked = await quickSelect(group);
        const done = picked && await nativeColor(which, st);
        dbg('  ', which, group.length, 'selected', picked, 'changed', !!done, Math.round(performance.now() - t0) + 'ms');
        if (done) n += group.length;
      }
    };
    await each(u.fills, 'fill');
    await each(u.strokes, 'stroke');
    await each(u.wholeText, 'text');
    const swapStops = (props) => SB.setProp(props, 61, SB.getProp(props, 61).map((x) => (sameHex(x[0], from) ? [st.hex, x[1]] : x)));
    // Gradients by paint format, unless something here has to be replaced
    // anyway (text in several colors): then they go with it, so one run
    // has one kind of undo.
    const viaReplace = [...u.partText];
    for (const id of u.grads) {
      if (u.partText.length) { viaReplace.includes(id) || viaReplace.push(id); continue; }
      if (!(await quickSelect([id]))) continue;
      const sel = SB.readSelection();
      const e = sel && entryById(sel, id);
      if (!e || !SB.getProp(e[4], 61)) continue;
      if (!oneTextStyle(sel, id)) { viaReplace.push(id); continue; }
      const ok = await paintFormat(id, modelOf(sel, e, swapStops));
      dbg('   gradient by paint format', ok, Math.round(performance.now() - t0) + 'ms');
      if (ok) n++;
    }
    if (viaReplace.length && await quickSelect([...new Set(viaReplace.map((id) => SB.topLevelIdOf(id) || id))])) {
      const part = SB.readSelection();
      if (part) {
        const out = part.map((e) => {
          if (e[0] === 17 && viaReplace.includes(e[1]) && Array.isArray(e[6]) && sameHex(SB.getProp(e[6], 4), from)) { const c = clone(e); SB.setProp(c[6], 4, st.hex); return c; }
          if (e[0] === 3 && viaReplace.includes(e[1]) && SB.getProp(e[4], 60) && Array.isArray(SB.getProp(e[4], 61))) { const c = clone(e); swapStops(c[4]); return c; }
          return e;
        });
        if (await replaceSelectionNow(part, out, { reselect: false })) { n += viaReplace.length; notes.add('Objects with text in several colors were replaced to change part of it (animations on them are lost)'); }
      }
    }
    await clearSel();
    dbg('replace on', page.id, 'done', n, Math.round(performance.now() - t0) + 'ms');
    return n;
  }
  // A still copy over the filmstrip while slides are walked through.
  function freezeFilmstrip() {
    const f = document.querySelector('.punch-filmstrip-scroll') || document.querySelector('.filmstrip');
    if (!f) return null;
    const r = f.getBoundingClientRect();
    if (!r.width) return null;
    const c = f.cloneNode(true);
    c.querySelectorAll('[id]').forEach((n) => n.removeAttribute('id'));
    c.removeAttribute('id');
    const top = f.scrollTop;
    const cover = document.createElement('div');
    cover.setAttribute('aria-hidden', 'true');
    cover.style.cssText = `position:fixed;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;z-index:2;pointer-events:none;overflow:hidden;background:${getComputedStyle(f).backgroundColor && !/rgba\(.*,\s*0\)$/.test(getComputedStyle(f).backgroundColor) && getComputedStyle(f).backgroundColor !== 'transparent' ? getComputedStyle(f).backgroundColor : '#f9fbfd'};`;
    c.style.cssText += ';position:absolute;left:0;top:0;width:100%;height:100%;margin:0;';
    cover.append(c);
    document.documentElement.insertBefore(cover, host || null);
    c.scrollTop = top;
    return cover;
  }
  function replaceColor(st) {
    return run('replace color', () => frozenWhile(null, async () => {
      touched = true;
      let n = 0, slides = 1;
      if (!st.deck) {
        n = await replaceOnSlide(st.from, st);
      } else {
        // This slide first so its steps are the last to be undone, then
        // every other slide the filmstrip shows using the color.
        SB.forceMacro();
        SB.exactMacro();
        const home = currentPageId();
        const plan = deckUses(st.from).filter((x) => x.pageId && x.pageId !== home && (x.uses.count || !x.uses.known));
        const total = plan.length + 1;
        dbg('replace deck: home', home, 'other slides to open', plan.map((x) => x.pageId + ':' + (x.uses.known ? x.uses.count : '?')).join(' '));
        const cover = freezeFilmstrip();
        try {
          progress(`Replacing the color: slide 1 of ${total}`, 0);
          n += await replaceOnSlide(st.from, st);
          let done = 1;
          for (const x of plan) {
            progress(`Replacing the color: slide ${done + 1} of ${total}`, done / total);
            if (await openSlide(x.pageId)) n += await replaceOnSlide(st.from, st);
            else dbg('replace deck: could not open', x.pageId);
            done++;
          }
          slides = total;
          progress('Replacing the color: finishing', 1);
          await openSlide(home);
        } finally {
          if (cover) cover.remove();
        }
      }
      noteRecent([st.hex]);
      notes.add(n ? `Changed ${st.from} in ${n} place${n === 1 ? '' : 's'}${st.deck ? ` on ${slides} slide${slides === 1 ? '' : 's'}` : ''}` : `Nothing on ${st.deck ? 'these slides' : 'this slide'} uses ${st.from} in a way that could be changed`);
      toastNotes();
    }));
  }

  async function openPaint(which, btnAct) {
    btnAct = btnAct || which;
    if (cpop) { const same = cpop.act === btnAct; closePaint(); if (same) return; }
    if (busy || adjust) return;
    const btn = rail.querySelector(`[data-act="${btnAct}"]`);
    const br = (btn && btn.getBoundingClientRect().width ? btn : rail).getBoundingClientRect();
    const base = { anchor: { left: br.left, right: br.right, top: br.top }, slide: slideColors(), recent: recentColors, act: which,
      tips: (n) => rk.attachTips(n, 'right'), onClose: () => { cpop = null; rk.setOn(which, false); SB.focusTextbox(); } };
    base.act = btnAct;
    base.onClose = () => { cpop = null; rk.setOn(btnAct, false); SB.focusTextbox(); };
    const open = (o) => { cpop = Object.assign(RK.paintPanel(root, Object.assign({}, base, o)), { act: btnAct }); rk.setOn(btnAct, true); };
    // Text color for whole text boxes (the text rail's button): Slides' own
    // text color dialog acts on every selected box's text.
    if (which === 'textColor') {
      await outOfText();
      if (!textIdsOf(SB.readSelection()).length) { toast('Select a text box first'); return; }
      open({ which: 'text', title: 'Text color', modes: [['solid', 'Solid']], noAlpha: true, state: { mode: 'solid', hex: textColorOf() || '#000000', alpha: 1 },
        onMenu: () => { const tb = toolbarButton(COLOR_BUTTON.text); if (tb) pressEl(tb); },
        live: true, onChange: (st) => previewBoxText(st),
        onDone: (keep, st) => { if (keep) commitWithPreview(() => applyPaintState('text', st)); else clearPreview(); } });
      return;
    }
    // Highlighted text: the color goes to the text, not its box.
    if (textRangeSelected()) {
      if (which === 'stroke') { showSlidesMenu('stroke'); return; }
      open({ which: 'text', title: 'Text color', modes: [['solid', 'Solid']], noAlpha: true, state: { mode: 'solid', hex: '#000000', alpha: 1 },
        live: true, onChange: (st) => previewText(st),
        onMenu: () => { const b = toolbarButton(COLOR_BUTTON.text); if (b) pressEl(b); },
        onDone: (keep, st) => { if (keep) commitWithPreview(() => applyPaintState('text', st)); else clearPreview(); } });
      return;
    }
    await outOfText();
    const sel = SB.readSelection();
    const shapes = (sel || []).filter(paintable);
    if (!topIdsOf(sel).length) {
      // Nothing selected: change a color wherever the slide uses it.
      open({ which: 'replace', title: 'Replace a color', modes: [['solid', 'Solid']], state: { mode: 'solid', hex: '#4285F4', alpha: 1 },
        live: true, onChange: (st) => previewReplace(st),
        replace: { deck: document.querySelectorAll('.punch-filmstrip-thumbnail').length > 1, deckColors },
        onDone: (keep, st) => { if (keep && st.from) commitWithPreview(() => replaceColor(st)); else clearPreview(); } });
      return;
    }
    if (!shapes.length) { showSlidesMenu(which); return; }
    const modes = which === 'fill' ? [['solid', 'Solid'], ['linear', 'Linear'], ['radial', 'Radial'], ['none', 'None']] : [['solid', 'Solid'], ['none', 'None']];
    const liveIds = shapes.map((e) => e[1]);
    // When the selection shares one solid color, the same panel can change
    // that color across the slide or the deck (one color door: Replace a
    // color, started from what's selected).
    const paints = shapes.map((e) => readPaint(e, which));
    const one = paints.every((p) => p.mode === 'solid' && p.hex === paints[0].hex) ? paints[0].hex : null;
    open({ which, title: which === 'fill' ? 'Fill' : 'Stroke', modes, state: readPaint(shapes[0], which),
      scope: one ? { from: one, deck: document.querySelectorAll('.punch-filmstrip-thumbnail').length > 1 } : null,
      live: true, onChange: (st) => (st.scope && st.scope !== 'sel' ? previewReplace(st) : previewPaint(which, st, liveIds)),
      onMenu: () => showSlidesMenu(which), onDone: (keep, st) => {
        if (!keep) { clearPreview(); return; }
        if (st.scope && st.scope !== 'sel') commitWithPreview(() => replaceColor(Object.assign({}, st, { from: one, deck: st.scope === 'deck' })));
        else commitWithPreview(() => applyPaintState(which, st));
      } });
  }

  let lastStroke = null; // color to bring back when stroke goes on again
  function selectionStroke() {
    const inv = pageInv() || [1, 0, 0, 1, 0, 0];
    let best = null;
    const sel = SB.readSelection() || [];
    topIdsOf(sel).forEach((id) => (objectPaths(id, inv) || []).forEach((p) => { if (p.hasStroke && (!best || p.sw > best.sw)) best = p; }));
    // A text box's border: from its data.
    if (!best) textIdsOf(sel).forEach((id) => {
      const e = entryById(sel, id);
      if (!e || !Array.isArray(e[4]) || SB.getProp(e[4], 18) !== 1) return;
      const sw = SB.getProp(e[4], 22) || 9525;
      if (!best || sw > best.sw) best = { hasStroke: true, sw, stroke: SB.getProp(e[4], 19) || '#000000' };
    });
    return best;
  }
  // Several menu picks (stroke back on, then a weight) undo as one.
  async function asOne(name, fn) {
    SB.beginMacro(name);
    try { return await fn(); } finally { SB.endMacro(); }
  }
  async function strokeToggle() {
    const cur = selectionStroke();
    if (cur) {
      lastStroke = cur.stroke;
      if (!(await pickFromMenu('stroke', (n) => /^\s*Transparent\s*$/.test(n.textContent || '')))) toast('Couldn’t turn the stroke off here');
      return;
    }
    const want = (lastStroke || '').toLowerCase();
    const ok = (want && await pickFromMenu('stroke', (n) => (n.getAttribute('aria-label') || '').toLowerCase().includes(want)))
      || await pickFromMenu('stroke', (n) => (n.getAttribute('aria-label') || '') === 'black');
    // Slides' menu keeps the object (its animation and link), so its corners
    // stay as Slides draws them; Sharp corners in the toolbar changes them.
    if (!ok) toast('Select a shape or line to change its stroke');
  }
  async function strokeStep(dir) {
    const cur = selectionStroke();
    const px = cur ? cur.sw / 381 : 0;
    const W = SB.WEIGHTS;
    const w = dir > 0 ? (W.find((v) => v > px + 0.25) || W[W.length - 1]) : [...W].reverse().find((v) => v < px - 0.25);
    if (!w) { if (cur) await strokeToggle(); return; }
    if (!cur) await strokeToggle();
    if (!(await pickFromMenu('weight', (n) => (n.textContent || '').trim() === w + 'px'))) toast('Select a shape or line to change its stroke');
  }

  // Exact stroke weight. Slides' own weights go through its menu (one undo
  // step); anything else is written into the shapes' own data and pasted
  // back in place, which Slides renders exactly (3.5 px verified live on a
  // native preset, Nov 19 2026). 0 turns the stroke off.
  function setStrokeWeight(v) {
    const px = parseFloat(v);
    if (!Number.isFinite(px) || px < 0) return;
    if (px === 0) { if (selectionStroke()) strokeToggle(); return; }
    return run('stroke weight', async () => {
      const aligned = (SB.readSelection() || []).some((e) => e[0] === 3 && alignOf(e) !== 'center');
      if (aligned) {
        const sel0 = requireSelection();
        const out0 = sel0.map((e) => (e[0] === 3 && alignOf(e) !== 'center' ? bakeAlign(e, sel0, alignOf(e), px) || e : e));
        await replaceSelection(sel0, out0, { srcOf: {} });
        return;
      }
      if (SB.WEIGHTS.includes(px)) {
        if (!selectionStroke()) await strokeToggle();
        if (await pickFromMenu('weight', (n) => (n.textContent || '').trim() === px + 'px')) return;
      }
      const sel = requireSelection();
      const out = clone(sel);
      let n = 0;
      out.forEach((e) => {
        if (e[0] !== 3 || !Array.isArray(e[4])) return;
        const props = e[4];
        if (SB.getProp(props, 19) === undefined && SB.getProp(props, 18) !== 1) SB.setProp(props, 19, lastStroke || '#000000');
        if (SB.getProp(props, 18) !== undefined) SB.setProp(props, 18, 1);
        SB.sharpen(props);
        SB.setProp(props, 22, Math.max(1, Math.round(px * 381)));
        n++;
      });
      if (!n) throw userError('Select a shape or line to change its stroke');
      await replaceSelection(sel, out, { srcOf: {} });
    });
  }

  // Every command, from the rail, a flyout or a shortcut.
  // Every command is noted as one change (see SB.beginMacro), so one-press
  // undo knows when a single-step Slides command (group, a menu pick) has
  // moved the slide on. Edit Shape and the palette note their own.
  const UNNOTED = new Set(['edit', 'pen', 'layers', 'palette', 'collapse', 'expand', 'toggleRail', 'themeBuilder', 'textNew']);
  function command(act) {
    if (busy && act !== 'layers') return;
    if (UNNOTED.has(act)) return commandNow(act);
    SB.beginMacro(act);
    let r;
    try { r = commandNow(act); } catch (err) { SB.endMacro(); throw err; }
    // Our own operations end when they finish; Slides' own keys land a
    // moment later, so give those time.
    if (r && typeof r.then === 'function') r.finally(() => SB.endMacro());
    else setTimeout(() => SB.endMacro(), 300);
    return r;
  }
  function commandNow(act) {
    switch (act) {
      case 'edit': return editShape('direct');
      case 'pen': return editShape('pen');
      case 'icons': if (self.SVG2S_ICONS) self.SVG2S_ICONS.toggle(); return undefined;
      case 'insertFile': if (self.SVG2S_ICONS) self.SVG2S_ICONS.chooseFiles(); return undefined;
      case 'layers':
        // From the closed toolbar: open it, then the panel.
        if (collapsed) { setCollapsed(false); return togglePanel(true); }
        return togglePanel();
      case 'forward': case 'backward': case 'front': case 'back':
      case 'rotL15': case 'rotR15': case 'rotL1': case 'rotR1': case 'scaleUp': case 'scaleDown':
        return nativeCommand(act);
      case 'union': case 'subtract': case 'intersect': case 'exclude': return booleanOp(act);
      case 'group': case 'ungroup': return groupOp(act);
      case 'mask': return maskedPicture(SB.readSelection()) ? adjustMask() : maskOp();
      case 'outlineStroke': return outlineStrokeOp();
      case 'outlineText': return outlinedTextIn(SB.readSelection()) ? restoreTextOp() : outlineTextOp();
      case 'restoreText': return restoreTextOp();
      case 'alignLeft': case 'alignHCenter': case 'alignRight': case 'alignTop': case 'alignVMiddle': case 'alignBottom': return alignOp(act);
      case 'distH': return distributeOp('h');
      case 'distV': return distributeOp('v');
      case 'strokeCenter': return strokeAlignOp('center');
      case 'strokeInside': return strokeAlignOp('inside');
      case 'strokeOutside': return strokeAlignOp('outside');
      case 'joinMiter': case 'joinRound': case 'joinBevel': case 'capButt': case 'capRound': case 'capSquare': return strokeStyleOp(act);
      case 'palette': return openPalette();
      case 'fill': case 'fillColor': return openPaint('fill');
      case 'replaceColor': return openPaint('fill', 'replaceColor');
      case 'textColor': return openPaint('textColor');
      case 'textPill': return toggleTextPill();
      case 'textAlignCycle': return cycleAlign('h');
      case 'textAnchorCycle': return cycleAlign('v');
      case 'textAlignLeft': return commitAlign('h', 'left');
      case 'textAlignCenter': return commitAlign('h', 'center');
      case 'textAlignRight': return commitAlign('h', 'right');
      case 'textAlignJustify': return commitAlign('h', 'justify');
      case 'textAnchorTop': return commitAlign('v', 'top');
      case 'textAnchorMiddle': return commitAlign('v', 'middle');
      case 'textAnchorBottom': return commitAlign('v', 'bottom');
      case 'textCaseUpper': return commitCase('upper');
      case 'textCaseLower': return commitCase('lower');
      case 'textCaseTitle': return commitCase('title');
      case 'stroke': case 'strokeColor': return openPaint('stroke');
      case 'strokeToggle': return strokeToggle();
      case 'strokeThinner': return asOne('stroke', () => strokeStep(-1));
      case 'strokeThicker': return asOne('stroke', () => strokeStep(1));
      case 'collapse': return setCollapsed(true);
      case 'expand': return setCollapsed(false);
      case 'toggleRail': return setCollapsed(!collapsed);
      case 'themeBuilder': return toggleThemeBuilder();
      case 'textNew': return textNewOp();
      case 'textAutoWidth': case 'textAutoHeight': case 'textFixed': case 'textShrink': return textFitOp(FIT_ACT[act]);
      case 'textFitCycle': return textFitOp('cycle');
      case 'textNoPadding': return noPaddingOp();
      default: return undefined;
    }
  }
  // Slides already owns these keys; the rest are ours while shapes are selected.
  const SLIDES_KEYS = new Set(['rotL15', 'rotR15', 'rotL1', 'rotR1', 'scaleUp', 'scaleDown', 'forward', 'backward', 'front', 'back', 'group', 'ungroup']);

  // ── Toast (dark chip under the rail) ────────────────────────────────────
  let toastT = null;
  function toast(msg, ms = 4000) {
    if (!hint) return;
    hint.textContent = msg;
    const r = rail.getBoundingClientRect();
    hint.style.top = Math.min(innerHeight - 40, r.bottom + 8) + 'px';
    hint.style.left = r.left + 'px';
    hint.classList.add('show');
    clearTimeout(toastT);
    toastT = setTimeout(() => hint.classList.remove('show'), ms);
  }
  function toastNotes() {
    if (notes.size) toast([...notes].join(' · '), 6000);
  }

  // ── Icons for the Layers panel (the rail's come from rail-kit.js) ───────
  function icon(parts) {
    const s = sv('svg', { viewBox: '0 0 20 20', 'aria-hidden': 'true' });
    parts.forEach(([d, extra]) => s.append(sv('path', Object.assign({ d, fill: 'currentColor' }, extra || {}))));
    return s;
  }
  const I = {
    eye: icon([['M10 5c-3.6 0-6.4 2.3-7.5 5 1.1 2.7 3.9 5 7.5 5s6.4-2.3 7.5-5c-1.1-2.7-3.9-5-7.5-5Zm0 8.3A3.3 3.3 0 1 1 10 6.7a3.3 3.3 0 0 1 0 6.6Zm0-5a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4Z']]),
    eyeOff: icon([['M3.3 2.2 2.2 3.3l2.4 2.4C3.7 6.6 3 7.7 2.5 9c1.1 2.7 3.9 5 7.5 5 1.2 0 2.3-.3 3.3-.7l2.4 2.4 1.1-1.1ZM10 12.3a3.3 3.3 0 0 1-3.3-3.3c0-.5.1-1 .3-1.4l4.4 4.4c-.4.2-.9.3-1.4.3Zm7.5-3.3c-1.1-2.7-3.9-5-7.5-5-1 0-1.9.2-2.8.5l1.4 1.4c.4-.1.9-.2 1.4-.2a3.3 3.3 0 0 1 3.3 3.3c0 .5-.1 1-.2 1.4l2.1 2.1c.9-.9 1.7-2 2.3-3.5Z']]),
    kShape: icon([['M4 4h12v12H4Z', { fill: 'none', stroke: 'currentColor', 'stroke-width': '1.5' }]]),
    kText: icon([['M5 4h10v2.5h-1.5v-1h-2.75V15H12.5v1.5h-5V15h1.75V5.5H6.5v1H5Z']]),
    kTheme: icon([['M3 3h14v14H3Zm1.5 1.5v11h11v-11Z', { 'fill-rule': 'evenodd' }], ['M6 13V7h1.6l2.4 3 2.4-3H14v6h-1.5V9.3L10 12.3 7.5 9.3V13Z']]),
    kGroup: icon([['M3 3h8v8H3Zm1.5 1.5v5h5v-5ZM9 9h8v8H9Zm1.5 1.5v5h5v-5Z', { 'fill-rule': 'evenodd' }]]),
    kImage: icon([['M3 4h14v12H3Zm1.5 1.5v7.4l3-3 2.5 2.5 2-2 3.5 3.5V5.5ZM13 7a1.5 1.5 0 1 1 0 3 1.5 1.5 0 0 1 0-3Z', { 'fill-rule': 'evenodd' }]]),
    kLine: icon([['M4.5 16.5 3.5 15.5 15.5 3.5l1 1Z']]),
    kIcon: icon([['M6.5 3 10 9H3Z', { fill: 'none', stroke: 'currentColor', 'stroke-width': '1.4', 'stroke-linejoin': 'round' }], ['M11 11h6v6h-6Z', { fill: 'none', stroke: 'currentColor', 'stroke-width': '1.4' }], ['M14 3.2a2.8 2.8 0 1 1 0 5.6 2.8 2.8 0 0 1 0-5.6Z', { fill: 'none', stroke: 'currentColor', 'stroke-width': '1.4' }]]),
  };
  const ic = (k) => I[k].cloneNode(true);

  // ── Rail ────────────────────────────────────────────────────────────────
  let host = null, root = null, rail = null, hint = null, tip = null, panel = null, list = null, rk = null;
  let collapsed = true; // closed until opened from the svgslid.es button
  const L_PAL = SB.SHORTCUT_LABEL.toggleRail + ' · ' + SB.SHORTCUT_LABEL.palette + ' for commands';
  function logoNode() {
    try {
      if (chrome.runtime && chrome.runtime.getURL) return el('img', { src: chrome.runtime.getURL('icons/icon48.png'), alt: '' });
    } catch { /* not in the extension */ }
    return RK.icon('logo');
  }
  const CSS = `
    :host { all: initial; }
    ${RK.CSS}
    .rail { z-index: 3; }
    .hint { position: fixed; z-index: 2147482999; pointer-events: none; background: ${GM.tooltip}; color: ${GM.onTooltip};
            font: 400 12px/16px ${FONT}; padding: 6px 10px; border-radius: 4px; max-width: 320px; opacity: 0; transition: opacity .2s; }
    .hint.show { opacity: .95; }
    .pbar { position: fixed; z-index: 2147482998; transform: translateX(-50%); display: none; align-items: center; gap: 12px; padding: 8px 14px; border-radius: 18px;
            background: #fff; color: #1f1f1f; font: 500 12px/16px ${FONT}; box-shadow: 0 1px 3px rgba(60,64,67,.3), 0 4px 8px 3px rgba(60,64,67,.15); white-space: nowrap; pointer-events: none; }
    .pbar.show { display: flex; }
    .pbar .tr { width: 140px; height: 4px; border-radius: 2px; background: #d3e3fd; overflow: hidden; position: relative; }
    .pbar .tr i { position: absolute; left: 0; top: 0; bottom: 0; background: #0b57d0; border-radius: 2px; transition: width .2s; }
    .pbar.run .tr i { width: 40%; animation: pbar 1.1s ease-in-out infinite; }
    @keyframes pbar { 0% { left: -40%; } 100% { left: 100%; } }
    .madj { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; outline: none; cursor: default; }
    .madj .pic { cursor: move; }
    .madj .edge { fill: none; stroke: #1a73e8; stroke-width: 1.5; vector-effect: non-scaling-stroke; pointer-events: none; }
    .madj .frame { fill: none; stroke: #1a73e8; stroke-width: 1; stroke-dasharray: 4 3; vector-effect: non-scaling-stroke; pointer-events: none; }
    .madj .h { fill: #fff; stroke: #1a73e8; stroke-width: 1.5; cursor: nwse-resize; }
    .madj .h[data-h="1"], .madj .h[data-h="3"] { cursor: nesw-resize; }
    .apill { position: fixed; z-index: 2; display: flex; align-items: center; gap: 10px; height: 30px; padding: 0 8px 0 12px; transform: translateX(-50%);
             background: #303134; color: #f2f2f2; border-radius: 15px; font: 500 12px/16px ${FONT}; box-shadow: 0 1px 3px rgba(0,0,0,.3); white-space: nowrap; }
    .apill .seg { display: flex; align-items: center; gap: 6px; }
    .apill .seg + .seg { border-left: 1px solid rgba(255,255,255,.25); padding-left: 10px; }
    .apill .lb, .apill .u { opacity: .7; }
    .apill input { width: 44px; height: 20px; box-sizing: border-box; border: 0; border-radius: 4px; padding: 0 4px; background: rgba(255,255,255,.12); color: inherit; font: inherit; text-align: right; }
    .apill input::-webkit-inner-spin-button, .apill input::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
    .apill input:focus { outline: 1px solid #a8c7fa; background: rgba(255,255,255,.18); }
    .apill .tx { border: 0; background: rgba(255,255,255,.14); color: inherit; font: inherit; height: 22px; padding: 0 10px; border-radius: 11px; cursor: pointer; }
    .apill .tx:hover { background: rgba(255,255,255,.26); }
    .apill .pb { width: 22px; height: 22px; border-radius: 50%; border: 0; padding: 0; display: grid; place-items: center; cursor: pointer; background: rgba(255,255,255,.14); color: #f2f2f2; }
    .apill .pb svg { width: 14px; height: 14px; display: block; }
    .apill .pb:hover { background: rgba(255,255,255,.26); }
    .apill .pb.ok { background: #a8c7fa; color: #062e6f; }
    .panel { position: fixed; z-index: 2; display: none; flex-direction: column; width: 248px; box-sizing: border-box;
             background: #fff; border-radius: 12px; box-shadow: ${GM.elev2}; font: 400 13px/1 ${FONT}; color: #1f1f1f;
             user-select: none; overflow: hidden; }
    .panel.show { display: flex; }
    .panel.dock { border-radius: 0; box-shadow: 1px 0 0 #dadce0, 4px 0 8px rgba(60,64,67,.08); }
    .tplace { position: fixed; z-index: 2; cursor: text; }
    .tbox { position: fixed; z-index: 2; display: none; pointer-events: none; box-sizing: border-box; border: 1px solid #1a73e8; }
    .tcatch { position: fixed; z-index: 1; display: none; background: transparent; cursor: default; }
    .tlive { position: fixed; z-index: 2; display: none; pointer-events: none; box-sizing: border-box; border: 1px solid #1a73e8; }
    .ph { display: flex; align-items: center; justify-content: space-between; height: 40px; padding: 0 8px 0 14px;
          font: 500 14px/1 ${FONT}; border-bottom: 1px solid #e3e3e3; flex: none; }
    .ph .count { font-weight: 400; color: #5e5e5e; font-size: 12px; margin-left: 6px; }
    .list { overflow-y: auto; padding: 4px 0; flex: 1; position: relative; }
    .row { display: flex; align-items: center; gap: 8px; height: 30px; padding: 0 6px 0 12px; cursor: default; position: relative; }
    .row:hover { background: #f1f3f4; }
    .row.sel { background: ${GM.selected}; }
    .row.hid .nm, .row.hid .kd { opacity: .45; }
    .row .kd { width: 16px; height: 16px; color: #5e5e5e; flex: none; }
    .row { gap: 6px; }
    .row .tw { width: 16px; height: 16px; flex: none; display: flex; align-items: center; justify-content: center; border-radius: 4px; color: #5e5e5e; transition: transform .12s; }
    .row .tw.open { transform: rotate(90deg); }
    .row .tw.none { visibility: hidden; }
    .row .tw:hover { background: ${GM.hover}; }
    .row .tw svg { width: 14px; height: 14px; display: block; }
    .row.child .nm { color: #1f1f1f; }
    .row.theme .kd, .row.theme .nm, .row.theme .tw { opacity: .45; }
    .row.armed { background: #fef7e0; box-shadow: inset 3px 0 0 #f9ab00; }
    .row.armed .nm { opacity: 1 !important; color: #7a4f01; font-weight: 500; }
    .row.armed .eye, .row.armed .th { display: none; }
    .row.theme { cursor: pointer; }
    .hov { position: fixed; z-index: 3; pointer-events: none; border: 1.5px solid ${ACCENT}; border-radius: 2px; display: none; box-sizing: border-box; }
    .hov.theme { border-color: #f9ab00; border-style: dashed; background: rgba(249,171,0,.06); }
    .hov.armed { border-style: solid; background: rgba(249,171,0,.14); }
    .hov .lb { position: absolute; left: -1.5px; top: -22px; white-space: nowrap; font: 500 11px/20px ${FONT}; padding: 0 6px; border-radius: 3px; color: #fff; background: ${ACCENT}; }
    .hov.theme .lb { background: #b06000; }
    .row .th { width: 16px; height: 16px; flex: none; color: #5e5e5e; opacity: .8; }
    .row .th svg { width: 16px; height: 16px; display: block; }
    .row .kd svg { width: 16px; height: 16px; display: block; }
    .row .nm { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .row .nm.auto { color: #444746; }
    .row .nm { flex: 0 1 auto; }
    .row .fill { flex: 1 1 0; min-width: 0; }
    .row .ptag { flex: 0 0 auto; align-self: center; box-sizing: border-box; height: 16px; padding: 0 5px; border-radius: 4px;
                 font: 500 10px/16px 'Google Sans', Roboto, sans-serif; letter-spacing: .1px; white-space: nowrap;
                 background: #1a73e8; color: #fff; }
    .row.theme .ptag, .row.hid .ptag { opacity: .45; }
    .slabel { position: fixed; z-index: 4; font: 500 11px/18px 'Google Sans', Roboto, sans-serif; padding: 0 7px; height: 18px; white-space: nowrap;
              background: #1a73e8; color: #fff; border-radius: 4px 4px 0 0; cursor: pointer; user-select: none; }
    .slabel:hover { background: #1765cc; }
    .slabel .dot { display: inline-block; width: 6px; height: 6px; border-radius: 3px; background: #fbbc04; margin-left: 5px; vertical-align: 1px; }
    .slmenu .hd .own { margin-top: 4px; color: #444746; }
    .slmenu { position: fixed; z-index: 5; display: none; flex-direction: column; min-width: 220px; padding: 6px 0; background: ${GM.surface};
              border-radius: 12px; box-shadow: ${GM.elev2}; font: 13px/18px 'Google Sans', Roboto, sans-serif; color: #1f1f1f; }
    .slmenu.show { display: flex; }
    .slmenu .hd { padding: 4px 14px 8px; border-bottom: 1px solid ${GM.outline}; margin-bottom: 4px; display: flex; flex-direction: column; }
    .slmenu .hd .t { font-weight: 500; }
    .slmenu .s { font-size: 11px; line-height: 15px; color: #5e5e5e; }
    .slmenu .it { padding: 6px 14px; cursor: pointer; display: flex; flex-direction: column; }
    .slmenu .it:hover { background: ${GM.hover}; }
    .row .eye { width: 24px; height: 24px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
                color: #5e5e5e; visibility: hidden; flex: none; cursor: pointer; }
    .row .eye svg { width: 16px; height: 16px; }
    .row:hover .eye, .row.hid .eye { visibility: visible; }
    .row .eye:hover { background: ${GM.hover}; }
    .row input { flex: 1; min-width: 0; height: 22px; box-sizing: border-box; border: 1px solid ${ACCENT}; border-radius: 4px;
                 padding: 0 6px; font: 400 13px/1 ${FONT}; color: #1f1f1f; outline: none; }
    .row.drag { opacity: .5; }
    .drop { position: absolute; left: 8px; right: 8px; height: 2px; background: ${ACCENT}; border-radius: 1px; pointer-events: none; display: none; }
    .empty { padding: 16px 14px; color: #5e5e5e; line-height: 18px; }
    .tpill { position: fixed; z-index: 4; display: flex; align-items: center; gap: 2px; height: 40px; padding: 0 4px; background: ${GM.surface};
             border-radius: 20px; box-shadow: ${GM.elev2}; user-select: none; color: ${GM.icon}; font: 500 12px/1 ${FONT}; }
    .tpill .pf { display: flex; align-items: center; gap: 1px; height: 32px; padding: 0 6px 0 2px; border-radius: 16px; }
    .tpill .pf:hover { background: ${GM.hover}; }
    .tpill .grip { width: 24px; height: 28px; display: flex; align-items: center; justify-content: center; cursor: ew-resize; touch-action: none; flex: none; }
    .tpill .grip svg { width: 16px; height: 16px; display: block; }
    .tpill input { width: 3ch; min-width: 1.2ch; height: 24px; box-sizing: content-box; border: 0; border-radius: 4px; padding: 0 2px; margin: 0; background: transparent;
             color: #1f1f1f; font: 500 12px/1 ${FONT}; text-align: left; -moz-appearance: textfield; }
    .tpill input::-webkit-inner-spin-button, .tpill input::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
    .tpill input:focus { outline: 1.5px solid ${ACCENT}; background: #fff; }
    .tpill input::placeholder { color: #8a8d8c; }
    .tpill .u { font: 400 11px/1 ${FONT}; opacity: .75; margin-left: 0; }
    .tpill .fsep { width: 1px; height: 20px; background: ${GM.outline}; margin: 0 3px; }
    .tpill .btn { width: 32px; height: 32px; border-radius: 16px; display: flex; align-items: center; justify-content: center; cursor: pointer; }
    .tpill .btn:hover { background: ${GM.hover}; }
    .tpill .btn.on { background: ${GM.selected}; color: #1f1f1f; }
    .tpill .btn svg, .tfly .btn svg { width: 20px; height: 20px; display: block; }
    .tpill .btn.more { position: relative; }
    .tpill .btn.txt, .tfly .btn.txt { font: 600 12px/1 ${FONT}; letter-spacing: .02em; }
    .tpill .btn.more::after { content: ''; position: absolute; right: 3px; bottom: 3px; border: 3px solid transparent;
           border-right-color: currentColor; border-bottom-color: currentColor; opacity: .55; }
    .tfly { position: fixed; z-index: 5; display: none; align-items: center; gap: 2px; height: 40px; padding: 0 4px; background: ${GM.surface};
            border-radius: 20px; box-shadow: ${GM.elev2}; color: ${GM.icon}; }
    .tfly.show { display: flex; }
    .tfly .fsep { width: 1px; height: 20px; background: ${GM.outline}; margin: 0 3px; }
    .tfly .btn { width: 32px; height: 32px; border-radius: 16px; display: flex; align-items: center; justify-content: center; cursor: pointer; }
    .tfly .btn:hover { background: ${GM.hover}; }
    .tfly .btn.on { background: ${GM.selected}; color: #1f1f1f; }
    .foot { padding: 8px 14px 10px; color: #5e5e5e; font-size: 11px; line-height: 15px; border-top: 1px solid #e3e3e3; flex: none; }`;

  function build() {
    host = document.createElement('div');
    host.id = 'svg2slides-shape-tools';
    root = host.attachShadow({ mode: 'open' });
    const style = document.createElement('style');
    style.textContent = CSS;
    hint = el('div', { class: 'hint', role: 'status' });
    list = el('div', { class: 'list' });
    const count = el('span', { class: 'count' });
    panel = el('div', { class: 'panel', role: 'dialog', 'aria-label': 'Layers' },
      el('div', { class: 'ph' }, el('span', {}, 'Layers', count), el('div', { class: 'btn', role: 'button', 'data-act': 'closepanel', 'aria-label': 'Close layers', 'data-tip': 'Close layers (back to slides)' },
        icon([['M6.06 15 5 13.94 8.94 10 5 6.06 6.06 5 10 8.94 13.94 5 15 6.06 11.06 10 15 13.94 13.94 15 10 11.06Z']]))),
      list,
      el('div', { class: 'foot' }, 'Top of the list is the front. Drag to restack, double-click to rename. Names and hiding stay on this computer.'));
    panel._count = count;
    root.append(style);
    // The svgslid.es button opens and closes the toolbar from one spot: it
    // is the whole toolbar when closed and the first button when open.
    // Insert is the front door: what people arrive with (an icon, a logo,
    // their own SVG) sits beside the logo, then the two ways to make
    // something new, then editing, Layers and the tool search.
    rk = RK.mountRail(root, [
      [{ act: 'toggleRail', tip: 'Hide the toolbar', key: SB.SHORTCUT_LABEL.toggleRail, cls: 'keep logo', node: logoNode() },
        { act: 'icons', tip: 'Insert: icons, logos or your own SVG', key: SB.SHORTCUT_LABEL.icons },
        { act: 'textNew', tip: 'New text box (click for auto width, drag for a fixed size)', key: SB.SHORTCUT_LABEL.textNew },
        { act: 'pen', tip: 'Pen: draw a shape anywhere', key: SB.SHORTCUT_LABEL.pen },
        { act: 'edit', tip: 'Edit Shape (double-click a shape)' }, { act: 'layers', tip: 'Layers panel', key: SB.SHORTCUT_LABEL.layers },
        { act: 'palette', tip: 'Find a tool', key: SB.SHORTCUT_LABEL.palette }],
    ], [], (act) => command(act), {
      label: 'Shape tools', onEnter: () => refreshSelection(),
      onField: (act, v, how) => {
        if (act !== 'weight') return;
        if (how.live) previewWeight(v);
        else if (how.commit) { weightIds = null; commitWithPreview(() => setStrokeWeight(v)); }
        else { weightIds = null; clearPreview(); }
      },
      onFieldBlur: () => { weightIds = null; if (!busy) clearPreview(); SB.focusTextbox(); },
    });
    rail = rk.rail;
    tip = rk.tip;
    rk.setContext({ ctx: 'none', isGroup: false, masked: false, maskable: false });
    root.append(panel, hint);
    rk.attachTips(panel, 'right');

    panel.addEventListener('mousedown', (e) => { if (e.target.tagName !== 'INPUT') e.preventDefault(); e.stopPropagation(); });
    panel.addEventListener('pointerdown', (e) => {
      e.stopPropagation();
      if (e.target.closest('[data-act="closepanel"]')) { e.preventDefault(); togglePanel(false); }
    });
    panel.addEventListener('keydown', (e) => e.stopPropagation());
    panel.addEventListener('keyup', (e) => e.stopPropagation());
    document.documentElement.appendChild(host);
    scheduleIdle(3000);
  }

  function scheduleIdle(ms) { if (rk) rk.scheduleIdle(ms); }

  function setCollapsed(v, persist = true) {
    collapsed = v;
    rail.classList.toggle('min', v);
    rk.setTip('toggleRail', v ? 'SVG to Slides tools' : 'Hide the toolbar', v ? L_PAL : SB.SHORTCUT_LABEL.toggleRail);
    if (v) { togglePanel(false); rk.closeFly(); closeTextPill(); styleLabelHide(); }
    if (persist) { try { chrome.storage.local.set({ shapeToolsCollapsed: v }); } catch { /* storage unavailable */ } }
    place();
  }

  function place() {
    if (!rail) return;
    const r = SB.visibleWorkspaceRect();
    const editorOpen = (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen()) || document.getElementById('svg2slides-editor');
    const show = !editorOpen && !document.fullscreenElement && r.right - r.left > 240 && r.bottom - r.top > 200 && !!SB.currentPageGroup();
    host.style.display = show ? '' : 'none';
    if (!show) return;
    // The Layers panel docks where Figma keeps it: the left column, over
    // Slides' filmstrip (close it to get the slides back). With the
    // filmstrip hidden it docks at the canvas's left edge instead.
    let rr = r;
    if (panel.classList.contains('show')) {
      const fs = document.querySelector('.filmstrip') || document.getElementById('filmstrip');
      const fr = fs && fs.getBoundingClientRect();
      panel.classList.add('dock');
      if (fr && fr.width >= 150 && fr.height > 200) {
        Object.assign(panel.style, { left: fr.left + 'px', top: fr.top + 'px', width: fr.width + 'px', height: fr.height + 'px', maxHeight: '' });
      } else {
        Object.assign(panel.style, { left: r.left + 'px', top: r.top + 'px', width: '248px', height: (r.bottom - r.top) + 'px', maxHeight: '' });
        rr = Object.assign({}, r, { left: r.left + 248 });
      }
    }
    // Same left and top as the editor's rail, so opening Edit Shape swaps
    // tools in place instead of jumping.
    rk.place(rr);
  }

  // Dim tools that can't apply to the current selection. Read on demand
  // only (hovering the rail, a click or key in Slides while it's visible):
  // the synthetic copy never touches the OS clipboard (verified live).
  let lastSel = [];
  let refreshT = null;
  function scheduleRefresh(ms = 200) {
    clearTimeout(refreshT);
    refreshT = setTimeout(refreshSelection, ms);
  }
  // The selection, and while typing the box being typed in: Slides' copy
  // reads nothing then, so its last read stands in (or, never read, just
  // its id, so the rail still offers what applies to it).
  const selCache = new Map(); // object id → its entries from the last read
  let idleProbeT = 0, lastActivity = 0;
  ['pointerdown', 'pointermove', 'keydown', 'wheel'].forEach((t) => document.addEventListener(t, () => { lastActivity = performance.now(); }, { capture: true, passive: true }));
  const ownCache = new Map(); // object id → its own (not inherited) style entries
  function selNow() {
    const sel = SB.readSelection();
    const ids = topIdsOf(sel);
    if (ids.length) {
      notePlaceholders(ids, SB.placeholdersInLastRead());
      ids.forEach((id) => { selCache.set(id, (sel || []).filter((x) => x[1] === id)); ownCache.set(id, SB.ownStyleInLastRead(id)); });
      if (selCache.size > 200) selCache.delete(selCache.keys().next().value);
      return { sel, ids, typing: false };
    }
    if (editingText()) {
      const id = editedObjectId();
      if (id) return { sel: selCache.get(id) || [], ids: [id], typing: true };
    }
    return { sel, ids, typing: false };
  }
  function refreshSelection() {
    if (!rail || host.style.display === 'none' || busy) return;
    const now = selNow();
    const sel = now.sel;
    const ids = now.ids;
    lastSel = ids;
    if (!now.typing) typedAlign.clear();
    const single = ids.length === 1 && sel ? entryById(sel, ids[0]) : null;
    const isGroup = !!single && single[0] === 2;
    const multi = ids.length >= 2 || (isGroup && (single[2] || []).length >= 2);
    const set = (act, on) => rk.setDim(act, !on);
    // Which groups the rail shows: typing counts as a text box selected
    // (Slides' copy reads nothing while the caret is in text).
    const masked0 = maskedPicture(sel);
    const tids0 = now.typing ? ids : textIdsOf(sel);
    const ctx = editingText() ? 'text' : !ids.length ? 'none' : (tids0.length === ids.length && !isGroup) ? 'text' : (ids.length === 1 && !isGroup) ? 'shape' : 'multi';
    const inv = pageInv() || [1, 0, 0, 1, 0, 0];
    const paths = ids.flatMap((id) => objectPaths(id, inv) || []);
    // A text box's border isn't one of the drawn paths read here: take it
    // from the data (18 on/off, 19 color, 22 weight).
    const boxStroke = ids.map((id) => entryById(sel || [], id)).filter((e) => e && e[0] === 3 && Array.isArray(e[4]) && textIdsOf(sel || []).includes(e[1]))
      .filter((e) => { const on = SB.getProp(e[4], 18); return on === 1 || (on === undefined && typeof SB.getProp(e[4], 19) === 'string' && SB.getProp(e[4], 22) > 0); })
      .map((e) => Math.round((SB.getProp(e[4], 22) || 9525) / 381 * 100) / 100);
    // Position and corners reshape a shape's outline; a text box border has
    // neither, so only shapes' strokes bring them.
    const textSet = new Set(now.typing ? ids : textIdsOf(sel || []));
    const stroked = ids.some((id) => !textSet.has(id) && (objectPaths(id, inv) || []).some((p) => p.hasStroke));
    if (rk.setContext({ ctx, isGroup, masked: !!masked0, maskable: ids.length === 2 && ids.some((id) => pictureOf(sel, id)), stroked })) place();
    styleLabelUpdate(ctx, ids);
    // Nothing selected and the slide not read yet: once things are quiet,
    // read it (what's theme, which boxes are placeholders), so the style tab
    // can show even when you click straight into a placeholder's text.
    clearTimeout(idleProbeT);
    if (ctx === 'none') {
      const pg = SB.currentPageGroup();
      const tryProbe = (tries) => {
        if (busy || editingText() || lastSel.length || SB.currentPageGroup() !== pg || inThemeBuilder() || themeCache.has(pg.id)) return;
        // Only when you've left the page alone a moment: the read selects
        // everything for an instant, which a click or key would land on.
        const quiet = performance.now() - lastActivity;
        if (quiet < 1500) { if (tries < 4) idleProbeT = setTimeout(() => tryProbe(tries + 1), 1600 - quiet); return; }
        probeTheme();
      };
      if (pg && !themeCache.has(pg.id)) idleProbeT = setTimeout(() => tryProbe(0), 900);
    }
    // The text pill comes back with a text box when you left it open.
    if (ctx === 'text' && pillPinned && !textPill && !collapsed) openTextPill();
    else if (ctx !== 'text' && textPill) closeTextPill();
    const shp = (sel || []).filter((x) => x[0] === 3);
    set('edit', shp.length > 0 && shp.every((x) => SB.isEditableShape(x) || SB.convertibleKind(sel, x)));
    set('group', ids.length >= 2);
    set('ungroup', isGroup);
    const masked = maskedPicture(sel);
    set('mask', !!masked || (ids.length === 2 && ids.some((id) => pictureOf(sel, id))));
    rk.setIcon('mask', masked ? 'maskAdjust' : 'mask');
    rk.setTip('mask', masked ? 'Adjust the picture under its mask (or double-click it)' : 'Mask image with shape (the shape stays on top, unfilled, grouped with the masked picture)', SB.SHORTCUT_LABEL.mask);
    // Pictures can't be combined (Slides has no picture outline to cut), so
    // with one in the selection, or a masked picture, the shape ops step
    // back and Mask is the one that applies (seen live: all four live beside
    // Mask, each ending in an error).
    const pictured = !!masked || ids.some((id) => pictureOf(sel, id));
    Object.keys(OP_LABEL).forEach((op) => set(op, multi && !pictured));
    set('combine', multi || ids.length >= 2 || isGroup);
    set('outlineStroke', paths.some((p) => p.hasStroke));
    const outlined = outlinedTextIn(sel);
    set('outlineText', !!outlined || ids.some((id) => hasRenderedText(id)));
    rk.setIcon('outlineText', outlined ? 'restoreText' : 'outlineText');
    rk.setTip('outlineText', outlined ? 'Turn back into text' + (outlined.rec.label ? ': “' + outlined.rec.label + '”' : '') : 'Turn text into shapes', SB.SHORTCUT_LABEL.outlineText);
    const firstShape = (sel || []).find((x) => x[0] === 3);
    rk.setIcon('strokeAlign', { center: 'strokeCenter', inside: 'strokeInside', outside: 'strokeOutside' }[firstShape ? alignOf(firstShape) : 'center']);
    rk.setIcon('strokeStyle', styleIcon(firstShape && Array.isArray(firstShape[4]) ? SB.JOIN_NAME[SB.getProp(firstShape[4], SB.JOIN_KEY)] : 'miter'));
    set('outline', paths.some((p) => p.hasStroke) || ids.some((id) => hasRenderedText(id)));
    ['arrange', 'forward', 'backward', 'front', 'back'].forEach((a2) => set(a2, ids.length > 0));
    const fillBtn = !!toolbarButton(MENU_IDS.fill), strokeBtn = !!toolbarButton(MENU_IDS.stroke);
    set('fill', true); // nothing selected: it replaces a color across the slide
    void fillBtn;
    ['stroke', 'strokeColor', 'strokeToggle', 'strokeThinner', 'strokeThicker', 'strokeAlign', 'strokeStyle'].forEach((a2) => set(a2, strokeBtn));
    set('align', ids.length > 0);
    ['distH', 'distV'].forEach((a2) => set(a2, ids.length >= 3));
    const fp = paths.find((p) => p.hasFill), sp = paths.find((p) => p.hasStroke);
    rk.setSwatch('fill', fp ? fp.fill : null);
    rk.setSwatch('stroke', sp ? sp.stroke : null);
    set('weight', ids.length > 0);
    if (ctx === 'text') rk.setSwatch('textColor', textColorOf());
    const tids = now.typing ? ids : textIdsOf(sel);
    ['textAutoWidth', 'textAutoHeight', 'textFixed', 'textShrink', 'textNoPadding'].forEach((a2) => set(a2, tids.length > 0));
    const modes = new Set(tids.map((id) => fitOf(entryById(sel, id), id)));
    modes.delete(null);
        const fit = modes.size === 1 ? [...modes][0] : null;
    Object.keys(FIT_ACT).forEach((a2) => rk.setOn(a2, fit === FIT_ACT[a2]));
    // The one text button wears the box's resizing mode and names it.
    rk.setIcon('textPill', fit ? FIT_ICON[fit] : 'textPill');
    rk.setTip('textPill', 'Text size, spacing and resizing' + (fit ? ' · ' + FIT_NAME[fit] : ''), '');
    ['textPill', 'textColor'].forEach((a2) => set(a2, tids.length > 0 || editingText()));
    if (textPill && ctx === 'text') textPill.sync();
    const wts = [...new Set(paths.filter((q) => q.hasStroke).map((q) => Math.round(q.sw / 381 * 100) / 100).concat(boxStroke))];
    rk.setField('weight', !ids.length ? '' : !wts.length ? 0 : wts.length === 1 ? wts[0] : null);
    if (panel.classList.contains('show')) markSelectedRows();
  }

  // ── Layers panel ────────────────────────────────────────────────────────
  const presId = (location.pathname.match(/\/presentation\/d\/([^/]+)/) || [])[1] || 'deck';
  let names = {};
  let layersAtStart = false;
  const hidden = new Map(); // id → previous visibility
  try {
    chrome.storage.local.get(['layerNames', 'shapeToolsCollapsed', 'layersOpen'], (v) => {
      names = (v && v.layerNames && v.layerNames[presId]) || {};
      // Both are put back: read as either/or, a reload with Layers open
      // brought the toolbar back closed and Layers with it (seen live).
      if (v && v.shapeToolsCollapsed === false) { collapsed = false; if (rail) setCollapsed(false, false); }
      if (v && v.layersOpen) { if (panel && !collapsed) togglePanel(true); else layersAtStart = true; }
      if (panel && panel.classList.contains('show')) renderList();
    });
  } catch { /* storage unavailable */ }
  // A name follows its copies. Ids change on every paste (and from deck to
  // deck), the drawing doesn't, so each name is also kept under a print of
  // what the object looks like: its outlines measured from their first
  // point (a copy pasted a little to the side still matches) plus its
  // words. An unnamed group, text or detailed shape that matches takes the
  // name. Plain boxes and ovals don't: too many look alike.
  let nameSigs = {};
  const sigSeen = new Set();
  try { chrome.storage.local.get('layerNameSigs', (v) => { nameSigs = (v && v.layerNameSigs) || {}; }); } catch { /* storage unavailable */ }
  function lookSig(id) {
    const g = SB.elementFor(id);
    if (!g) return null;
    const ds = [...g.querySelectorAll('path')].filter((p) => !SELECTION_BLUE.test(p.getAttribute('stroke') || '')).map((p) => p.getAttribute('d') || '').join('|');
    const txt = [...g.querySelectorAll('text')].map((t) => t.textContent).join('|');
    const nums = ds.match(/-?\d+\.?\d*(?:e-?\d+)?/gi) || [];
    const nested = g.querySelector('g[id^="editor-"]:not([id$="-bg"]):not([id*="-paragraph"])');
    if (!nested && !txt && nums.length < 24) return null;
    const x0 = +nums[0] || 0, y0 = +nums[1] || 0;
    let h = 2166136261;
    const feed = (str) => { for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 16777619) >>> 0; };
    nums.forEach((n, i) => feed(Math.round(+n - (i % 2 ? y0 : x0)) + ','));
    feed(ds.replace(/[-\d.e,\s]+/gi, ''));
    feed(txt);
    return h.toString(36) + '_' + nums.length + '_' + txt.length;
  }
  let sigT = null;
  function saveSigs() {
    clearTimeout(sigT);
    sigT = setTimeout(() => {
      const keys = Object.keys(nameSigs);
      if (keys.length > 600) keys.slice(0, keys.length - 600).forEach((k) => delete nameSigs[k]);
      try { chrome.storage.local.set({ layerNameSigs: nameSigs }); } catch { /* storage unavailable */ }
    }, 400);
  }
  // The name to show for `id`: its own, or one inherited from the object it is a copy of.
  function nameFor(id) {
    if (names[id]) {
      if (!sigSeen.has(id)) { sigSeen.add(id); const sg = lookSig(id); if (sg && nameSigs[sg] !== names[id]) { nameSigs[sg] = names[id]; saveSigs(); } }
      return names[id];
    }
    if (sigSeen.has(id)) return null;
    sigSeen.add(id);
    const sg = lookSig(id);
    if (sg && nameSigs[sg]) { saveName(id, nameSigs[sg]); return names[id]; }
    return null;
  }
  function saveName(id, name) {
    const sg = lookSig(id);
    if (sg) { if (name) nameSigs[sg] = name; else delete nameSigs[sg]; saveSigs(); }
    sigSeen.add(id);
    if (name) names[id] = name; else delete names[id];
    try {
      chrome.storage.local.get('layerNames', (v) => {
        const all = (v && v.layerNames) || {};
        all[presId] = names;
        chrome.storage.local.set({ layerNames: all });
      });
    } catch { /* storage unavailable */ }
  }

  // An empty placeholder draws its prompt ("Click to add text", in the
  // account's language) on the canvas only: its thumbnail in the filmstrip
  // has no text. Named by its prompt, Layers said "Click to add t…" beside
  // the Body tag.
  function promptOnly(id) {
    const fs = document.querySelector(`[id^="filmstrip-"][id$="-${id}"]`);
    return !!fs && !fs.querySelector('text');
  }
  function describe(id) {
    const g = SB.elementFor(id);
    if (!g) return { kind: 'kShape', label: 'Shape' };
    const icon = self.SVG2S_ICONS && self.SVG2S_ICONS.nameFor && self.SVG2S_ICONS.nameFor(id);
    if (icon) return { kind: 'kIcon', label: icon };
    const nested = [...g.querySelectorAll('g[id^="editor-"]')].filter((c) => !/-paragraph|-bg$/.test(c.id) && c.parentNode.closest('g[id^="editor-"]') === g);
    // Mask makes a group of the picture and its shape: name it for what it is.
    if (nested.length === 2 && nested.filter((c) => c.querySelector('image')).length === 1) return { kind: 'kGroup', label: 'Masked image' };
    if (nested.length) return { kind: 'kGroup', label: `Group of ${nested.length}` };
    if (g.querySelector('image')) return { kind: 'kImage', label: 'Image' };
    const txt = textElements(id).map((t) => t.textContent).join(' ').replace(/\s+/g, ' ').trim();
    if (txt && promptOnly(id)) return { kind: 'kText', label: 'Empty' };
    if (txt) return { kind: 'kText', label: txt.length > 40 ? txt.slice(0, 40) + '…' : txt };
    const paths = [...g.querySelectorAll('path')].filter((p) => {
      const cs = getComputedStyle(p);
      return hex(cs.fill) && parseFloat(cs.fillOpacity) !== 0;
    });
    // An unfilled outline is a line only when it's open: a closed one (a
    // shape drawn with the pen has no fill) is a shape (seen live: a pen
    // diamond listed as Line).
    const open = [...g.querySelectorAll('path')].every((p) => !/[Zz]\s*$/.test((p.getAttribute('d') || '').trim()));
    if (!paths.length && g.querySelector('path') && open) return { kind: 'kLine', label: 'Line' };
    return { kind: 'kShape', label: 'Shape' };
  }

  function togglePanel(force) {
    const on = force === undefined ? !panel.classList.contains('show') : force;
    panel.classList.toggle('show', on);

    if (on) { renderList(); place(); observePage(); refreshSelection(); }
    else { unobservePage(); place(); }
    rk.setOn('layers', on);
    try { chrome.storage.local.set({ layersOpen: on }); } catch { /* storage unavailable */ }
  }

  let renderedFor = null;
  // Groups open and close like an accordion; open ones are remembered for
  // this page view. Children are listed front first, indented.
  const expanded = new Set();
  let lastModel = '';
  function ancestorsOf(id) {
    const out = [];
    let g = SB.elementFor(id);
    const page = SB.currentPageGroup();
    for (let p = g && g.parentNode && g.parentNode.closest('g[id^="editor-"]'); p && p !== page; p = p.parentNode && p.parentNode.closest('g[id^="editor-"]')) {
      if (!/-paragraph|-bg$/.test(p.id)) out.unshift(p.id.slice('editor-'.length));
    }
    return out;
  }
  function renderList(force) {
    if (renaming) return; // don't pull the name field out from under typing
    const page = SB.currentPageGroup();
    renderedFor = page;
    const order = SB.topLevelOrder().slice().reverse(); // front first
    const model = [];
    const walk = (id, depth) => {
      const d = describe(id);
      const kids = d.kind === 'kGroup' ? childOrder(id).slice().reverse() : [];
      const open = kids.length > 0 && expanded.has(id);
      const nm = nameFor(id);
      const ph = phOf(id);
      const role = ph ? (ph.kind === 12 ? 'Slide #' : phRole(ph, null).kind) : null;
      model.push({ id, depth, kind: d.kind, label: nm || d.label, custom: !!nm, hid: hidden.has(id), group: kids.length > 0, open, role });
      if (open) kids.forEach((k) => walk(k, depth + 1));
    };
    order.forEach((id) => walk(id, 0));
    model.forEach((r) => { r.theme = isThemeObject(r.id); });
    if (!themeKnown()) setTimeout(() => probeTheme(), 0);
    // Slides redraws text all the time; only rebuild when the list changes.
    const sig = JSON.stringify(model);
    if (!force && sig === lastModel && list.querySelector('.row, .empty')) { markSelectedRows(); return; }
    lastModel = sig;
    panel._count.textContent = order.length ? String(order.length) : '';
    const rows = model.map((r) => {
      const row = el('div', { class: 'row' + (r.depth ? ' child' : '') + (r.hid ? ' hid' : '') + (r.theme ? ' theme' : ''), 'data-id': r.id, 'data-depth': String(r.depth),
        'data-tip': r.theme ? 'Part of the theme (layout or master): changes here won’t stick. Click twice to edit it in the theme builder.' : undefined },
        el('span', { class: 'tw' + (r.group ? '' : ' none') + (r.open ? ' open' : ''), role: r.group ? 'button' : 'presentation',
          'aria-label': r.open ? 'Close group' : 'Open group', 'data-tip': r.group ? (r.open ? 'Close group' : 'Show what’s in the group') : undefined }, r.group ? RK.icon('caret') : ''),
        el('span', { class: 'kd' }, ic(r.kind)),
        el('span', { class: 'nm' + (r.custom ? '' : ' auto') }, r.label),
        ...(r.role ? [el('span', { class: 'ptag', 'data-tip': r.role + ' placeholder: its look comes from the theme' }, r.role)] : []),
        el('span', { class: 'fill' }),
        ...(r.theme && !r.depth ? [el('span', { class: 'th' }, ic('kTheme'))] : []),
        el('span', { class: 'eye', role: 'button', 'aria-label': 'Hide while you work', 'data-tip': r.hid ? 'Show' : "Hide while you work (doesn't change the slide)" }, ic(r.hid ? 'eyeOff' : 'eye')));
      row.style.paddingLeft = (4 + r.depth * 16) + 'px';
      return row;
    });
    const drop = el('div', { class: 'drop' });
    list.replaceChildren(...(rows.length ? rows : [el('div', { class: 'empty' }, 'Nothing on this slide yet.')]), drop);
    list._drop = drop;
    markSelectedRows();
    if (ask && Date.now() < ask.until) showArmed(ask);
  }
  function markSelectedRows() {
    // Something picked inside a group: open the groups around it.
    let opened = false;
    lastSel.forEach((id) => {
      if (list.querySelector(`.row[data-id="${id}"]`)) return;
      ancestorsOf(id).forEach((a) => { if (!expanded.has(a)) { expanded.add(a); opened = true; } });
    });
    if (opened) { renderList(true); return; }
    list.querySelectorAll('.row').forEach((r) => r.classList.toggle('sel', lastSel.includes(r.dataset.id)));
  }

  // Hidden through a stylesheet, not the element's own style: Slides
  // redraws objects (text especially, on every selection change) and its
  // text sets its own visibility, which beat an inline style on the group.
  function setHidden(id, hide) {
    if (hide) hidden.set(id, true); else hidden.delete(id);
    let st = document.getElementById('svg2slides-hidden');
    if (!st) { st = document.createElement('style'); st.id = 'svg2slides-hidden'; document.documentElement.appendChild(st); }
    st.textContent = [...hidden.keys()].map((h) => {
      const a = `[id="editor-${h}"]`, b = `[id^="editor-${h}-"]`;
      return `${a}, ${a} *, ${b}, ${b} * { visibility: hidden !important; }`;
    }).join('\n');
  }
  function restoreAllHidden() {
    [...hidden.keys()].forEach((id) => setHidden(id, false));
  }

  let pageObs = null, pagePoll = null;
  function observePage() {
    unobservePage();
    const page = SB.currentPageGroup();
    let t = null;
    const later = () => { clearTimeout(t); t = setTimeout(() => { if (!dragging && !renaming) renderList(); }, 250); };
    if (page) {
      pageObs = new MutationObserver((muts) => {
        // Objects only: Slides redraws text paragraphs constantly.
        if (muts.some((m) => [...m.addedNodes, ...m.removedNodes].some((n) => n.nodeType === 1 && /^editor-[^-]+$/.test(n.id || '')))) later();
      });
      pageObs.observe(page, { childList: true, subtree: true });
    }
    // Slide changes swap the page group.
    pagePoll = setInterval(() => {
      if (SB.currentPageGroup() !== renderedFor) {
        restoreAllHidden();
        observePage();
        renderList();
      }
    }, 700);
  }
  function unobservePage() {
    if (pageObs) pageObs.disconnect();
    pageObs = null;
    clearInterval(pagePoll);
    pagePoll = null;
  }

  // Rows: click selects (⇧ adds), drag restacks, double-click renames.
  let dragging = null, renaming = false, clickT = null, lastUp = null;
  function rowsNow() { return [...list.querySelectorAll('.row[data-depth="0"]')]; }

  function onListDown(e) {
    const row = e.target.closest('.row');
    if (!row || renaming || busy) return;
    if (e.target.closest('.tw') && !e.target.closest('.tw.none')) {
      e.preventDefault();
      const id = row.dataset.id;
      if (expanded.has(id)) expanded.delete(id); else expanded.add(id);
      renderList(true);
      return;
    }
    if (e.target.closest('.eye')) {
      e.preventDefault();
      const id = row.dataset.id;
      setHidden(id, !hidden.has(id));
      renderList();
      return;
    }
    if (e.target.tagName === 'INPUT') return;
    e.preventDefault();
    const id = row.dataset.id;
    const start = { x: e.clientX, y: e.clientY };
    const shift = e.shiftKey;
    const move = (ev) => {
      if (!dragging && row.dataset.depth === '0' && Math.abs(ev.clientY - start.y) > 4) {
        dragging = { id, row };
        row.classList.add('drag');
      }
      if (dragging) dropAt(ev.clientY);
    };
    const up = async (ev) => {
      window.removeEventListener('pointermove', move, true);
      window.removeEventListener('pointerup', up, true);
      if (dragging) {
        const target = dropAt(ev.clientY);
        list._drop.style.display = 'none';
        row.classList.remove('drag');
        const d = dragging;
        dragging = null;
        if (target !== null) await restack(d.id, target);
        return;
      }
      // The second click of a double-click: the dblclick that follows
      // renames. (Pointer events carry no click count, so time it.)
      const now = Date.now();
      if (lastUp && lastUp.id === id && now - lastUp.t < 450) { lastUp = null; return; }
      lastUp = { id, t: now };
      // Select right away; the row shows it before Slides does.
      if (!row.classList.contains('theme')) {
        if (!shift) list.querySelectorAll('.row.sel').forEach((r) => r.classList.remove('sel'));
        row.classList.add('sel');
      }
      select(id, shift);
    };
    window.addEventListener('pointermove', move, true);
    window.addEventListener('pointerup', up, true);
  }

  // Where a dragged row would land; returns the target stacking index
  // (0 = back) or null.
  function dropAt(clientY) {
    const rows = rowsNow();
    if (!rows.length) return null;
    let slot = rows.length; // list position (0 = front)
    for (let i = 0; i < rows.length; i++) {
      const r = rows[i].getBoundingClientRect();
      if (clientY < r.top + r.height / 2) { slot = i; break; }
    }
    const lr = list.getBoundingClientRect();
    const ref = slot < rows.length ? rows[slot].getBoundingClientRect().top : rows[rows.length - 1].getBoundingClientRect().bottom;
    list._drop.style.top = (ref - lr.top + list.scrollTop - 1) + 'px';
    list._drop.style.display = 'block';
    const from = rows.findIndex((r) => r.dataset.id === (dragging && dragging.id));
    let listIdx = slot > from ? slot - 1 : slot; // position after removal
    const n = rows.length;
    return n - 1 - listIdx; // list is front-first; stacking index is back-first
  }

  async function select(id, add) {
    // Sort theme objects first if this slide hasn't been checked yet (or
    // has objects the last check didn't see).
    if (!themeKnown()) await probeTheme();
    const themeMsg = 'This is part of the theme, so changes made here won’t stick. Click again to edit it in the theme builder.';
    if (isThemeObject(id)) {
      if (askTwice('theme', id, themeMsg)) openThemeBuilder(id);
      return;
    }
    const size = await screenSizeSettled(id);
    if (size !== null && size < 6) {
      if (!askTwice('small', id, 'Too small to pick at this zoom. Click again to zoom in on it.')) return;
      busy = true;
      try { await zoomTo(id); } finally { busy = false; }
    }
    busy = true;
    let ok = false;
    try {
      let base = lastSel;
      if (add) { await outOfText(); const cur = topIdsOf(SB.readSelection()); if (cur.length) base = cur; }
      const ids = add ? [...new Set([...base, id])] : [id];
      ok = await selectIds(ids);
    } finally {
      busy = false;
      refreshSelection();
    }
    if (ok || add) return;
    // Slides wouldn't select it. That alone doesn't make it a theme object
    // (a select can fail for other reasons): check the slide again, and
    // only call it theme if Select all leaves it out.
    const page = SB.currentPageGroup();
    if (page) themeCache.delete(page.id);
    await probeTheme();
    renderList(true);
    if (isThemeObject(id)) { if (askTwice('theme', id, themeMsg)) openThemeBuilder(id); }
    else toast('Couldn’t select that one. Try clicking it on the slide.');
  }

  async function restack(id, target) {
    busy = true;
    SB.beginMacro('restack');
    try {
      if (!(await selectIds([id]))) { toast('Couldn’t select that object to move it.'); return; }
      if (!(await frozenWhile(null, () => SB.moveToIndex(id, target)))) toast('Couldn’t move it all the way. Try Arrange in the menu.');
    } finally {
      SB.endMacro();
      busy = false;
      SB.focusTextbox();
      renderList();
      refreshSelection();
    }
  }

  // Rename in place. Slides listens for keys on the whole page (and pulls
  // focus back to its own text frame), so while the name field is open the
  // keyboard is held for it at the window: typing goes into the field, ↵
  // keeps the name, Esc drops it, and a click anywhere else keeps it.
  function onListDbl(e) {
    const row = e.target.closest('.row');
    if (!row || e.target.closest('.eye') || e.target.closest('.tw') || renaming) return;
    clearTimeout(clickT);
    clickT = null;
    const id = row.dataset.id;
    const nm = row.querySelector('.nm');
    if (!nm) return;
    const input = el('input', { type: 'text', 'aria-label': 'Layer name', value: names[id] || '' });
    input.placeholder = describe(id).label;
    renaming = true;
    nm.replaceWith(input);
    const grab = () => { if (root.activeElement !== input) { input.focus({ preventScroll: true }); } };
    grab();
    input.select();
    const refocus = setInterval(() => { if (!done) grab(); }, 120);
    let done = false;
    // Never stuck: a minute without a key ends it, keeping what's typed.
    let idle = setTimeout(() => finish(true), 60000);
    const inField = (ev) => ev.composedPath().includes(input);
    const onKey = (ev) => {
      if (!ev.isTrusted) return; // our own key presses to Slides
      if (!inField(ev) && !(ev.type === 'keydown' && (ev.key === 'Enter' || ev.key === 'Escape'))) {
        // A key meant for the field that landed elsewhere (Slides took
        // focus): send focus back; this key is lost, the next one lands.
        if (ev.type === 'keydown' && !ev.metaKey && !ev.ctrlKey) { ev.preventDefault(); grab(); }
        ev.stopPropagation();
        return;
      }
      ev.stopPropagation(); // nothing of Slides' (or ours) sees it
      if (ev.type !== 'keydown') return;
      clearTimeout(idle); idle = setTimeout(() => finish(true), 60000);
      if (ev.key === 'Enter') { ev.preventDefault(); finish(true); }
      else if (ev.key === 'Escape') { ev.preventDefault(); finish(false); }
    };
    // Only a real click ends it (our own selecting clicks the slide too).
    const onDown = (ev) => { if (ev.isTrusted && !inField(ev)) finish(true); };
    const KEYS = ['keydown', 'keypress', 'keyup', 'beforeinput', 'input'];
    KEYS.forEach((t) => window.addEventListener(t, onKey, true));
    window.addEventListener('pointerdown', onDown, true);
    const ifr = SB.iframe();
    let idoc = null;
    try { idoc = ifr && ifr.contentDocument; } catch { idoc = null; }
    if (idoc) { KEYS.forEach((t) => idoc.addEventListener(t, onKey, true)); idoc.addEventListener('pointerdown', onDown, true); }
    const finish = (keep) => {
      if (done) return;
      done = true;
      clearInterval(refocus);
      clearTimeout(idle);
      KEYS.forEach((t) => window.removeEventListener(t, onKey, true));
      window.removeEventListener('pointerdown', onDown, true);
      if (idoc) { KEYS.forEach((t) => idoc.removeEventListener(t, onKey, true)); idoc.removeEventListener('pointerdown', onDown, true); }
      renaming = false;
      if (keep) saveName(id, input.value.trim());
      renderList(true);
      SB.focusTextbox();
    };
    input.addEventListener('blur', () => setTimeout(() => {
      // Focus went somewhere on purpose (a click elsewhere ends it through
      // pointerdown); a blur with no click is Slides taking focus.
      if (!done && root.activeElement !== input) grab();
    }, 0));
  }

  // ── Wiring ──────────────────────────────────────────────────────────────
  function init() {
    if (host) return;
    if (!SB.currentPageGroup()) return;
    build();
    setCollapsed(collapsed, false);
    if (layersAtStart && !collapsed) togglePanel(true);
    list.addEventListener('pointerdown', onListDown);
    list.addEventListener('dblclick', onListDbl);
    place();
    window.addEventListener('resize', place);
    setInterval(place, 1000);
    // Keep the dimmed states honest after the user changes the selection.
    document.addEventListener('mouseup', (e) => {
      if (!e.isTrusted || (host && host.contains(e.target))) return;
      if (rail.classList.contains('min') && !panel.classList.contains('show')) return;
      scheduleRefresh(180);
    }, true);
    const hookIframe = () => {
      const ifr = SB.iframe();
      let doc = null;
      try { doc = ifr && ifr.contentDocument; } catch { doc = null; }
      if (!doc || doc.__svg2slidesShapeTools) return;
      doc.__svg2slidesShapeTools = true;
      // Keys change the selection too (Tab, Escape, Delete, typing into a
      // box), and the rail follows the selection.
      doc.addEventListener('keyup', (e) => {
        if (!e.isTrusted || (rail.classList.contains('min') && !panel.classList.contains('show'))) return;
        scheduleRefresh(250);
      }, true);
      doc.addEventListener('paste', onPasteSvg, true);
      ['keydown', 'paste', 'cut', 'drop'].forEach((t) => doc.addEventListener(t, noteTyping, true));
      doc.addEventListener('pointerdown', notePress, true);
      // Shape tools shortcuts. Only while shapes (not text) are selected,
      // so typing ⌥⇧ characters in a text box still works.
      doc.addEventListener('keydown', (e) => {
        if (!e.isTrusted || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen())) return;
        if (undoRedoKey(e)) return;
        const sc = SB.matchShortcut(e);
        if (!sc || SLIDES_KEYS.has(sc) || (editingText() && !IN_TEXT.has(sc))) return;
        if (!ANYTIME.has(sc) && !IN_TEXT.has(sc) && !topIdsOf(SB.readSelection()).length) return;
        e.preventDefault();
        e.stopPropagation();
        e.stopImmediatePropagation();
        command(sc);
      }, true);
    };
    hookIframe();
    setInterval(hookIframe, 1500);
    // While one of our changes runs, Slides' menus hold the keyboard in the
    // page itself, so ⌘Z lands here, not in the text iframe: queue it too,
    // or Slides undoes whatever came before (seen live).
    window.addEventListener('keydown', (e) => {
      if (!e.isTrusted || !(busy || SB.isRecording() || SB.isReplaying())) return;
      if (undoKind(e)) undoRedoKey(e);
    }, true);
    document.addEventListener('paste', onPasteSvg, true);
    document.addEventListener('pointerdown', notePress, true);
    ['mousedown', 'mouseup', 'click'].forEach((t) => document.addEventListener(t, onUndoButton, true));
    ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click'].forEach((t) => document.addEventListener(t, onDeepClick, true));
    hoverBox = el('div', { class: 'hov' }, el('span', { class: 'lb' }));
    root.append(hoverBox);
    document.addEventListener('mousemove', updateHover, true);
    const metaKey = (e) => { if (e.key === 'Meta' || e.key === 'Control') { if (hoverPt) hoverPt.meta = e.type === 'keydown'; updateHover(); } };
    window.addEventListener('keydown', metaKey, true);
    window.addEventListener('keyup', metaKey, true);
    // Leaving the window lets go of ⌘; focus moving into Slides' own text
    // frame (which we do ourselves) doesn't.
    window.addEventListener('blur', () => setTimeout(() => {
      if (document.activeElement === SB.iframe() && document.hasFocus()) return;
      if (hoverPt) hoverPt.meta = false;
      updateHover();
    }, 0));
    const hookMeta = () => {
      const ifr = SB.iframe();
      let d = null;
      try { d = ifr && ifr.contentDocument; } catch { d = null; }
      if (!d || d.__svgxMeta) return;
      d.__svgxMeta = true;
      d.addEventListener('keydown', metaKey, true);
      d.addEventListener('keyup', metaKey, true);
    };
    hookMeta();
    setInterval(hookMeta, 1500);
    document.addEventListener('keydown', (e) => {
      if (!e.isTrusted || (self.SVG2S_EDIT && self.SVG2S_EDIT.isOpen()) || (host && e.composedPath().includes(host))) return;
      const t = e.target;
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
      if (undoRedoKey(e)) return;
      const sc = SB.matchShortcut(e);
      if (sc && ANYTIME.has(sc)) { e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation(); command(sc); }
    }, true);
  }
  const boot = setInterval(() => { if (SB.currentPageGroup()) { clearInterval(boot); init(); } }, 1000);

  // For the console and tests.
  // For Edit Shape: outlined text made there, and inside/outside strokes.
  function noteOutlinedText(resolved, glyph, unitEntries, label) {
    remember(SB.pathFingerprint(glyph), { kind: 'text', unit: clone(unitEntries), box: entryBox(resolved, glyph), label });
  }
  self.SVG2S_SHAPES = {
    remember, recall, noteOutlinedText, describeText,
    textFitOp, noPaddingOp, textNewOp, placeTextBox, drawnLines, textIdsOf, autoWidthIds: () => [...autoW], liveId: () => live.id,
    booleanOp, outlineStrokeOp, outlineTextOp, groupOp, adjustMask, maskedPicture, selectIds, regionOf, textOutlines, objectPaths, facesFor, command,
    hasText: (id, includeHidden) => hasRenderedText(id, includeHidden),
    takeNotes: () => { const t = [...notes].join(' · '); notes.clear(); return t; },
    refresh: () => refreshSelection(), commitPill, textStyleOf, openTextPill, pill: () => textPill,
    // What icon-finder.js builds on.
    host: {
      root: () => root, rk: () => rk, run, userError, topIdsOf, selectIds, replaceSelection,
      deckColors: () => deckColors(),
    // The box being typed in and the caret's point, or null.
    editing: () => { if (!editingText()) return null; const id = editedObjectId(); const c = id && caretPoint(id); return c ? { id, x: c.x, y: c.y } : null; }, busy: () => busy,
      // ⌘Z from inside a panel: our one-step undo when the last change was
      // ours, else Slides' own.
      undo: async (redo) => {
        if (busy || SB.isReplaying()) return;
        if (redo ? SB.canRedoMacro() : SB.canUndoMacro()) {
          busy = true;
          try { await frozenWhile(null, () => (redo ? SB.redoMacro() : SB.undoMacro())); } finally { busy = false; scheduleRefresh(150); }
        } else { SB.nativeUndo(!!redo); scheduleRefresh(250); }
      },
    },
  };
})();
