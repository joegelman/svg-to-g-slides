"""One ⌘Z with the caret parked in an untyped box (an empty placeholder takes
it on a single click, and hides its prompt while it has it).

The undo walk leaves that box out of every comparison, so it stops as soon as
the rest of the slide is back, even when the macro counted more steps than
Slides recorded. Compared whole, the slide never matched and every counted
step was pressed, undoing the person's earlier work (seen live, Dec 13).

    CHROME=/path/to/chrome python3 tools/fake-slides/caret_undo_test.py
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
    for f in ['shared.js', 'drag-kit.js', 'slides-bridge.js']:
        pg.add_script_tag(content=open(os.path.join(EXT, f)).read())
    objs = [RECT('a', 20000, 20000, [14, 1, 15, '#4285F4']), RECT('box', 130000, 20000, [14, 1, 15, '#FFFFFF']),
            RECT('c', 240000, 20000, [14, 1, 15, '#34A853'])]
    pg.evaluate('(o)=>{FAKE.objs=o;FAKE.hist=[];FAKE.render()}', objs)
    fill = lambda id: pg.evaluate("(id)=>{const o=FAKE.objs.find(o=>o[1]===id);const p=o[4];return p[p.indexOf(15)+1]}", id)
    setfill = "(a)=>{FAKE.snap();const o=FAKE.objs.find(o=>o[1]===a[0]);const p=o[4];p[p.indexOf(15)+1]=a[1];FAKE.render()}"
    # The person's own earlier change, then one of ours: two Slides steps,
    # counted as four (an overcount the walk must not act on).
    pg.evaluate(setfill, ['c', '#FBBC04'])
    pg.evaluate("()=>SB.beginMacro('test')")
    pg.evaluate(setfill, ['a', '#EA4335']); pg.evaluate('()=>SB.tick()')
    pg.evaluate(setfill, ['a', '#A142F4']); pg.evaluate('()=>SB.tick()')
    pg.evaluate('()=>{SB.tick();SB.tick();SB.endMacro()}')
    pg.wait_for_timeout(300)
    # The caret goes into "box": its drawing changes on the canvas only,
    # and stays changed through every redraw, as a hidden prompt does.
    pg.evaluate("""()=>{const r=FAKE.render;const mark=()=>{const g=document.getElementById('editor-box');if(g)g.querySelectorAll('path').forEach(n=>n.setAttribute('fill','#EEEEEE'))};
      FAKE.render=()=>{r();mark()};mark()}""")
    check('without the caret box it does match: ours to undo', pg.evaluate("()=>SB.canUndoMacro('box')") is True)
    pg.evaluate('()=>{FAKE.undos=0}')
    ok = pg.evaluate("async()=>await SB.undoMacro('box')"); pg.wait_for_timeout(200)
    check('one ⌘Z puts our change back', ok is True and fill('a') == '#4285F4', fill('a'))
    check('stops at two presses: the overcount is not acted on', pg.evaluate('()=>FAKE.undos') == 2, pg.evaluate('()=>FAKE.undos'))
    check('the person\'s earlier change is still there', fill('c') == '#FBBC04', fill('c'))
    check('no page errors', not errs, errs)
    b.close()
print('\n' + ('all passed' if not fails else f'{len(fails)} failed'))
sys.exit(1 if fails else 0)
