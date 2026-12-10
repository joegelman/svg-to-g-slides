"""Build the icon library database (SQLite + FTS5) from the Iconify set packages pinned in sets.lock.json.

    python3 tools/icons/build_db.py --out cloud/data/icons.db [--cache DIR]

Downloads each pinned @iconify-json/<prefix> tarball from the npm registry (checked against its
sha512), or reuses it from --cache. Runs during the Docker build, so the database is never committed.

Kept out: sets whose license is not on ALLOWED, icons Iconify marks hidden, animated icons (the
static frame is empty or partial), and icons listed in qc-exclude.json (masked or clipped icons whose
converted silhouette differs from the source; see tools/icon-survey).
"""
import argparse, base64, hashlib, io, json, os, re, sqlite3, sys, tarfile, time, urllib.request, zlib
from pathlib import Path

HERE = Path(__file__).parent
ALLOWED = {
    'MIT', 'Apache-2.0', 'ISC', 'CC0-1.0', 'Unlicense', 'BSD-3-Clause', 'OFL-1.1', 'MPL-2.0',
    'CC-BY-3.0', 'CC-BY-4.0',
}
ATTRIBUTION = {'CC-BY-3.0', 'CC-BY-4.0'}
EXCLUDE_SETS = {'svg-spinners', 'line-md'}  # animated sets
# Sets shown first and given their own indexable icon pages. Order = rank.
FEATURED = [
    'lucide', 'material-symbols', 'tabler', 'ph', 'mdi', 'fluent', 'heroicons', 'bi', 'ri', 'carbon',
    'mingcute', 'solar', 'hugeicons', 'iconoir', 'simple-icons', 'logos', 'twemoji', 'noto',
    'fluent-emoji-flat', 'streamline', 'game-icons', 'circle-flags', 'flag', 'devicon',
]
BRAND_CATS = {'Logos'}
# Bodies are served inline on svgslid.es, so anything that could run script or load a remote file is dropped.
UNSAFE = re.compile(r'<script|<foreignObject|javascript:|\son[a-z]+\s*=|(?:xlink:)?href\s*=\s*["\']?(?:https?:|//)', re.I)
STYLE_WORDS = {
    'outline': 'outline', 'outlined': 'outline', 'line': 'outline', 'linear': 'outline', 'stroke': 'outline', 'thin': 'outline', 'light': 'outline', 'regular': 'outline',
    'fill': 'solid', 'filled': 'solid', 'solid': 'solid', 'bold': 'solid', 'glyph': 'solid',
    'duotone': 'duotone', 'twotone': 'duotone', 'duo': 'duotone', 'bulk': 'duotone',
}


def fetch(entry, cache):
    p = Path(cache) / f"iconify-json-{entry['prefix']}-{entry['version']}.tgz"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(4):
            try:
                data = urllib.request.urlopen(entry['url'], timeout=120).read(); break
            except Exception:
                if attempt == 3: raise
                time.sleep(2 * (attempt + 1))
        p.write_bytes(data)
    data = p.read_bytes()
    algo, want = entry['integrity'].split('-', 1)
    if base64.b64encode(hashlib.new(algo, data).digest()).decode() != want:
        p.unlink(); raise SystemExit(f"integrity mismatch for {entry['prefix']}")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as tf:
        for name in ('icons.json', 'info.json', 'metadata.json'):
            try: files[name] = json.load(tf.extractfile('package/' + name))
            except KeyError: files[name] = {}
    return files


def words(name):
    return ' '.join(w for w in re.split(r'[^a-z0-9]+', name.lower()) if w)


def style_of(name, body, palette):
    if palette: return 'color'
    for w in reversed(re.split(r'[^a-z0-9]+', name.lower())):
        if w in STYLE_WORDS: return STYLE_WORDS[w]
    if 'opacity' in body: return 'duotone'
    if 'stroke' in body and 'fill="none"' in body: return 'outline'
    return 'solid'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='cloud/data/icons.db')
    ap.add_argument('--cache', default=os.environ.get('ICON_CACHE', str(HERE / '.cache')))
    a = ap.parse_args()
    lock = json.load(open(HERE / 'sets.lock.json'))
    qc_out = set(json.load(open(HERE / 'qc-exclude.json'))) if (HERE / 'qc-exclude.json').exists() else set()
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists(): out.unlink()
    db = sqlite3.connect(out)
    db.executescript('''
      PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA page_size=8192;
      CREATE TABLE sets(prefix TEXT PRIMARY KEY, name TEXT, total INT, author TEXT, author_url TEXT,
        license TEXT, license_title TEXT, license_url TEXT, attribution INT, category TEXT, palette INT,
        brand INT, featured INT, rank INT, height INT, samples TEXT, version TEXT);
      CREATE TABLE icons(id INTEGER PRIMARY KEY, prefix TEXT, name TEXT, w REAL, h REAL, l REAL, t REAL,
        body BLOB, style TEXT, kind TEXT, cats TEXT, aliases TEXT, ord INT);
      CREATE VIRTUAL TABLE icons_fts USING fts5(name, extra, content='', tokenize='porter unicode61');
    ''')
    n_icons = 0; skipped = {'hidden': 0, 'animated': 0, 'qc': 0, 'unsafe': 0}
    for e in lock:
        pfx = e['prefix']
        if pfx in EXCLUDE_SETS: continue
        f = fetch(e, a.cache); info = f['info.json']; ic = f['icons.json']; meta = f['metadata.json']
        lic = info.get('license', {})
        if lic.get('spdx') not in ALLOWED or info.get('hidden'): continue
        palette = bool(info.get('palette')); cat = info.get('category') or ''
        brand_set = cat in BRAND_CATS
        rank = FEATURED.index(pfx) if pfx in FEATURED else len(FEATURED) + 1
        dw, dh = ic.get('width', 16), ic.get('height', 16)
        cats = {}
        for c, names in (meta.get('categories') or {}).items():
            for n in names: cats.setdefault(n, []).append(c)
        al = {}
        for n, v in (ic.get('aliases') or {}).items():
            if isinstance(v, dict) and v.get('parent'): al.setdefault(v['parent'], []).append(n)
        rows = []; fts = []
        for n, v in ic['icons'].items():
            if v.get('hidden'): skipped['hidden'] += 1; continue
            body = v['body']
            if '<animate' in body: skipped['animated'] += 1; continue
            if f'{pfx}:{n}' in qc_out: skipped['qc'] += 1; continue
            if UNSAFE.search(body): skipped['unsafe'] += 1; continue
            c = cats.get(n, [])
            kind = 'brand' if brand_set or any('brand' in x.lower() or 'logo' in x.lower() for x in c) else \
                   'emoji' if cat == 'Emoji' else 'flag' if cat == 'Flags' else 'icon'
            n_icons += 1; iid = n_icons
            rows.append((iid, pfx, n, v.get('width', dw), v.get('height', dh), v.get('left', ic.get('left', 0)),
                         v.get('top', ic.get('top', 0)), zlib.compress(body.encode(), 9), style_of(n, body, palette),
                         kind, '|'.join(c), '|'.join(al.get(n, [])), rank * 10_000_000 + iid))
            fts.append((iid, words(n), ' '.join([words(x) for x in al.get(n, [])] + [words(x) for x in c] + [info.get('name', pfx).lower(), pfx.replace('-', ' ')])))
        db.executemany('INSERT INTO icons VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)', rows)
        db.executemany('INSERT INTO icons_fts(rowid, name, extra) VALUES (?,?,?)', fts)
        auth = info.get('author', {})
        db.execute('INSERT INTO sets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (
            pfx, info.get('name', pfx), len(rows), auth.get('name', ''), auth.get('url', ''), lic.get('spdx'),
            lic.get('title', lic.get('spdx')), lic.get('url', ''), int(lic.get('spdx') in ATTRIBUTION), cat,
            int(palette), int(brand_set), int(pfx in FEATURED), rank, info.get('height') or 0,
            '|'.join(info.get('samples', [])), e['version']))
        print(f'{pfx:28} {len(rows):6}', file=sys.stderr)
    db.executescript('''
      CREATE UNIQUE INDEX icons_key ON icons(prefix, name);
      CREATE INDEX icons_set ON icons(prefix, id);
      CREATE INDEX icons_ord ON icons(ord);
      CREATE INDEX icons_name ON icons(name);
      INSERT INTO icons_fts(icons_fts) VALUES('optimize');
    ''')
    db.commit()
    db.execute('VACUUM'); db.close()
    print(f'{n_icons} icons, skipped {skipped}, {out.stat().st_size/1e6:.0f} MB', file=sys.stderr)


if __name__ == '__main__':
    main()
