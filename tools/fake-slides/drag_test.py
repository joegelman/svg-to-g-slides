"""Drag-windows experiment: the toolbar, color panel and layers panel move out of the way,
and the controls inside them still work. Runs against tools/fake-slides/fake.html.

    CHROME=/path/to/chrome python3 tools/fake-slides/drag_test.py [screenshot-dir]
"""
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); EXT = os.path.join(HERE, '..', '..', 'extension')
OUT = sys.argv[1] if len(sys.argv) > 1 else None
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + (' :: ' + str(detail) if detail and not ok else ''))
    if not ok: fails.append(name)
RECT = lambda id, x, y, props: [3, id, 1, [1, 0, 0, 1, x, y], [8, 80000, 9, 50000, 12, [[1, 1, [0, 2, 1, 6, 5, 0], [0, 0, 80000, 0, 80000, 50000, 0, 50000], [], 0]]] + props]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    pg = b.new_page(viewport={'width': 1280, 'height': 680})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file://' + os.path.join(HERE, 'fake.html')); pg.wait_for_function('window.FAKE&&FAKE.ready')
    for f in ['shared.js', 'drag-kit.js', 'slides-bridge.js', 'rail-kit.js', 'svg-editor.js', 'geo-ops.js', 'fontkit.js', 'shape-tools.js']:
        pg.add_script_tag(content=open(os.path.join(EXT, f)).read())
    pg.evaluate('(o)=>{FAKE.objs=o;FAKE.render()}', [RECT('a', 20000, 20000, [14, 1, 15, '#4285F4', 19, '#202124', 22, 762])])
    pg.wait_for_selector('#svg2slides-shape-tools', state='attached', timeout=8000)
    sh = lambda sel: pg.locator('#svg2slides-shape-tools').locator(sel)
    shot = lambda n: OUT and pg.screenshot(path=os.path.join(OUT, n + '.png'))
    box = lambda sel: sh(sel).bounding_box()
    def drag(x, y, dx, dy, alt=False):
        if alt: pg.keyboard.down('Alt')
        pg.mouse.move(x, y); pg.mouse.down()
        for i in range(1, 9): pg.mouse.move(x + dx * i / 8, y + dy * i / 8)
        pg.mouse.up()
        if alt: pg.keyboard.up('Alt')
        pg.wait_for_timeout(120)

    pg.wait_for_timeout(600)
    if box('.rail')['height'] < 100:  # starts closed: open it from its button
        pg.evaluate("()=>SVG2S_SHAPES.command('toggleRail')"); pg.wait_for_timeout(400)
    r0 = box('.rail')
    check('toolbar is showing', r0 is not None and r0['height'] > 100, r0)
    shot('drag-0-start')
    # 1 · drag the toolbar by its handle bar (the strip above the first button)
    drag(r0['x'] + r0['width'] / 2, r0['y'] + 4, 420, 60)
    r1 = box('.rail')
    check('handle bar drags the toolbar', abs(r1['x'] - r0['x'] - 420) < 2 and abs(r1['y'] - r0['y'] - 60) < 2, (r0, r1))
    check('dragging fired no command', sh('.cpop').count() == 0 and sh('.pal').count() == 0 and sh('.panel').evaluate('n=>getComputedStyle(n).display') == 'none')
    shot('drag-1-moved')
    # 2 · buttons still work where it now sits: open the fill panel from the moved toolbar
    pg.mouse.click(230 + 40 + 80, 60 + 30 + 90); pg.wait_for_timeout(300)
    fill = sh('.btn[data-act="fill"]')
    fb = fill.bounding_box() if fill.count() else None
    if fb:
        pg.mouse.click(fb['x'] + fb['width'] / 2, fb['y'] + fb['height'] / 2); pg.wait_for_timeout(400)
    check('fill button on the moved toolbar opens the color panel', sh('.cpop').count() == 1, fb)
    c0 = box('.cpop')
    check('color panel opens next to the moved fill button', c0 and abs(c0['x'] - (fb['x'] + fb['width'] + 10)) < 3, (c0, fb))
    # 3 · drag the color panel by its title
    t = sh('.cpop .hd > span').first.bounding_box()
    drag(t['x'] + 5, t['y'] + t['height'] / 2, -300, 40)
    c1 = box('.cpop')
    check('title drags the color panel', abs(c1['x'] - c0['x'] + 300) < 2 and abs(c1['y'] - c0['y'] - 40) < 2, (c0, c1))
    check('panel still open after the drag', sh('.cpop').count() == 1)
    hex0 = sh('.cpop .hex').input_value()
    sv = box('.cpop .sv'); pg.mouse.click(sv['x'] + sv['width'] * 0.9, sv['y'] + sv['height'] * 0.1); pg.wait_for_timeout(100)
    check('spectrum still picks a color after moving', sh('.cpop .hex').input_value() != hex0)
    # dragging the spectrum moves the knob, not the panel
    c2 = box('.cpop'); drag(sv['x'] + 20, sv['y'] + 20, 60, 40)
    check('dragging inside the spectrum does not move the panel', box('.cpop') == c2)
    shot('drag-2-panel')
    # double-click the title: panel goes back to where the extension put it
    pg.mouse.dblclick(t['x'] - 300 + 5, t['y'] + 40 + t['height'] / 2); pg.wait_for_timeout(150)
    c3 = box('.cpop')
    check('double-click on the title puts the panel back', abs(c3['x'] - c0['x']) < 2 and abs(c3['y'] - c0['y']) < 2, (c0, c3))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # 4 · ⌥-drag from a button moves the toolbar and does not run the button
    r2 = box('.rail'); pb = sh('.btn[data-act="palette"]').bounding_box()
    drag(pb['x'] + pb['width'] / 2, pb['y'] + pb['height'] / 2, -200, 30, alt=True)
    r3 = box('.rail')
    check('⌥-drag from a button moves the toolbar', abs(r3['x'] - r2['x'] + 200) < 2 and abs(r3['y'] - r2['y'] - 30) < 2, (r2, r3))
    check('⌥-drag did not open the command palette', sh('.pal').count() == 0)
    # 5 · it can't be thrown off screen
    drag(r3['x'] + r3['width'] / 2, r3['y'] + 4, 3000, 3000)
    r4 = box('.rail')
    check('toolbar stays at least partly on screen', r4['x'] <= 1280 - 40 and r4['y'] <= 680 - 40, r4)
    # 6 · the toolbar keeps its spot when the extension re-places it (window resize)
    pg.set_viewport_size({'width': 1200, 'height': 660}); pg.wait_for_timeout(400)
    r5 = box('.rail')
    check('after a resize the toolbar is still on screen', r5['x'] + 40 <= 1200 and r5['y'] + 40 <= 660, r5)
    # 7 · double-click the handle bar: back to its usual spot
    pg.mouse.dblclick(r5['x'] + r5['width'] / 2, r5['y'] + 4); pg.wait_for_timeout(300)
    r6 = box('.rail')
    check('double-click on the handle bar puts the toolbar back', abs(r6['x'] - r0['x']) < 40 and r6['x'] < 400, (r0, r6))
    # 8 · layers panel drags by its header
    pg.evaluate("()=>SVG2S_SHAPES.command('layers')"); pg.wait_for_timeout(400)
    if sh('.panel').evaluate('n=>getComputedStyle(n).display') != 'none':
        l0 = box('.panel'); hd = sh('.panel .ph > span').first.bounding_box()
        drag(hd['x'] + 4, hd['y'] + hd['height'] / 2, -150, 50)
        l1 = box('.panel')
        check('layers panel drags by its header', abs(l1['x'] - l0['x'] + 150) < 2 and abs(l1['y'] - l0['y'] - 50) < 2, (l0, l1))
        shot('drag-3-layers')
    else:
        check('layers panel opens', False)
    check('no page errors', not [e for e in errs if 'svg2slides' in e or 'DK' in e or 'drag' in e.lower()], errs)
    b.close()
print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
