"""Outline text on fake-bold text (a family with no bold, set in bold, like Anton): Chrome grows the
glyphs with miter joins, so the outline must too. Compares Chrome's own fake bold with the outline code.

    python3 tools/fake-slides/fakebold_test.py   (needs Anton-Regular.ttf; ANTON_TTF=path)
"""
import base64, json
from playwright.sync_api import sync_playwright
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); EXT=os.path.join(HERE,'..','..','extension')+'/'
TTF=os.environ.get('ANTON_TTF','/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
if not os.path.exists(TTF): print('skip: no Anton-Regular.ttf (set ANTON_TTF)'); sys.exit(0)
ttf=base64.b64encode(open(TTF,'rb').read()).decode()
html=f"""<html><head><style>@font-face{{font-family:AntonT;src:url(data:font/ttf;base64,{ttf});font-weight:400}}
body{{margin:0;background:#fff}}</style></head><body><div id=x></div></body></html>"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1600,'height':700})
    pg.set_content(html)
    for f in ['geo-ops.js','fontkit.js']: pg.add_script_tag(content=open(EXT+f).read())
    pg.evaluate("document.fonts.load('400 400px AntonT')"); pg.wait_for_timeout(500)
    res=pg.evaluate("""async (ttf)=>{
      const bytes=Uint8Array.from(atob(ttf),c=>c.charCodeAt(0));
      const font=FONTKIT.create(bytes); const g=font.glyphForCodePoint('E'.codePointAt(0));
      const size=400, s=size/font.unitsPerEm, grow=(1/32)/2;
      const base=GEO.glyphToSubs(g.path.commands,[1,0,0,1,0,0]);
      const mk=(join,lim)=>{const r=GEO.offsetSubs(GEO.unionAll(base), grow*font.unitsPerEm, {join, miterLimit:lim}); return r.subs;};
      const toD=(subs)=>subs.map(sp=>{let d='';sp.nodes.forEach((n,i)=>{if(i===0)d+=`M${n.x} ${n.y}`;else{const pv=sp.nodes[i-1];d+=(pv.out||n.in)?`C${(pv.out||pv).x} ${(pv.out||pv).y} ${(n.in||n).x} ${(n.in||n).y} ${n.x} ${n.y}`:`L${n.x} ${n.y}`;}});if(sp.closed){const pv=sp.nodes[sp.nodes.length-1],n=sp.nodes[0];d+=(pv.out||n.in)?`C${(pv.out||pv).x} ${(pv.out||pv).y} ${(n.in||n).x} ${(n.in||n).y} ${n.x} ${n.y}Z`:'Z';}return d;}).join('');
      const draw=(subs,y0)=>`<path transform="translate(40 ${y0}) scale(${s} ${-s})" d="${toD(subs)}"/>`;
      // canvas: Chrome's own fake bold
      const c=document.createElement('canvas');c.width=1600;c.height=700;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,1600,700);x.fillStyle='#000';
      x.font='700 400px AntonT'; x.fillText('E',40,450);
      x.font='400 400px AntonT'; x.fillText('E',440,450);
      const img=new Image(); const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="700"><g transform="translate(800 0)">${draw(mk('round',10),450)}</g><g transform="translate(1200 0)">${draw(mk('miter',4),450)}</g></svg>`;
      img.src='data:image/svg+xml;base64,'+btoa(svg); await img.decode(); x.drawImage(img,0,0);
      const D=x.getImageData(0,0,1600,700).data; const ink=(px,py)=>D[(py*1600+px)*4]<128;
      const meas=(x0)=>{let top=-1;for(let y=0;y<700&&top<0;y++)for(let xx=x0;xx<x0+380;xx++)if(ink(xx,y)){top=y;break;}
        const left=(y)=>{for(let xx=x0;xx<x0+380;xx++)if(ink(xx,y))return xx-x0;return -1;};
        return {top, leftAt:[0,1,2,3,5,8,12].map(k=>left(top+k))};};
      return {chromeBold:meas(0), chromeRegular:meas(400), outlineRound:meas(800), outlineMiter:meas(1200), dataUrl:c.toDataURL()};
    }""", ttf)
    res.pop('dataUrl')
    print(json.dumps(res))
    b.close()
# The outline must start its top-left corner at full width on its first row, like Chrome's fake bold.
ok = res['outlineMiter']['leftAt'] == res['chromeBold']['leftAt'] and res['outlineMiter']['top'] == res['chromeBold']['top']
print(('ok   ' if ok else 'FAIL ') + 'outlined fake-bold Anton keeps square corners, like Chrome draws it')
sys.exit(0 if ok else 1)
