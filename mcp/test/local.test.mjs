// Local server tests: MCP over stdio and HTTP, against a site at SVGSLIDES_URL (see serve_site.py).
//
//   python3 test/serve_site.py 8080 &
//   SVGSLIDES_URL=http://127.0.0.1:8080 node --test test/
//
// The clipboard test needs Linux with an X display (e.g. xvfb-run) and xclip; it is skipped otherwise.
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { request } from 'node:http';
import { inflateRawSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import { webCustomData } from '../src/clipboard.js';
import { grid, single } from '../src/layout.js';
import { serveHttp } from '../src/server.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const SITE = process.env.SVGSLIDES_URL;
const MIME = 'application/x-vnd.google-docs-drawings-object+wrapped';
const CIRCLE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4" fill="currentColor"/></svg>';
const WIDE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 50"><rect width="200" height="50" fill="#f80"/></svg>';

async function remote(name, args) {
  const r = await fetch(SITE + '/mcp', { method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name, arguments: args } }) });
  return (await r.json()).result;
}
const ids = (p) => { let n = 0; const seen = new Map(); return p.replace(/ga[0-9a-f]{10}/g, (m) => { if (!seen.has(m)) seen.set(m, 'id' + ++n); return seen.get(m); }); };

test('layout matches /icons', () => {
  // icons.js: SIZES M = 72, single icon centered on 720 x 405
  assert.deepEqual(single(CIRCLE, 72), { kind: 'box', x: 324, y: 166.5, w: 72, h: 72 });
  assert.deepEqual(single(WIDE, 144), { kind: 'box', x: 288, y: 184.5, w: 144, h: 36 });
  const g = grid(6, 72);
  assert.equal(g.cols, 4);
  assert.equal(g.cell, 72);
  const big = grid(48, 72);
  assert.ok(big.cell < 72 && big.x >= 36 && big.y >= 36);
});

test('pickle encoding', () => {
  const b = webCustomData({ [MIME]: '{"data":"{\\"resolved\\":[]}"}' });
  assert.equal(b.toString('hex').slice(0, 24), 'b00000000100000035000000');
  assert.equal(b.length, 180); // the same 180 bytes Chrome writes for this copy
});

test('stdio server', { skip: !SITE && 'SVGSLIDES_URL not set' }, async (t) => {
  const client = new Client({ name: 'test', version: '0' });
  await client.connect(new StdioClientTransport({ command: process.execPath, args: [join(HERE, '..', 'bin', 'svgslides-mcp.js')], env: { ...process.env, SVGSLIDES_URL: SITE } }));
  t.after(() => client.close());

  const names = (await client.listTools()).tools.map((x) => x.name).sort();
  assert.deepEqual(names, ['copy_for_slides', 'copy_for_slides_link', 'get_icon', 'list_icon_sets', 'make_slides_file', 'search_icons', 'svg_to_slides_payload']);
  assert.equal(client.getServerVersion().name, 'svg-to-slides');
  assert.match(client.getInstructions(), /Cmd\+V/);

  await t.test('inline preview (MCP Apps)', async () => {
    const tools = (await client.listTools()).tools;
    const uri = 'ui://svg-to-slides/icons.html';
    assert.deepEqual(tools.filter((x) => x._meta?.ui?.resourceUri === uri).map((x) => x.name).sort(), ['copy_for_slides', 'copy_for_slides_link', 'get_icon', 'search_icons']);
    assert.equal((await client.listResources()).resources[0].mimeType, 'text/html;profile=mcp-app');
    const c = (await client.readResource({ uri })).contents[0];
    assert.match(c.text, /ui\/initialize/);
    assert.deepEqual(c._meta.ui.csp.resourceDomains, ['https://svgslid.es']);
    const r = await client.callTool({ name: 'search_icons', arguments: { query: 'gauge', set: 'lucide', limit: 2 } });
    const pv = r._meta['svgslid.es/preview'];
    assert.equal(pv.mode, 'search');
    assert.ok(pv.icons.every((i) => i.body && i.vb.length === 4));
    const rem = await remote('search_icons', { query: 'gauge', set: 'lucide', limit: 2 });
    assert.deepEqual(pv, rem._meta['svgslid.es/preview']);
  });

  await t.test('icon tools agree with the remote server', async () => {
    for (const [name, args] of [['search_icons', { query: 'house', limit: 5 }], ['search_icons', { query: 'github', kind: 'brand', limit: 3 }],
      ['get_icon', { icon: 'lucide:house', color: '#0066ff' }], ['get_icon', { icon: 'twemoji:rocket' }], ['list_icon_sets', { collection: 'Logos' }]]) {
      const local = await client.callTool({ name, arguments: args });
      const rem = await remote(name, args);
      assert.equal(local.isError, false, local.content[0].text);
      assert.deepEqual(local.structuredContent, rem.structuredContent, `${name} ${JSON.stringify(args)}`);
      if (name !== 'search_icons') assert.equal(local.content[0].text, rem.content[0].text);
    }
  });

  await t.test('copy link matches the remote server', async () => {
    const args = { icons: ['lucide:house', 'twemoji:rocket'], svg: [CIRCLE], color: '#ff0000', size: 'large' };
    const a = (await client.callTool({ name: 'copy_for_slides_link', arguments: args })).structuredContent;
    const b = (await remote('copy_for_slides_link', args)).structuredContent;
    assert.equal(a.url.split('#')[0], b.url.split('#')[0]);
    const svgOf = (u) => inflateRawSync(Buffer.from(u.split('#svg=')[1].replace(/-/g, '+').replace(/_/g, '/'), 'base64')).toString();
    assert.equal(svgOf(a.url), CIRCLE);
    assert.equal(svgOf(b.url), CIRCLE);
    assert.deepEqual(a.credit_lines, b.credit_lines);
  });

  await t.test('payload', async () => {
    const r = await client.callTool({ name: 'svg_to_slides_payload', arguments: { icons: ['lucide:house'] } });
    const { payload, shapes, layout } = r.structuredContent;
    const resolved = JSON.parse(JSON.parse(payload).data).resolved;
    assert.ok(shapes >= 1 && resolved.length >= shapes);
    assert.deepEqual(layout, { kind: 'box', x: 324, y: 166.5, w: 72, h: 72 });
    const g = await client.callTool({ name: 'svg_to_slides_payload', arguments: { icons: ['lucide:house', 'tabler:star', 'mdi:home'], svg: [WIDE] } });
    assert.equal(g.structuredContent.layout.kind, 'grid');
    assert.equal(g.structuredContent.groups >= 1, true);
  });

  await t.test('errors are tool results', async () => {
    for (const args of [{}, { icons: ['nope'] }, { icons: ['lucide:not-a-real-icon-xyz'] }, { svg: ['hello'] }, { files: ['/etc/passwd'] }, { color: 'blue', icons: ['lucide:house'] },
      { svg: ['<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0"></svg'] }]) {
      const r = await client.callTool({ name: 'svg_to_slides_payload', arguments: args });
      assert.equal(r.isError, true, JSON.stringify(args));
    }
  });

  await t.test('make_slides_file goes through the Web Uploader', async () => {
    const r = await client.callTool({ name: 'make_slides_file', arguments: { icons: ['lucide:house'], svg: [CIRCLE] } });
    assert.equal(r.isError, false, r.content[0].text);
    assert.match(r.structuredContent.link, /drive\.google\.com/);
    assert.equal(r.structuredContent.slides, 2);
  });

  await t.test('copy_for_slides writes the clipboard', { skip: !(process.platform === 'linux' && process.env.DISPLAY) && 'needs an X display' }, async () => {
    const r = await client.callTool({ name: 'copy_for_slides', arguments: { icons: ['lucide:house', 'tabler:star'], color: '#0066ff' } });
    assert.equal(r.isError, false, r.content[0].text);
    await new Promise((ok) => setTimeout(ok, 300));
    const raw = execFileSync('xclip', ['-selection', 'clipboard', '-o', '-t', 'chromium/x-web-custom-data']);
    const p = await client.callTool({ name: 'svg_to_slides_payload', arguments: { icons: ['lucide:house', 'tabler:star'], color: '#0066ff' } });
    const expect = webCustomData({ [MIME]: p.structuredContent.payload });
    assert.equal(ids(raw.toString('utf16le')), ids(expect.toString('utf16le')));
  });
});

test('http server', { skip: !SITE && 'SVGSLIDES_URL not set' }, async (t) => {
  const http = await serveHttp({ port: 8799 });
  t.after(() => http.close());
  const client = new Client({ name: 'test', version: '0' });
  await client.connect(new StreamableHTTPClientTransport(new URL('http://127.0.0.1:8799/mcp')));
  const r = await client.callTool({ name: 'get_icon', arguments: { icon: 'lucide:house' } });
  assert.equal(r.structuredContent.id, 'lucide:house');
  await client.close();
  // DNS rebinding: a page on another name must not reach the local server. (fetch can't set Host.)
  const body = JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/list' });
  const bad = await new Promise((ok, fail) => request({ host: '127.0.0.1', port: 8799, path: '/mcp', method: 'POST',
    headers: { host: 'evil.example:8799', 'content-type': 'application/json', accept: 'application/json, text/event-stream', 'content-length': Buffer.byteLength(body) } },
  (res) => { res.resume(); ok({ status: res.statusCode }); }).on('error', fail).end(body));
  assert.equal(bad.status, 403);
});
