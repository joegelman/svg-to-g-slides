// SVG to Slides for Figma: main thread.
// Exports the current selection as SVG strings and hands them to the UI, which converts them to
// Google Slides shapes and writes them to the clipboard when the user clicks Copy. The export runs
// ahead of the click, because a clipboard write has to happen inside the click itself.

const MAX = 48;
const EXTENSION_URL = 'https://svgslid.es/chrome?utm_source=figma&utm_medium=plugin';

figma.showUI(__html__, { width: 320, height: 470, themeColors: true, title: 'SVG to Slides' });

let gen = 0;
let timer = null;

function exportable(n) {
  return n && 'exportAsync' in n && n.visible !== false;
}

async function sendSelection() {
  const my = ++gen;
  const all = figma.currentPage.selection.filter(exportable);
  if (!all.length) {
    figma.ui.postMessage({ type: 'selection', items: [], total: 0 });
    return;
  }
  const sel = all.slice(0, MAX);
  figma.ui.postMessage({ type: 'busy', count: sel.length });
  const items = [];
  for (const n of sel) {
    let svg = null, error = null;
    try {
      svg = await n.exportAsync({ format: 'SVG_STRING', svgOutlineText: true, svgIdAttribute: false, svgSimplifyStroke: true });
    } catch (e) {
      error = String(e && e.message || e);
    }
    if (my !== gen) return; // the selection changed while exporting
    // The SVG export covers the render bounds (strokes and effects included), so use those for placement.
    const b = n.absoluteRenderBounds || n.absoluteBoundingBox || { x: 0, y: 0, width: n.width || 1, height: n.height || 1 };
    items.push({ id: n.id, name: n.name, type: n.type, svg, error, x: b.x, y: b.y, w: b.width, h: b.height });
  }
  figma.ui.postMessage({ type: 'selection', items, total: all.length });
}

function refreshSoon(ms) {
  clearTimeout(timer);
  timer = setTimeout(sendSelection, ms || 250);
}

figma.on('selectionchange', () => refreshSoon(150));
figma.on('currentpagechange', () => refreshSoon(150));
// Edits to a selected layer change its SVG; re-export so Copy always takes the current version.
figma.currentPage.on('nodechange', (e) => {
  const ids = new Set(figma.currentPage.selection.map((n) => n.id));
  if (e.nodeChanges.some((c) => ids.has(c.id) || (c.node && c.node.parent && ids.has(c.node.parent.id)))) refreshSoon(400);
});

figma.ui.onmessage = (m) => {
  if (!m) return;
  if (m.type === 'notify') figma.notify(m.text, { timeout: m.timeout || 3000 });
  else if (m.type === 'open-extension') figma.openExternal(EXTENSION_URL);
  else if (m.type === 'open') figma.openExternal(m.url);
  else if (m.type === 'refresh') sendSelection();
  else if (m.type === 'resize') figma.ui.resize(320, Math.max(300, Math.min(700, m.height | 0)));
};

sendSelection();
