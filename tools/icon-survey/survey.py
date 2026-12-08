"""Fidelity survey: sample icons from every redistributable Iconify set, convert each with the
1.4 extension converter, render source and result, and compare silhouettes (alpha IoU after
cropping to the ink). Writes survey.json. Colour is not compared."""
import json, glob, random, base64, io, os, sys, time
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

PER = int(os.environ.get('PER', 30))
MIME = 'application/x-vnd.google-docs-drawings-object+wrapped'
CONV = open('conv/svg-convert.js').read(); GEO = open('conv/geo-ops.js').read()
coll = json.load(open('package/collections.json'))
JS = """(svgs)=>svgs.map(t=>{const t0=performance.now();try{
 const r=JSON.parse(JSON.parse(SVG2S_CONVERT.buildClipBundleAt([new TextEncoder().encode(t)],480,270,192,108,{})['%s']).data).resolved;
 const out=[];let X=[],Y=[];
 for(const e of r){ if(!e||e[0]!==3) continue; const x=e[3][4],y=e[3][5],k=e[3][0],pr=e[4];const d={};for(let i=0;i<pr.length;i+=2)d[pr[i]]=pr[i+1];
  const g=d[12]; if(!g) continue; const meta=g[0][2], co=g[0][3].map(v=>v*k); let i=0,s='';
  for(let m=0;m<meta.length;m+=2){const op=meta[m],n=meta[m+1],c=co.slice(i,i+n);i+=n;
   if(op===0)s+='M'+(c[0]+x)+' '+(c[1]+y);
   else if(op===1){for(let q=0;q<n;q+=2)s+='L'+(c[q]+x)+' '+(c[q+1]+y)}
   else if(op===3){for(let q=0;q<n;q+=6){s+='C';for(let j=0;j<6;j++)s+=(c[q+j]+(j%%2?y:x))+' '}}
   else if(op===5)s+='Z';}
  for(let q=0;q<co.length;q+=2){X.push(co[q]+x);Y.push(co[q+1]+y)} out.push(s)}
 return {paths:out,box:X.length?[Math.min(...X),Math.min(...Y),Math.max(...X)-Math.min(...X)||1,Math.max(...Y)-Math.min(...Y)||1]:null,ms:performance.now()-t0}
}catch(e){return {err:String(e).slice(0,120),ms:performance.now()-t0}}})""" % MIME

def svg_of(setd, name):
    ic = setd['icons'][name]
    w = ic.get('width', setd.get('width', 16)); h = ic.get('height', setd.get('height', 16))
    l = ic.get('left', setd.get('left', 0)); t = ic.get('top', setd.get('top', 0))
    body = ic['body'].replace('currentColor', '#000')
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w*8}" height="{h*8}" viewBox="{l} {t} {w} {h}">{body}</svg>'

def tight(im):
    a = im.split()[-1].point(lambda v: 255 if v > int(os.environ.get('ATH',100)) else 0)
    bb = a.getbbox()
    return a.crop(bb).resize((96, 96)) if bb else None

C = 128; G = 140
res = {}
sets = [s.strip() for s in open('sets.txt') if s.strip()]
only = sys.argv[1:]
if only: sets = [s for s in sets if s in only]
random.seed(7)
with sync_playwright() as p:
    b = p.chromium.launch()
    cv = b.new_page(); cv.set_content('<html></html>'); cv.add_script_tag(content=CONV); cv.add_script_tag(content=GEO)
    pg = b.new_page(viewport={'width': 2 * G, 'height': PER * G})
    for si, s in enumerate(sets):
        f = f'sets/{s}/package/icons.json'
        if not os.path.exists(f): continue
        d = json.load(open(f)); names = sorted(d['icons'])
        pick = random.sample(names, min(PER, len(names)))
        svgs = [svg_of(d, n) for n in pick]
        out = cv.evaluate(JS, svgs)
        cells = []
        for i, (src, o) in enumerate(zip(svgs, out)):
            top = i * G + 6
            cells.append(f'<img style="position:absolute;left:6px;top:{top}px;width:{C}px;height:{C}px;object-fit:contain" src="data:image/svg+xml;base64,{base64.b64encode(src.encode()).decode()}">')
            if o.get('box'):
                bx = o['box']
                cells.append(f'<svg style="position:absolute;left:{G+6}px;top:{top}px" width="{C}" height="{C}" viewBox="{bx[0]} {bx[1]} {bx[2]} {bx[3]}" preserveAspectRatio="xMidYMid meet">' + ''.join(f'<path d="{q}" fill="#000" fill-rule="evenodd"/>' for q in o['paths']) + '</svg>')
        pg.set_content('<html><body style="margin:0;background:transparent">' + ''.join(cells) + '</body></html>', wait_until='load')
        pg.wait_for_timeout(150)
        im = Image.open(io.BytesIO(pg.screenshot(omit_background=True, full_page=True))).convert('RGBA')
        rows = []
        for i, (n, o) in enumerate(zip(pick, out)):
            if 'err' in o: rows.append((n, -1.0, o['ms'], o['err'])); continue
            if not o.get('box'): rows.append((n, 0.0, o['ms'], 'no shapes')); continue
            a = tight(im.crop((0, i * G, G, (i + 1) * G))); c = tight(im.crop((G, i * G, 2 * G, (i + 1) * G)))
            if a is None or c is None: rows.append((n, 0.0, o['ms'], 'blank')); continue
            inter = ImageChops.multiply(a, c).histogram()[255]; uni = ImageChops.lighter(a, c).histogram()[255]
            rows.append((n, inter / max(uni, 1), o['ms'], ''))
        ious = [r[1] for r in rows]
        res[s] = {'name': coll[s]['name'], 'license': coll[s]['license']['spdx'], 'total': coll[s]['total'],
                  'palette': coll[s].get('palette', False), 'category': coll[s].get('category'),
                  'n': len(rows), 'ok': sum(1 for v in ious if v >= 0.8), 'fail': sum(1 for v in ious if v <= 0),
                  'mean': sum(max(v, 0) for v in ious) / len(ious), 'ms': sum(r[2] for r in rows) / len(rows),
                  'worst': sorted(rows, key=lambda r: r[1])[:3]}
        r = res[s]
        print(f"{si+1:3}/{len(sets)} {s:28} {r['ok']:2}/{r['n']} ok  mean {r['mean']:.2f}  fail {r['fail']}  {r['ms']:.0f}ms", flush=True)
    b.close()
json.dump(res, open('survey.json' if not only else 'survey-part.json', 'w'), indent=1)
