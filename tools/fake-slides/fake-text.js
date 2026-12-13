// Text boxes and Slides' Format options sheet, added to fake.html for
// text_test.py. Modelled on what was found live (Dec 11, 2026, see
// slides-bridge.js): a text box is [3, id, 108, matrix, props] on a
// 120000-unit frame; 165 is the resize mode (0 none, 1 shrink, 2 grow) and
// Slides refits the height when that's set or on a paste, not when the width
// changes; 53 is padding [top, right, bottom, left]; the sheet's controls
// answer synthetic events, fields in inches with two decimals.
(() => {
  const NS = 'http://www.w3.org/2000/svg', MIME = 'application/x-vnd.google-docs-drawings-object+wrapped';
  const U = 36576, BOX = 120000, FS = 18 * 12700 / 25, LH = FS * 1.15;
  const P = (pr, k) => { for (let i = 0; i + 1 < pr.length; i += 2) if (pr[i] === k) return pr[i + 1]; };
  const setP = (pr, k, v) => { for (let i = 0; i + 1 < pr.length; i += 2) if (pr[i] === k) { pr[i + 1] = v; return; } pr.push(k, v); };
  const mk = (t, a) => { const n = document.createElementNS(NS, t); for (const k in a) n.setAttribute(k, a[k]); return n; };
  Object.assign(FAKE, { texts: {}, align: {}, spaced: {}, editing: null, sheetOps: 0, styles: [] });
  const isText = (o) => o && o[0] === 3 && o[2] === 108;
  const pad = (o) => P(o[4], 53) || [3657, 3657, 3657, 3657];
  const ctx = document.createElement('canvas').getContext('2d');
  ctx.font = FS + 'px Arial';
  const wrapLines = (o) => {
    const p = pad(o), W = BOX * o[3][0] - p[1] - p[3];
    return (FAKE.texts[o[1]] || '').split('\n').map((para) => {
      const out = []; let cur = '';
      para.split(' ').forEach((w) => { const t = cur ? cur + ' ' + w : w; if (cur && ctx.measureText(t).width > W) { out.push(cur); cur = w; } else cur = t; });
      out.push(cur);
      return out;
    });
  };
  // What Slides does when the resize mode is set: the height follows the text.
  FAKE.refit = (o) => {
    if (P(o[4], 165) !== 2) return;
    const n = wrapLines(o).reduce((a, l) => a + l.length, 0), p = pad(o);
    o[3][3] = (n * LH + p[0] + p[2]) / BOX;
  };
  const render0 = FAKE.render;
  FAKE.render = () => {
    render0();
    const page = document.getElementById('editor-p');
    for (const o of FAKE.objs.filter(isText)) {
      const old = page.querySelector('[id="editor-' + o[1] + '"]');
      const g = mk('g', { id: 'editor-' + o[1] });
      const m = o[3];
      g.append(mk('rect', { width: BOX, height: BOX, transform: 'matrix(' + m.join(' ') + ')', fill: 'transparent' }));
      const p = pad(o), W = BOX * m[0] - p[1] - p[3];
      let y = m[5] + p[0];
      wrapLines(o).forEach((lines, n) => {
        const pg = mk('g', { id: 'editor-' + o[1] + '-paragraph-' + n });
        lines.forEach((line) => {
          y += LH;
          const w = ctx.measureText(line).width, a = FAKE.align[o[1]] || 'left';
          const x = m[4] + p[3] + (a === 'center' ? (W - w) / 2 : a === 'right' ? W - w : 0);
          if (FAKE.spaced[o[1]]) {
            // Like Slides with letter spacing: every word a row of its own,
            // all rows with the same transform, placed by a parent group.
            let wx = x;
            line.split(' ').forEach((word) => {
              const at = mk('g', { transform: 'translate(' + wx + ' ' + y + ')' });
              const row = mk('g', { class: 'sketchy-text-content-text', transform: 'translate(0 23.04)' });
              const t = mk('text', { x: 0, y: -23.04, 'font-size': FS, 'font-family': 'Arial' });
              t.textContent = word;
              row.append(t); at.append(row); pg.append(at);
              wx += ctx.measureText(word + ' ').width;
            });
            return;
          }
          const row = mk('g', { class: 'sketchy-text-content-text', transform: 'translate(0 ' + y + ')' });
          const t = mk('text', { x, y: 0, 'font-size': FS, 'font-family': 'Arial' });
          t.textContent = line;
          row.append(t); pg.append(row);
        });
        g.append(pg);
      });
      if (FAKE.editing === o[1]) {
        // The caret: where the box was double-clicked, else after the text.
        const ls = wrapLines(o), last = ls[ls.length - 1], tail = last[last.length - 1] || '';
        const cx = FAKE.caretAt != null ? FAKE.caretAt : m[4] + p[3] + ctx.measureText(tail).width;
        const nl = ls.reduce((a, l) => a + l.length, 0);
        g.append(mk('rect', { class: 'docs-text-ui-cursor-blink', x: cx, y: m[5] + p[0] + (FAKE.caretAt != null ? 0 : (nl - 1) * LH), width: 600, height: FS }));
      }
      if (FAKE.sel.includes(o[1])) g.append(mk('path', { d: 'M0 0H' + BOX + 'V' + BOX + 'H0Z', transform: 'matrix(' + m.join(' ') + ')', fill: 'none', stroke: '#8ab4f8', 'stroke-width': 600 / m[0], 'pointer-events': 'none' }));
      old.replaceWith(g);
    }
    document.querySelectorAll('.docs-text-selectionhandle, #fake-sel-layer').forEach((n) => n.remove());
    if (FAKE.editing) {
      const h = document.createElement('div'); h.className = 'docs-text-selectionhandle'; document.getElementById('workspace').append(h);
    }
    // Slides' selection layer: the sibling of the page's SVG in #workspace,
    // drawing the selected box's frame and handles (also while editing).
    const one = FAKE.editing || (FAKE.sel.length === 1 && FAKE.sel[0]);
    const o = one && FAKE.objs.find((x) => x[1] === one && isText(x));
    if (o) {
      const st = document.getElementById('stage');
      const lay = mk('svg', { id: 'fake-sel-layer', width: 4000, height: st.getAttribute('height') });
      lay.style.cssText = 'position:absolute;left:40px;top:30px;pointer-events:none;overflow:visible';
      const k = 0.0026246719, m = o[3], x = m[4] * k, y = m[5] * k, w = BOX * m[0] * k, hh = BOX * m[3] * k;
      lay.append(mk('path', { d: `M${x} ${y}h${w}v${hh}h${-w}Z`, fill: 'none', stroke: '#1a73e8' }));
      // Slides' nine handles: corners, mid-edges and the rotation knob; a
      // real pointer can hit them (the layer itself lets clicks through).
      const hs = [['left', x, y + hh / 2, 6, 22], ['right', x + w, y + hh / 2, 6, 22], ['top', x + w / 2, y, 22, 6], ['bottom', x + w / 2, y + hh, 22, 6],
        ['corner', x, y, 12, 12], ['corner', x + w, y, 12, 12], ['corner', x, y + hh, 12, 12], ['corner', x + w, y + hh, 12, 12], ['rotate', x + w / 2, y - 29, 18, 18]];
      hs.forEach(([side, cx, cy, hw, hh2]) => {
        const hd = mk('path', { d: `M${cx - hw / 2} ${cy - hh2 / 2}h${hw}v${hh2}h${-hw}Z`, fill: '#fff', stroke: '#1a73e8', 'data-side': side });
        hd.style.pointerEvents = 'all';
        if (side === 'left' || side === 'right') hd.addEventListener('mousedown', (e) => startDrag(e, o[1], side));
        lay.append(hd);
      });
      document.getElementById('workspace').append(lay);
    }
    FAKE.syncSheet();
  };
  // A click on a line of text selects the text box (the paragraph's own
  // <g> isn't an object).
  document.addEventListener('mousedown', (e) => {
    const g = e.target.closest && e.target.closest('g[id^="editor-"]:not([id*="-paragraph-"])');
    if (!g || !g.querySelector('[id*="-paragraph-"]')) return;
    const id = g.id.slice(7);
    const was = JSON.stringify([FAKE.sel, FAKE.editing]);
    if (FAKE.editing && FAKE.editing !== id) FAKE.editing = null;
    FAKE.sel = e.shiftKey ? (FAKE.sel.includes(id) ? FAKE.sel.filter((x) => x !== id) : [...FAKE.sel, id]) : [id];
    // Drawn again on release, and only if something changed: a click (and a
    // double-click) needs the press and the release on the same element.
    if (JSON.stringify([FAKE.sel, FAKE.editing]) !== was) document.addEventListener('mouseup', () => FAKE.render(), { once: true, capture: true });
    e.stopPropagation();
  }, true);
  // Dragging a side handle, like Slides: Alt resizes from the center; with
  // resize-to-fit the height follows; one undo step; editing ends. Moves and
  // the release arrive at the handle (that's where the extension sends them).
  let drag = null;
  FAKE.drags = 0;
  function startDrag(e, id, side) {
    drag = { id, side, x0: e.clientX, alt: e.altKey, el: e.target };
    const move = (ev) => { if (drag) drag.x1 = ev.clientX; };
    const up = (ev) => {
      drag.el.removeEventListener('mousemove', move); drag.el.removeEventListener('mouseup', up);
      document.removeEventListener('mousemove', move, true); document.removeEventListener('mouseup', up, true);
      const d = drag; drag = null;
      const dx = ((d.x1 != null ? d.x1 : ev.clientX) - d.x0) * 381;
      const ob = FAKE.objs.find((x) => x[1] === d.id);
      if (!ob || !dx) return;
      FAKE.snap(); FAKE.drags++;
      let w = BOX * ob[3][0];
      if (d.side === 'right') { if (d.alt) { ob[3][4] -= dx; w += 2 * dx; } else w += dx; }
      else if (d.alt) { ob[3][4] += dx; w -= 2 * dx; } else { ob[3][4] += dx; w -= dx; }
      ob[3][4] = Math.round(ob[3][4]); ob[3][0] = w / BOX;
      FAKE.refit(ob);
      FAKE.editing = null; FAKE.caretAt = null;
      FAKE.render();
    };
    drag.el.addEventListener('mousemove', move); drag.el.addEventListener('mouseup', up);
    document.addEventListener('mousemove', move, true); document.addEventListener('mouseup', up, true);
    e.stopPropagation();
  }
  // A double-click on a text box edits it, the caret where it was clicked.
  document.addEventListener('dblclick', (e) => {
    const g = e.target.closest && e.target.closest('g[id^="editor-"]:not([id*="-paragraph-"])');
    const ob = g && FAKE.objs.find((x) => 'editor-' + x[1] === g.id && isText(x));
    if (!ob) return;
    const page = document.getElementById('editor-p').getScreenCTM();
    FAKE.sel = [ob[1]]; FAKE.editing = ob[1]; FAKE.caretAt = (e.clientX - page.e) / page.a; FAKE.render();
    // Slides scrolls the view to bring a frame wider than it into sight.
    if (FAKE.autoScroll) setTimeout(() => { document.getElementById('workspace-container').scrollLeft = FAKE.autoScroll; }, 80);
  }, true);
  // Room to scroll sideways, as Slides' workspace has.
  { const sp = document.createElement('div'); sp.style.cssText = 'position:absolute;left:0;top:0;width:3000px;height:1px'; document.getElementById('workspace').append(sp); }
  // Typing, as far as the tests need it.
  FAKE.type = (text) => { FAKE.texts[FAKE.editing] = text; FAKE.caretAt = null; FAKE.render(); };

  const d = document.querySelector('iframe').contentDocument;
  d.addEventListener('copy', (e) => {
    if (FAKE.editing) { e.clipboardData.setData('text/plain', FAKE.texts[FAKE.editing] || ''); e.preventDefault(); e.stopImmediatePropagation(); return; }
    const sel = FAKE.objs.filter((o) => FAKE.sel.includes(o[1]));
    if (!sel.some(isText)) return;
    const ents = [];
    sel.forEach((o) => {
      ents.push(o);
      if (!isText(o)) return;
      const t = FAKE.texts[o[1]] || '';
      ents.push([15, o[1], null, 0, t]);
      // Like Slides: each paragraph's alignment on its end mark (prop 12).
      const a = { left: 1, center: 2, right: 3 }[FAKE.align[o[1]] || 'left'];
      let at = 0;
      t.split('\n').forEach((para) => { at += para.length; ents.push([17, o[1], null, at, at + 1, [], [12, a]]); at += 1; });
    });
    e.clipboardData.setData(MIME, JSON.stringify({ data: JSON.stringify({ resolved: ents, unresolved: ents }) }));
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);
  d.addEventListener('paste', (e) => {
    const s = e.clipboardData.getData(MIME);
    if (!s) return;
    const data = JSON.parse(JSON.parse(s).data);
    const r = data.resolved;
    if (!r.some((x) => x[0] === 3 && x[2] === 108)) return;
    e.stopImmediatePropagation();
    FAKE.snap(); FAKE.pastes.push(r);
    if (data.unresolved) FAKE.styles.push(data.unresolved.filter((x) => x[0] === 17));
    const ids = {}, made = [];
    r.forEach((x) => {
      if (x[0] === 3) { const c = JSON.parse(JSON.stringify(x)); ids[x[1]] = c[1] = 'f' + (++FAKE.n); setP(c[4], 166, 1); FAKE.objs.push(c); made.push(c[1]); }
    });
    r.forEach((x) => { if (x[0] === 15 && ids[x[1]]) FAKE.texts[ids[x[1]]] = x[4]; });
    made.forEach((id) => FAKE.refit(FAKE.objs.find((o) => o[1] === id)));
    FAKE.sel = made; FAKE.render();
  }, true);
  d.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !FAKE.editing && FAKE.sel.length === 1 && isText(FAKE.objs.find((o) => o[1] === FAKE.sel[0]))) {
      FAKE.editing = FAKE.sel[0]; FAKE.caretAt = null; FAKE.allSelected = true; FAKE.render(); e.preventDefault(); e.stopImmediatePropagation();
      if (FAKE.autoScroll) setTimeout(() => { document.getElementById('workspace-container').scrollLeft = FAKE.autoScroll; }, 80);
    } else if (e.key === 'Backspace' && FAKE.editing) {
      const t = FAKE.texts[FAKE.editing] || '';
      FAKE.texts[FAKE.editing] = FAKE.allSelected ? '' : t.slice(0, -1);
      FAKE.allSelected = false; FAKE.snap(); FAKE.render(); e.preventDefault(); e.stopImmediatePropagation();
    } else if (e.key === 'Escape' && FAKE.editing) {
      FAKE.editing = null; FAKE.caretAt = null; FAKE.render(); e.preventDefault(); e.stopImmediatePropagation();
      // Slides scrolls to the selected (still wide) frame as editing ends, too.
      if (FAKE.autoScroll) setTimeout(() => { document.getElementById('workspace-container').scrollLeft = FAKE.autoScroll; }, 20);
    }
  }, true);

  // Format › Format options, and the sheet.
  const tb = document.getElementById('tb');
  const fm = document.createElement('div');
  fm.id = 'docs-format-menu'; fm.textContent = 'Format'; fm.style.cssText = 'padding:4px 8px;background:#eee';
  tb.append(fm);
  fm.addEventListener('mousedown', () => {
    if (document.querySelector('.goog-menu')) { document.querySelectorAll('.goog-menu').forEach((n) => n.remove()); return; }
    const m = document.createElement('div');
    m.className = 'goog-menu goog-menu-vertical';
    m.style.cssText = 'position:absolute;left:300px;top:44px;width:200px;background:#fff;border:1px solid #999;z-index:5';
    ['Text', 'Align & indent', 'Format options', 'Clear formatting'].forEach((t) => {
      const it = document.createElement('div'); it.className = 'goog-menuitem'; it.textContent = t; it.style.padding = '4px';
      if (t === 'Format options') it.addEventListener('click', () => { m.remove(); setTimeout(openSheet, 30); });
      m.append(it);
    });
    document.body.append(m);
  });
  let lid = 0;
  const targets = () => FAKE.objs.filter((o) => FAKE.sel.includes(o[1]));
  // Like Slides: a change is one undo step, and setting what's already
  // there is none.
  const apply = (fn) => {
    const before = JSON.stringify(FAKE.objs);
    targets().forEach(fn);
    FAKE.sheetOps++;
    if (JSON.stringify(FAKE.objs) !== before) FAKE.hist.push(before);
    FAKE.render();
  };
  function field(sec, label, onSet) {
    const l = document.createElement('span'); l.id = 'fl' + (++lid); l.textContent = label;
    const i = document.createElement('input'); i.type = 'number'; i.setAttribute('aria-labelledby', l.id);
    // The account's unit: inches unless FAKE.fieldPerIn says otherwise (96 = pixels).
    i.addEventListener('change', () => { const v = parseFloat(i.value); if (!isNaN(v)) apply((o) => onSet(o, Math.round(v * 100) / 100 / (FAKE.fieldPerIn || 1))); });
    sec.append(l, i);
    return i;
  }
  // Like Slides': dropdowns inside a section carry aria-expanded too.
  function combo(sec, text) {
    const c = document.createElement('div'); c.setAttribute('role', 'combobox'); c.setAttribute('aria-expanded', 'false'); c.textContent = text;
    sec.append(c);
  }
  function section(sheet, name) {
    const h = document.createElement('div'); h.setAttribute('role', 'button'); h.setAttribute('aria-expanded', 'false'); h.textContent = name;
    const body = document.createElement('div'); body.style.display = 'none';
    h.addEventListener('click', () => { const open = h.getAttribute('aria-expanded') !== 'true'; h.setAttribute('aria-expanded', String(open)); body.style.display = open ? 'block' : 'none'; });
    sheet.append(h, body);
    return body;
  }
  FAKE.sheet = null;
  FAKE.lock = true;
  function openSheet() {
    const ph = document.createElement('div'); ph.id = 'docs-wiz-sidebar-placeholder';
    ph.style.cssText = 'position:fixed;right:0;top:60px;width:300px;bottom:0;background:#fff;overflow:auto;z-index:4';
    const s = document.createElement('div'); s.className = 'appsElementsSideSheetRoot'; s.setAttribute('role', 'complementary');
    const h2 = document.createElement('h2'); h2.textContent = 'Format options';
    const x = document.createElement('button'); x.setAttribute('aria-label', 'Close side sheet'); x.textContent = '×';
    x.addEventListener('click', () => { ph.remove(); FAKE.sheet = null; });
    s.append(h2, x);
    const F = {};
    const size = section(s, 'Size & rotation');
    F.w = field(size, 'Width', (o, v) => { const a = v * U / BOX; if (FAKE.lock) o[3][3] *= a / o[3][0]; o[3][0] = a; });
    F.h = field(size, 'Height', (o, v) => { o[3][3] = v * U / BOX; });
    const ll = document.createElement('span'); ll.id = 'fl' + (++lid); ll.textContent = 'Lock aspect ratio';
    F.lock = document.createElement('input'); F.lock.type = 'checkbox'; F.lock.setAttribute('aria-labelledby', ll.id);
    F.lock.addEventListener('click', () => { FAKE.lock = F.lock.checked; });
    size.append(ll, F.lock);
    const pos = section(s, 'Position');
    combo(pos, 'From Top-left');
    F.x = field(pos, 'X', (o, v) => { o[3][4] = Math.round(v * U); });
    F.y = field(pos, 'Y', (o, v) => { o[3][5] = Math.round(v * U); });
    const fit = section(s, 'Text fitting');
    field(fit, 'Left', () => {}); field(fit, 'Right', () => {});
    combo(fit, 'None');
    ['DO_NOT_AUTO_FIT', 'TEXT_TO_SHAPE', 'SHAPE_TO_TEXT'].forEach((v, n) => {
      const r = document.createElement('input'); r.type = 'radio'; r.name = 'sketchy-auto-fit-radio-button'; r.value = v;
      r.addEventListener('click', () => apply((o) => { setP(o[4], 165, n); FAKE.refit(o); }));
      fit.append(r);
    });
    const padSet = (k) => (o, v) => { const p = pad(o).slice(); p[k] = Math.round(v * U); setP(o[4], 53, p); };
    F.pt = field(fit, 'Top', padSet(0)); F.pb = field(fit, 'Bottom', padSet(2)); F.pl = field(fit, 'Left', padSet(3)); F.pr = field(fit, 'Right', padSet(1));
    ph.append(s); document.body.append(ph);
    FAKE.sheet = F;
    FAKE.sheetOpens = (FAKE.sheetOpens || 0) + 1;
    FAKE.syncSheet();
  }
  FAKE.openSheet = openSheet;
  FAKE.syncSheet = () => {
    const F = FAKE.sheet, o = targets()[0];
    if (!F || !o) return;
    const inch = (u) => (u / U * (FAKE.fieldPerIn || 1)).toFixed(2);
    F.w.value = inch(BOX * o[3][0]); F.h.value = inch(BOX * o[3][3]); F.x.value = inch(o[3][4]); F.y.value = inch(o[3][5]);
    F.lock.checked = FAKE.lock;
    const p = pad(o); F.pt.value = inch(p[0]); F.pr.value = inch(p[1]); F.pb.value = inch(p[2]); F.pl.value = inch(p[3]);
    document.querySelectorAll('input[name="sketchy-auto-fit-radio-button"]').forEach((r, n) => { r.checked = (P(o[4], 165) || 0) === n; });
  };
  FAKE.textBox = (id, x, y, wIn, text, props = []) => {
    // Slides' own boxes always carry 165 (0 = don't resize).
    const o = [3, id, 108, [wIn * U / BOX, 0, 0, 0.3, x, y], (props.includes(165) ? [] : [165, 0]).concat([166, 1, 44, 0], props)];
    FAKE.objs.push(o); FAKE.texts[id] = text;
    return o;
  };
  FAKE.measure = (s) => ctx.measureText(s).width;
})();
