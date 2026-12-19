// svgslid.es: the icon library's JSON API and the Web Uploader. SVGSLIDES_URL points elsewhere for
// testing (e.g. http://127.0.0.1:8080).
import { readFile, stat } from 'node:fs/promises';
import { basename, extname, resolve } from 'node:path';
import { deflateRawSync } from 'node:zlib';

export const SITE = 'https://svgslid.es';
const base = () => (process.env.SVGSLIDES_URL || SITE).replace(/\/$/, '');
const UA = 'svgslides-mcp (+https://svgslid.es/mcp)';
const MAX_SVG_BYTES = 2_000_000;
const MAX_FRAGMENT = 60_000;

export class ToolError extends Error {}

async function getJSON(path) {
  let r;
  try { r = await fetch(base() + path, { headers: { 'User-Agent': UA, Accept: 'application/json' } }); }
  catch (e) { throw new ToolError(`Could not reach ${base()}: ${e.cause?.code || e.message}`); }
  if (r.status === 404) return null;
  if (!r.ok) throw new ToolError(`${base()}${path.split('?')[0]} returned HTTP ${r.status}`);
  return r.json();
}

export const searchIcons = (p) => getJSON('/api/icons/search?' + new URLSearchParams(p));
export const iconData = (set, name) => getJSON(`/api/icons/icon/${encodeURIComponent(set)}/${encodeURIComponent(name)}`);
let setsCache = null;
export async function iconSets() {
  if (!setsCache) setsCache = await getJSON('/api/icons/sets');
  return setsCache;
}

const ICON_ID = /^(?:https?:\/\/[^/]+)?\/?(?:icons\/)?([a-z0-9][a-z0-9-]*)[:/]([a-z0-9][a-z0-9_.-]*?)(?:\.svg|\.md)?$/;
export function iconId(s) {
  const m = ICON_ID.exec(String(s || '').trim().toLowerCase());
  if (!m) throw new ToolError(`${JSON.stringify(s)} is not an icon id. Use set:name as search_icons returns it, e.g. lucide:house.`);
  return [m[1], m[2]];
}

export function hexColor(c) {
  if (!c) return null;
  const m = /^#?([0-9a-fA-F]{6})$/.exec(String(c).trim());
  if (!m) throw new ToolError(`color must be a hex color like #0066FF, not ${JSON.stringify(c)}`);
  return '#' + m[1].toUpperCase();
}

// icons.py credit_line, from a set record of /api/icons/sets.
export function creditLine(set, name) {
  const who = set.author ? ` by ${set.author}` : '';
  return `“${name}” icon from ${set.name}${who}, ${set.license_title} (${set.license_url || set.license})`;
}

// The icon as svgslid.es serves it (icons.py svg_text), recolored.
export function iconSvg(ic, color) {
  const [l, t, w, h] = ic.vb;
  const body = color ? ic.body.replaceAll('currentColor', color) : ic.body;
  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="${l} ${t} ${w} ${h}">${body}</svg>`;
}

function checkSvg(text, where) {
  if (Buffer.byteLength(text) > MAX_SVG_BYTES) throw new ToolError(`${where} is larger than 2 MB`);
  if (!/<svg[\s>]/i.test(text)) throw new ToolError(`${where} is not an SVG`);
  return text;
}

async function fetchSvg(url) {
  let u;
  try { u = new URL(url); } catch { throw new ToolError(`Not a URL: ${url}`); }
  if (!/^https?:$/.test(u.protocol)) throw new ToolError(`Only http(s) URLs can be fetched: ${url}`);
  let r;
  try { r = await fetch(u, { headers: { 'User-Agent': UA, Accept: 'image/svg+xml,*/*;q=0.5' }, redirect: 'follow', signal: AbortSignal.timeout(10000) }); }
  catch (e) { throw new ToolError(`Could not fetch ${url}: ${e.cause?.code || e.message}`); }
  if (!r.ok) throw new ToolError(`${url} returned HTTP ${r.status}`);
  return checkSvg(await r.text(), url);
}

async function readSvgFile(p) {
  const full = resolve(p.replace(/^~(?=\/|$)/, process.env.HOME || '~'));
  if (extname(full).toLowerCase() !== '.svg') throw new ToolError(`${p} is not an .svg file`);
  let st;
  try { st = await stat(full); } catch { throw new ToolError(`No such file: ${p}`); }
  if (st.size > MAX_SVG_BYTES) throw new ToolError(`${p} is larger than 2 MB`);
  return checkSvg(await readFile(full, 'utf8'), p);
}

// Everything a tool call names, in order: icons, svg, urls, files.
// Returns [{ label, svg, icon?, credit? }].
export async function collect(args, { maxItems = 48, local = false } = {}) {
  const color = hexColor(args.color);
  const items = [];
  const ids = (args.icons || []).map(iconId);
  const n = ids.length + (args.svg || []).length + (args.urls || []).length + (args.files || []).length;
  if (!n) throw new ToolError('Give at least one of icons, svg, urls' + (local ? ' or files.' : '.'));
  if (n > maxItems) throw new ToolError(`Up to ${maxItems} items at a time.`);
  if (!local && (args.files || []).length) throw new ToolError("files are paths on the user's computer; pass the SVG markup in svg instead.");
  const icons = await Promise.all(ids.map(([s, nm]) => iconData(s, nm)));
  icons.forEach((ic, i) => {
    if (!ic) throw new ToolError(`No icon ${ids[i].join(':')}. Search for it with search_icons.`);
    items.push({ label: `${ic.set}:${ic.name}`, id: [ic.set, ic.name], icon: ic,
      svg: iconSvg(ic, ic.style === 'color' ? null : (color || '#000000')), credit: ic.credit ? ic.credit_line : null });
  });
  const recolor = (s) => (color ? s.replaceAll('currentColor', color) : s);
  for (const s of args.svg || []) items.push({ label: `SVG ${items.length + 1}`, svg: recolor(checkSvg(String(s), 'An svg item')), raw: String(s) });
  for (const u of args.urls || []) { const s = await fetchSvg(u); items.push({ label: u, svg: recolor(s), raw: s }); }
  for (const f of args.files || []) { const s = await readSvgFile(f); items.push({ label: basename(f), svg: recolor(s), raw: s }); }
  return { items, color };
}

const b64url = (b) => Buffer.from(b).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

// Same link as cloud/mcp_server.py copy_link: icons in the query, SVG markup deflated in the #fragment.
export function copyLink(items, { color, size, size_pt } = {}) {
  const q = [];
  const ids = items.filter((i) => i.id).map((i) => i.id.join(':'));
  if (ids.length) q.push('icons=' + ids.join(','));
  if (color) q.push('color=' + color.slice(1).toLowerCase());
  if (Number.isFinite(size_pt) && size_pt) q.push('size=' + String(+size_pt));
  else if (size) q.push('size=' + ({ small: 's', medium: 'm', large: 'l' }[size] || 'm'));
  let url = `${SITE}/copy` + (q.length ? '?' + q.join('&') : '');
  const svgs = items.filter((i) => !i.id);
  if (svgs.length) {
    const frag = svgs.map((i) => 'svg=' + b64url(deflateRawSync(Buffer.from(i.raw), { level: 9 }))).join('&');
    if (frag.length > MAX_FRAGMENT) throw new ToolError('These SVGs are too large to carry in a link. Use copy_for_slides or make_slides_file.');
    url += '#' + frag;
  }
  return url;
}

// The Web Uploader's API: one slide per SVG, a Drive link that lasts 7 days.
export async function makeSlidesFile(items, title) {
  const form = new FormData();
  const safe = String(title || '').replace(/[^A-Za-z0-9 ._-]+/g, '').trim().slice(0, 80);
  items.forEach((it, i) => {
    const stem = items.length === 1 && safe ? safe : `${String(i + 1).padStart(2, '0')}-${it.id ? it.id.join('-') : 'svg'}`;
    form.append('files', new Blob([it.svg], { type: 'image/svg+xml' }), stem + '.svg');
  });
  let r;
  try { r = await fetch(base() + '/convert', { method: 'POST', body: form, headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(120000) }); }
  catch (e) { throw new ToolError(`Could not reach ${base()}: ${e.cause?.code || e.message}`); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok || !d.link) throw new ToolError(`The Web Uploader could not make the file: ${d.detail || 'HTTP ' + r.status}`);
  return d;
}
