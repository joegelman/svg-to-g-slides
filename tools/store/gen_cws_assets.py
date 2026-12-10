"""Chrome Web Store screenshots (1280x800), marquee (1400x560) and small promo (440x280) for 1.4.x.
Inputs: renders from tools/fake-slides/shots14.py in /home/claude/store14 (S) and Overpass woff2 files (F).
Run: python3 tools/fake-slides/shots14.py /home/claude/store14 && python3 tools/store/gen_cws_assets.py
The panels are the real extension UI; the slide behind them is the stand-in page, not Google Slides."""
import base64, asyncio, pathlib
from playwright.async_api import async_playwright
F='/home/claude/figassets/package/files/'
ff=lambda w: f"@font-face{{font-family:Overpass;src:url(data:font/woff2;base64,{base64.b64encode(open(F+f'overpass-latin-{w}-normal.woff2','rb').read()).decode()}) format('woff2');font-weight:{w}}}"
FONTS=ff(400)+ff(700)+ff(800)
S='/home/claude/store14/'
img=lambda n: 'data:image/png;base64,'+base64.b64encode(open(S+n,'rb').read()).decode()
MARK=open('/home/claude/wt-main/cloud/static/favicon.svg').read()
BASE=f"""<style>{FONTS}*{{box-sizing:border-box;margin:0}}body{{font-family:Overpass,Verdana,sans-serif;color:#1c1e22}}
.k{{font:800 15px Overpass;letter-spacing:.14em;text-transform:uppercase;color:#0066FF}}
.mark svg{{width:100%;height:100%;display:block}}</style>"""
SHOTS=[
 ('1-import','14-icons.png','Drag in an SVG. Get native Slides shapes.','Logos, icons and illustrations land as editable Google Slides&trade; shapes, not pictures. Outline icon sets included.'),
 ('2-colour','14-colour.png','A real colour picker, on the slide.','Spectrum, opacity, eyedropper, hex and the colours already on your slide, for fills, strokes and text.'),
 ('3-replace','14-replace.png','Change one colour everywhere.','Fills, strokes, gradient stops and text, inside groups too. One switch runs it across every slide.'),
 ('4-gradient','14-gradient.png','Linear and radial gradients.','Add stops on a bar and set the angle with a dial. SVG gradients import as real Slides gradients.'),
 ('5-mask','14-mask-adjust.png','Mask any image with any shape.','The shape stays on top as an outline. Double-click to move or resize the picture under it.'),
]
def shot_html(src,h,sub):
    return f"""<html><head>{BASE}<style>body{{width:1280px;height:800px;background:#fff8d6;position:relative;overflow:hidden}}
.top{{position:absolute;left:64px;top:38px;right:64px;display:flex;justify-content:space-between;align-items:flex-start}}
h1{{font:800 42px/1.08 Overpass;letter-spacing:-.5px;max-width:860px}} p{{font:400 18px/1.45 Verdana,sans-serif;color:#44474b;margin-top:8px;max-width:880px}}
.brand{{display:flex;gap:10px;align-items:center;font:700 19px Overpass;white-space:nowrap}} .mark{{width:34px;height:34px}}
.frame{{position:absolute;left:50%;transform:translateX(-50%);width:948px;top:200px;border-radius:16px;overflow:hidden;box-shadow:0 18px 50px rgba(28,30,34,.18);background:#f1f3f4}}
.frame img{{width:100%;display:block}}</style></head><body>
<div class="top"><div><h1>{h}</h1><p>{sub}</p></div><div class="brand"><span class="mark">{MARK}</span>SVG to Slides</div></div>
<div class="frame"><img src="{img(src)}"></div></body></html>"""
MARQ=f"""<html><head>{BASE}<style>body{{width:1400px;height:560px;background:#FFC700;position:relative;overflow:hidden}}
.l{{position:absolute;left:72px;top:70px;width:560px}} h1{{font:800 58px/1.02 Overpass;letter-spacing:-1px}}
p{{font:400 21px/1.45 Verdana,sans-serif;margin-top:18px;color:#2b2b2b}} .brand{{position:absolute;left:72px;bottom:56px;display:flex;gap:12px;align-items:center;font:800 24px Overpass;background:#fff;border-radius:999px;padding:8px 20px 8px 10px}} .mark{{width:46px;height:46px}}
.s{{position:absolute;border-radius:14px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.25);background:#fff}} .s img{{display:block;width:100%}}
.a{{left:690px;top:60px;width:640px}} .b{{left:880px;top:300px;width:470px}}</style></head><body>
<div class="l"><h1>SVGs in Google Slides&trade;, as shapes you can edit.</h1><p>Drag in logos and icons. Recolour, combine, mask and draw, right on the slide. Free.</p></div>
<div class="brand"><span class="mark">{MARK}</span>SVG to Slides</div>
<div class="s a"><img src="{img('14-colour.png')}"></div><div class="s b"><img src="{img('14-mask-adjust.png')}"></div></body></html>"""
SMALL=f"""<html><head>{BASE}<style>body{{width:440px;height:280px;background:#FFC700;position:relative;overflow:hidden}}
h1{{position:absolute;left:28px;top:30px;width:200px;font:800 27px/1.08 Overpass;letter-spacing:-.5px}}
.brand{{position:absolute;left:28px;bottom:24px;display:flex;gap:8px;align-items:center;font:800 15px Overpass;background:#fff;border-radius:999px;padding:5px 14px 5px 6px}} .mark{{width:28px;height:28px}}
.s{{position:absolute;left:240px;top:44px;width:300px;border-radius:10px;overflow:hidden;box-shadow:0 12px 30px rgba(0,0,0,.25)}} .s img{{display:block;width:100%}}</style></head><body>
<h1>Editable SVGs in Google Slides&trade;</h1><div class="s"><img src="{img('14-icons.png')}"></div>
<div class="brand"><span class="mark">{MARK}</span>SVG to Slides</div></body></html>"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        async def render(html,w,h,name):
            pg=await b.new_page(viewport={'width':w,'height':h}); await pg.set_content(html); await pg.wait_for_timeout(300)
            await pg.screenshot(path=name); await pg.close()
        for n,src,h,sub in SHOTS: await render(shot_html(src,h,sub),1280,800,f'screenshot-{n}.png')
        await render(MARQ,1400,560,'marquee-1400x560.png'); await render(SMALL,440,280,'small-promo-440x280.png')
        await b.close()
asyncio.run(main())
