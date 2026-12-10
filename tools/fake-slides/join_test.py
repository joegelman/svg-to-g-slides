"""Stroke corners (prop 23: 0 miter, 1 round, 2 bevel) and ends (prop 24: 0 flat, 1 round, 2 square).
Slides draws a stroke with no 23 as round; the extension should leave every stroke it writes sharp.

    CHROME=/path/to/chrome python3 tools/fake-slides/join_test.py
"""
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); EXT = os.path.join(HERE, '..', '..', 'extension')
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + (' :: ' + str(detail) if detail and not ok else ''))
    if not ok: fails.append(name)
RECT = lambda id, x, y, props: [3, id, 1, [1, 0, 0, 1, x, y], [8, 80000, 9, 50000, 12, [[1, 1, [0, 2, 1, 6, 5, 0], [0, 0, 80000, 0, 80000, 50000, 0, 50000], [], 0]]] + props]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    pg = b.new_page(viewport={'width': 1280, 'height': 680})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.path.join(HERE, 'fake.html')); pg.wait_for_function('window.FAKE&&FAKE.ready')
    for f in ['shared.js', 'slides-bridge.js', 'rail-kit.js', 'svg-editor.js', 'geo-ops.js', 'fontkit.js', 'shape-tools.js']:
        pg.add_script_tag(content=open(os.path.join(EXT, f)).read())
    # a: stroked, no 23 (how Slides' own shapes come); b: no stroke
    pg.evaluate('(o)=>{FAKE.objs=o;FAKE.render()}', [RECT('a', 20000, 20000, [14, 1, 15, '#4285F4', 18, 1, 19, '#202124', 22, 762]),
                                                     RECT('b', 130000, 20000, [14, 1, 15, '#EA4335', 18, 0])])
    pg.wait_for_selector('#svg2slides-shape-tools', state='attached', timeout=8000)
    # a replaced shape comes back with a new id: find it by its fill
    FILL = {'a': '#4285F4', 'b': '#EA4335'}
    props = lambda id: (lambda e: dict(zip(e[4][0::2], e[4][1::2])) if e else {})(pg.evaluate("(f)=>FAKE.objs.find(o=>o[0]===3&&o[4].indexOf(f)>=0)||null", FILL[id]))
    cmd = lambda a: (pg.evaluate("(a)=>{SVG2S_SHAPES.command(a)}", a), pg.wait_for_timeout(700))
    pick = lambda x, y: (pg.mouse.click(x, y), pg.wait_for_timeout(300))
    check('bridge reads an unset join as unset', pg.evaluate("()=>SB.paintFromProps([18,1,19,'#000000',22,381]).join") is None)
    check('bridge reads 23/24', pg.evaluate("()=>{const p=SB.paintFromProps([18,1,19,'#000000',22,381,23,2,24,1]);return p.join+'/'+p.cap}") == 'bevel/round')
    out = pg.evaluate("()=>SB.applyPaint([18,0], {filled:true, fill:'#FFFFFF', strokeOn:true, stroke:'#000000', weight:762})")
    d = dict(zip(out[0::2], out[1::2]))
    check('turning a stroke on writes a miter join', d.get(18) == 1 and d.get(23) == 0, d)
    out = pg.evaluate("()=>SB.applyPaint([18,1,19,'#000000',22,381,23,1], Object.assign(SB.paintFromProps([18,1,19,'#000000',22,381,23,1]), {weight: 900}))")
    d = dict(zip(out[0::2], out[1::2]))
    check('an explicit round join survives an edit', d.get(23) == 1 and d.get(22) == 900, d)
    # corners / ends commands on a Slides-style stroked shape
    pick(230 + 40 + 80, 60 + 30 + 90)
    cmd('joinBevel')
    check('Beveled corners sets 23 = 2', props('a').get(23) == 2, props('a'))
    pick(230 + 40 + 80, 60 + 30 + 90); cmd('joinMiter')
    check('Sharp corners sets 23 = 0', props('a').get(23) == 0, props('a'))
    pick(230 + 40 + 80, 60 + 30 + 90); cmd('capRound')
    check('Round ends sets 24 = 1, corners kept', props('a').get(24) == 1 and props('a').get(23) == 0, props('a'))
    check('stroke color and weight untouched', props('a').get(19) == '#202124' and props('a').get(22) == 762, props('a'))
    # a shape with no stroke: the command says so and changes nothing
    pg.mouse.click(10, 10); pg.wait_for_timeout(200)
    bb = pg.evaluate("()=>{const g=SB.elementFor('b');const r=g&&g.getBoundingClientRect();return r?[r.left+r.width/2,r.top+r.height/2]:null}")
    if bb:
        pick(*bb); before = props('b'); cmd('joinRound')
        check('no stroke: nothing changes', props('b') == before, (before, props('b')))
    check('no page errors', not errs, errs)
    b.close()
print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
