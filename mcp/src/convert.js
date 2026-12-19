// The site's converter (cloud/static/icons/vendor/svg-convert.js, the same file /icons and the Figma
// plugin run) loaded into Node. It expects a browser: DOMParser, TextDecoder, crypto, and `self` for
// its exports and for the Shape tools geometry (geo-ops.js) it uses for stroke outlines and clips.
// linkedom stands in for the DOM. linkedom is lenient about broken XML, so saxes checks the file
// first and the error matches what the browser reports.
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import { DOMParser, parseHTML } from 'linkedom';
import { SaxesParser } from 'saxes';

const HERE = dirname(fileURLToPath(import.meta.url));
// Published package: vendor/ (filled by `npm run sync`). In the repo: the site's own copy.
const CANDIDATES = [join(HERE, '..', 'vendor'), join(HERE, '..', '..', 'cloud', 'static', 'icons', 'vendor')];
const VENDOR = CANDIDATES.find((d) => existsSync(join(d, 'svg-convert.js')));
if (!VENDOR) throw new Error('svg-convert.js not found. In the repo it is cloud/static/icons/vendor; run `npm run sync` to copy it into mcp/vendor.');

export const MIME = 'application/x-vnd.google-docs-drawings-object+wrapped';

class StrictDOMParser {
  parseFromString(text, type) {
    const sax = new SaxesParser({ xmlns: false });
    let why = null;
    sax.on('error', (e) => { if (!why) why = String(e.message || e).split('\n')[0]; });
    try { sax.write(text).close(); } catch (e) { why = why || String(e.message || e); }
    if (why) {
      // Same shape the browser gives the converter: a <parsererror> whose first line is the reason.
      return new DOMParser().parseFromString(`<parsererror><div>${why.replace(/[<&]/g, ' ')}</div></parsererror>`, 'text/xml');
    }
    return new DOMParser().parseFromString(text, type);
  }
}

// Paper.js (inside geo-ops.js) sets itself up on a 1×1 canvas. Only its path geometry is used, so a
// 2D context that accepts every call and draws nothing is enough. tests/parity.mjs checks the output
// against the same files run in Chrome.
function pageForPaper() {
  const page = parseHTML('<!doctype html><html><head></head><body></body></html>');
  const canvas = page.document.createElement('canvas');
  const noop = () => ({ width: 0 });
  Object.getPrototypeOf(canvas).getContext = function () {
    if (!this.__ctx) this.__ctx = new Proxy({ canvas: this }, { get: (t, k) => (k in t ? t[k] : noop), set: (t, k, v) => ((t[k] = v), true) });
    return this.__ctx;
  };
  // Paper's view checks `element instanceof window.HTMLCanvasElement`.
  return { document: page.document, HTMLCanvasElement: canvas.constructor, HTMLImageElement: page.HTMLImageElement || function () {} };
}

let api = null;
export function converter() {
  if (api) return api;
  const sandbox = {
    DOMParser: StrictDOMParser, TextDecoder, TextEncoder, crypto: globalThis.crypto,
    ...pageForPaper(), navigator: { userAgent: 'node' },
    addEventListener() {}, removeEventListener() {}, setTimeout, clearTimeout, console,
    // Paper's view asks for animation frames; nothing is drawn, so none are needed (and no timer keeps Node alive).
    requestAnimationFrame: () => 0, cancelAnimationFrame() {}, setInterval: () => 0, clearInterval() {},
  };
  sandbox.self = sandbox;
  sandbox.window = sandbox;
  const ctx = vm.createContext(sandbox);
  // geo-ops.js declares `var GEO`; in a script context that lands on the context's global, which is `self`.
  for (const f of ['geo-ops.js', 'svg-convert.js']) {
    const p = join(VENDOR, f);
    if (existsSync(p)) vm.runInContext(readFileSync(p, 'utf8'), ctx, { filename: f });
  }
  if (!sandbox.SVG2S_CONVERT) throw new Error('svg-convert.js did not load.');
  api = sandbox.SVG2S_CONVERT;
  api.hasGeometry = Boolean(sandbox.GEO);
  return api;
}

const enc = (s) => (typeof s === 'string' ? new TextEncoder().encode(s) : s);

// Clipboard bundle ({ [MIME]: json }) for SVGs placed by a layout from layout.js.
export function bundleFor(svgs, layout) {
  const c = converter();
  const src = svgs.map(enc);
  if (layout.kind === 'grid') return c.buildClipGridAt(src, layout.x, layout.y, layout.cell, layout.gap, layout.cols);
  if (layout.kind === 'boxes') return c.buildClipPlacedAt(src, layout.boxes);
  return c.buildClipBundleAt(src, layout.x, layout.y, layout.w, layout.h);
}

// Count the shapes and groups in a bundle, for a one-line summary.
export function describe(bundle) {
  const resolved = JSON.parse(JSON.parse(bundle[MIME]).data).resolved;
  return { shapes: resolved.filter((e) => e[0] === 3).length, groups: resolved.filter((e) => e[0] === 2).length };
}
