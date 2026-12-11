// The local server's tools. Names, descriptions and input schemas come from ../tools.json, shared
// with the remote server (cloud/mcp_server.py); result text follows the remote's wording.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { bundleFor, describe, MIME } from './convert.js';
import { layoutFor, sizePt } from './layout.js';
import { writeSlidesClipboard } from './clipboard.js';
import { SITE, ToolError, collect, copyLink, creditLine, hexColor, iconData, iconId, iconSets, iconSvg, makeSlidesFile, searchIcons } from './library.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const RAW = JSON.parse(readFileSync(join(HERE, '..', 'tools.json'), 'utf8'));

function resolveSchema(node, surface) {
  if (Array.isArray(node)) return node.map((x) => resolveSchema(x, surface));
  if (!node || typeof node !== 'object') return node;
  if (node.$ref) return resolveSchema(RAW.definitions[node.$ref.split('/').pop()], surface);
  const out = {};
  for (const [k, v] of Object.entries(node)) {
    if (k === 'x-local') continue;
    if (k === 'properties') {
      out[k] = Object.fromEntries(Object.entries(v).filter(([, pv]) => !(surface === 'remote' && pv['x-local'])).map(([pk, pv]) => [pk, resolveSchema(pv, surface)]));
    } else out[k] = resolveSchema(v, surface);
  }
  return out;
}

export const SERVER = RAW.server;
export function toolList(surface = 'local') {
  return RAW.tools.filter((t) => t.surfaces.includes(surface)).map(({ surfaces, preview, ...t }) => {
    const out = resolveSchema(t, surface);
    if (preview) out._meta = { ui: { resourceUri: RAW.ui.uri } };
    return out;
  });
}

// MCP Apps (modelcontextprotocol/ext-apps): hosts that support it render ui/icons.html under preview
// tools. The icon bodies it draws travel in the result's _meta, which stays out of the model's context.
export const UI_MIME = 'text/html;profile=mcp-app';
export function uiResource() {
  const ui = RAW.ui;
  return {
    entry: { uri: ui.uri, name: ui.name, description: ui.description, mimeType: UI_MIME },
    content: { uri: ui.uri, mimeType: UI_MIME, text: readFileSync(join(HERE, '..', ui.file), 'utf8'), _meta: { ui: ui.meta } },
  };
}
const PREVIEW = 'svgslid.es/preview';
const previewIcon = (ic) => ({ id: `${ic.set}:${ic.name}`, set: ic.set, name: ic.name, vb: ic.vb, body: ic.body, style: ic.style, kind: ic.kind,
  credit_required: !!ic.credit, credit_line: ic.credit ? ic.credit_line || null : null, page: `${SITE}/icons/${ic.set}/${ic.name}` });
function itemsPreview(items, extra) {
  return { [PREVIEW]: { mode: 'copy', sub: '', icons: items.filter((i) => i.icon).map((i) => previewIcon(i.icon)),
    svgs: items.filter((i) => !i.icon && i.raw.length <= 300_000).map((i) => ({ label: i.label, svg: i.raw })), ...extra } };
}

const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const creditsOf = (items) => items.map((i) => i.credit).filter(Boolean);
const creditText = (c) => (c.length ? '\nCredit lines to add to the deck:\n' + c.join('\n') : '');

async function convertItems(args, local) {
  const { items, color } = await collect(args, { local });
  const svgs = items.map((i) => i.svg);
  const layout = layoutFor(svgs, sizePt(args, items.every((i) => i.id)));
  const bundle = bundleFor(svgs, layout);
  return { items, color, bundle, layout };
}

const handlers = {
  async search_icons(a) {
    const q = String(a.query || '').trim().slice(0, 80);
    const limit = Math.max(1, Math.min(+a.limit || 20, 50));
    const page = Math.max(0, Math.min(+a.page || 0, 400));
    const p = { q, limit, page, facets: 0 };
    for (const k of ['style', 'kind', 'set']) if (a[k]) p[k] = a[k];
    if (a.credit_free) p.license = 'no-credit';
    const res = await searchIcons(p);
    const results = res.items.map((i) => ({ id: `${i.set}:${i.name}`, name: i.name, set: i.set, style: i.style, kind: i.kind,
      credit_required: !!i.credit, page: `${SITE}/icons/${i.set}/${i.name}`, svg: `${SITE}/icons/${i.set}/${i.name}.svg` }));
    const head = (q ? `${res.total.toLocaleString('en-US')} icons match '${q}'` : `${res.total.toLocaleString('en-US')} icons`) + (results.length ? ` (page ${page}, showing ${results.length})` : '');
    const lines = [head, ...results.map((i) => `- ${i.id} · ${i.style} ${i.kind}${i.credit_required ? ' · credit required' : ''}`)];
    if (results.length) lines.push('Use the ids with get_icon, copy_for_slides, copy_for_slides_link or make_slides_file.');
    const sets = Object.fromEntries((await iconSets().catch(() => [])).map((x) => [x.prefix, x]));
    const prev = res.items.map((i) => previewIcon({ ...i, credit_line: i.credit && sets[i.set] ? creditLine(sets[i.set], i.name) : null }));
    const title = q ? `${res.total.toLocaleString('en-US')} icons match “${q}”` : `${res.total.toLocaleString('en-US')} icons`;
    const sub = (res.total > prev.length ? `showing ${prev.length}` : '') + (page ? `, page ${page}` : '');
    const meta = { [PREVIEW]: { mode: 'search', title, sub, icons: prev, svgs: [] } };
    return [lines.join('\n'), { total: res.total, page, results }, meta];
  },

  async get_icon(a) {
    const [s, n] = iconId(a.icon);
    const ic = await iconData(s, n);
    if (!ic) throw new ToolError(`No icon ${s}:${n}. Search for it with search_icons.`);
    const color = hexColor(a.color) || '#000000';
    const svg = iconSvg(ic, color);
    const custom = color !== '#000000';
    const data = { id: `${s}:${n}`, name: n, set: s, set_name: ic.set_name, style: ic.style, kind: ic.kind, author: ic.author,
      license: ic.license_title, license_url: ic.license_url, credit_required: !!ic.credit, credit_line: ic.credit_line,
      page: `${SITE}/icons/${s}/${n}`, svg_url: `${SITE}/icons/${s}/${n}.svg` + (custom ? `?color=${color.slice(1)}` : ''),
      copy_for_slides_link: copyLink([{ id: [s, n] }], { color: custom ? color : null }), svg };
    const text = `${s}:${n} from ${ic.set_name}${ic.author ? ' by ' + ic.author : ''}, ${ic.license_title}. ` +
      (data.credit_required ? 'Credit required: ' + data.credit_line : 'No credit needed on the slide.') +
      (ic.kind === 'brand' ? '\nThis is a logo; the mark belongs to its owner.' : '') +
      `\nPage: ${data.page}\nCopy for Slides: ${data.copy_for_slides_link}\n\n${svg}`;
    const meta = { [PREVIEW]: { mode: 'icon', title: `${s}:${n}`, sub: `${ic.set_name} · ${ic.license_title}`, icons: [previewIcon(ic)], svgs: [], color: custom ? color : null } };
    return [text, data, meta];
  },

  async list_icon_sets(a) {
    const q = String(a.query || '').trim().toLowerCase();
    const coll = String(a.collection || '').trim().toLowerCase();
    const limit = Math.max(1, Math.min(+a.limit || 60, 300));
    const all = (await iconSets()).filter((s) => (!q || s.name.toLowerCase().includes(q) || s.prefix.includes(q))
      && (!coll || coll === String(s.category || '').toLowerCase()) && !(a.credit_free && s.attribution) && !(a.featured_only && !s.featured))
      .map((s) => ({ prefix: s.prefix, name: s.name, icons: s.total, license: s.license_title, credit_required: !!s.attribution,
        collection: s.category || '', colors: s.palette ? 'multicolor' : 'single', featured: !!s.featured, page: `${SITE}/icons/${s.prefix}` }));
    const sets = all.slice(0, limit);
    const lines = [`${all.length} sets` + (all.length > sets.length ? ` (showing ${sets.length})` : ''),
      ...sets.map((s) => `- ${s.prefix}: ${s.name}, ${s.icons.toLocaleString('en-US')} icons, ${s.license}${s.credit_required ? ', credit required' : ''}${s.collection ? ', ' + s.collection : ''}`)];
    return [lines.join('\n'), { total: all.length, sets }];
  },

  async copy_for_slides(a) {
    const { items, bundle } = await convertItems(a, true);
    const res = await writeSlidesClipboard(bundle);
    if (!res.ok) {
      throw new ToolError(`Could not write the clipboard (${res.error}). Use copy_for_slides_link instead and give the user the link.`);
    }
    const { shapes } = describe(bundle);
    const n = items.length;
    const credits = creditsOf(items);
    const text = `Copied ${plural(n, 'item')} (${plural(shapes, 'shape')}) to the clipboard. ` +
      'Tell the user: click a slide in Google Slides and press Cmd+V (Ctrl+V on Windows).' +
      (n > 1 ? ' They land as a grid, each its own group.' : '') + creditText(credits);
    const meta = itemsPreview(items, { title: `Copied ${plural(n, 'item')}`, color: hexColor(a.color), size: a.size || null });
    return [text, { copied: n, shapes, clipboard: res.via, credit_lines: credits }, meta];
  },

  async copy_for_slides_link(a) {
    const { items, color } = await collect(a, { local: true });
    const size = ['small', 'medium', 'large'].includes(a.size) ? a.size : null;
    const url = copyLink(items, { color, size, size_pt: a.size_pt });
    const n = items.length;
    const credits = creditsOf(items);
    const text = `Copy for Slides link for ${plural(n, 'item')}:\n${url}\n\n` +
      'Open it in a desktop browser, click Copy for Slides, then click a slide in Google Slides and press Cmd+V (Ctrl+V on Windows).' +
      (n > 1 ? ' Several items land as a grid.' : '') + creditText(credits);
    const meta = itemsPreview(items, { title: `${plural(n, 'item')} for Google Slides`, color, size: size || (items.every((i) => i.id) ? 'medium' : 'large'), link: url });
    return [text, { url, count: n, credit_lines: credits }, meta];
  },

  async make_slides_file(a) {
    const { items } = await collect(a, { local: true, maxItems: 25 });
    const d = await makeSlidesFile(items, a.title);
    const credits = creditsOf(items);
    const text = `Made a ${items.length}-slide file: ${d.link}\nIt opens in Google Slides; every path is an editable shape. ` +
      `The link works for ${d.retention_days || 7} days. To keep the file, open it and choose File > Make a copy.` + creditText(credits);
    return [text, { link: d.link, slides: items.length, retention_days: d.retention_days || 7, credit_lines: credits }];
  },

  async svg_to_slides_payload(a) {
    const { items, bundle, layout } = await convertItems(a, true);
    const payload = bundle[MIME];
    const { shapes, groups } = describe(bundle);
    const text = `Google Slides clipboard payload for ${plural(items.length, 'item')} (${plural(shapes, 'shape')}), MIME type ${MIME}.\n` +
      'In a page, inside a user gesture: document.addEventListener("copy", e => { e.preventDefault(); e.clipboardData.setData(MIME, payload) }, { once: true }); document.execCommand("copy"). Then paste into a slide.\n\n' + payload;
    return [text, { mime: MIME, payload, shapes, groups, layout }];
  },
};

export async function callTool(name, args) {
  const fn = handlers[name];
  if (!fn || !RAW.tools.some((t) => t.name === name && t.surfaces.includes('local'))) return null;
  try {
    const [text, data, meta] = await fn(args || {});
    return { content: [{ type: 'text', text }], structuredContent: data, isError: false, ...(meta ? { _meta: meta } : {}) };
  } catch (e) {
    const msg = e instanceof ToolError || e?.name === 'ConvertError' || e?.constructor?.name === 'ConvertError' ? e.message : `${e?.name || 'Error'}: ${e?.message || e}`;
    return { content: [{ type: 'text', text: msg }], isError: true };
  }
}
