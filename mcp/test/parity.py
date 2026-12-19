#!/usr/bin/env python3
"""Check that the MCP server's converter (Node, mcp/src/convert.js) writes the same clipboard
payload as the page converter in Chrome (/icons, the Figma plugin): same scripts, same layouts,
same numbered ids, compared byte for byte.

    python3 mcp/test/parity.py                       # every .svg in the repo
    python3 mcp/test/parity.py --fuzz 300            # plus 300 random SVGs (tools/convert-parity/fuzz_gen.py)
    python3 mcp/test/parity.py --iconify DIR --per-set 40
        # plus icons from unpacked @iconify-json/<set> packages under DIR (npm pack, then untar)

Needs: pip install playwright, and Chrome (CHROME=/path/to/chrome, default: Playwright's Chromium).
"""
import glob, json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
VENDOR = os.path.join(REPO, 'cloud', 'static', 'icons', 'vendor')
MIME = 'application/x-vnd.google-docs-drawings-object+wrapped'
BOX = {'kind': 'box', 'x': 324, 'y': 166.5, 'w': 72, 'h': 72}  # a Medium icon, centered on a 16:9 slide


def icon_svg(icons, name, w, h, color='#000000'):
    ic = icons['icons'][name]
    body = ic['body'].replace('currentColor', color)
    l, t = ic.get('left', icons.get('left', 0)), ic.get('top', icons.get('top', 0))
    w, h = ic.get('width', w), ic.get('height', h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="{l} {t} {w} {h}">{body}</svg>')


def cases(argv):
    out = []
    fuzz, iconify, per_set = 0, None, 30
    it = iter(argv)
    for a in it:
        if a == '--fuzz': fuzz = int(next(it))
        elif a == '--iconify': iconify = next(it)
        elif a == '--per-set': per_set = int(next(it))
    files = subprocess.run(['git', '-C', REPO, 'ls-files', '*.svg'], capture_output=True, text=True).stdout.split()
    for f in files:
        out.append({'name': f, 'svgs': [open(os.path.join(REPO, f), 'rb').read().decode('utf-8', 'replace')], 'layout': BOX})
    if fuzz:
        gen = os.path.join(REPO, 'tools', 'convert-parity', 'fuzz_gen.py')
        tmp = os.path.join(HERE, '.fuzz')
        os.makedirs(tmp, exist_ok=True)
        subprocess.run([sys.executable, gen, '7'], cwd=tmp, check=False, capture_output=True)
        for f in sorted(glob.glob(os.path.join(tmp, '**', '*.svg'), recursive=True))[:fuzz]:
            out.append({'name': 'fuzz/' + os.path.basename(f), 'svgs': [open(f, encoding='utf-8', errors='replace').read()], 'layout': BOX})
    if iconify:
        R = random.Random(7)
        for pj in sorted(glob.glob(os.path.join(iconify, '*', 'package', 'icons.json'))):
            data = json.load(open(pj))
            w, h = data.get('width', 16), data.get('height', 16)
            names = sorted(data['icons'])
            pick = R.sample(names, min(per_set, len(names)))
            svgs = [icon_svg(data, n, w, h) for n in pick]
            for n, s in zip(pick, svgs):
                out.append({'name': f"{data['prefix']}:{n}", 'svgs': [s], 'layout': BOX})
            # One grid per set, the way /icons copies a multi-select (6 icons, 3 columns).
            out.append({'name': f"{data['prefix']}:grid", 'svgs': svgs[:6],
                        'layout': {'kind': 'grid', 'x': 240, 'y': 120, 'cell': 72, 'gap': 36, 'cols': 3}})
    return out


def chrome_side(cs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg = b.new_page()
        pg.set_content('<html></html>')
        for f in ('svg-convert.js', 'geo-ops.js'):  # the order /icons loads them in
            pg.add_script_tag(content=open(os.path.join(VENDOR, f)).read())
        pg.evaluate("() => { self.__n = 0; SVG2S_CONVERT._setIdSource(() => 'ga' + (++self.__n).toString(16).padStart(10, '0')); }")
        out = pg.evaluate("""([cases, mime]) => {
            const r = {};
            for (const k of cases) {
              self.__n = 0;
              const src = k.svgs.map((s) => new TextEncoder().encode(s)), L = k.layout;
              try {
                r[k.name] = { ok: (L.kind === 'grid' ? SVG2S_CONVERT.buildClipGridAt(src, L.x, L.y, L.cell, L.gap, L.cols)
                                   : SVG2S_CONVERT.buildClipBundleAt(src, L.x, L.y, L.w, L.h))[mime] };
              } catch (e) { r[k.name] = { err: e.constructor.name + ': ' + String(e.message).slice(0, 160) }; }
            }
            return r;
        }""", [cs, MIME])
        b.close()
    return out


def node_side(cs):
    r = subprocess.run([os.environ.get('NODE', 'node'), os.path.join(HERE, 'node_side.mjs')], input=json.dumps(cs), capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def main(argv):
    cs = cases(argv)
    js, nd = chrome_side(cs), node_side(cs)
    bad_parse = 0
    diff = []
    for k in cs:
        a, b = js[k['name']], nd[k['name']]
        if a == b:
            continue
        # The browser's and saxes' wording for broken XML differ; both refuse the file.
        if 'err' in a and 'err' in b and "isn't valid XML" in a['err'] and "isn't valid XML" in b['err']:
            bad_parse += 1
            continue
        diff.append((k['name'], a, b))
    ok = sum(1 for k in cs if 'ok' in js[k['name']])
    print(f"{len(cs)} cases, {ok} converted in Chrome, {len(cs) - len(diff)} identical"
          f"{f' ({bad_parse} refused as invalid XML by both, wording differs)' if bad_parse else ''}, {len(diff)} differ")
    for name, a, b in diff[:20]:
        print(' -', name, '\n    chrome:', str(a)[:160], '\n    node:  ', str(b)[:160])
    return 1 if diff else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
