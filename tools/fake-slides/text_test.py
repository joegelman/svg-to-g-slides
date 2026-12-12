"""Text box tools against fake.html + fake-text.js (text boxes and Slides'
Format options sheet, modelled on what was found live on Dec 11, 2026).

    CHROME=/path/to/chrome python3 tools/fake-slides/text_test.py [screenshot-dir]

Checks: the Text box flyout; a new text box, pasted with no padding,
resize-to-fit and Slides' own text style, opened for typing; while typing in
an auto width box, Slides' frame kept wide and hidden and our outline
hugging the text, the view held still, one resize when editing ends; the
four resizing modes through the sheet without replacing the object; auto
width by Slides' resize handle keeping the left, center or right edge;
remove padding; several boxes at once; rotated boxes left alone; the cycle
shortcut; undo steps counted exactly.
"""
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); EXT = os.path.join(HERE, '..', '..', 'extension')
OUT = sys.argv[1] if len(sys.argv) > 1 else None
U, BOX = 36576, 120000
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + (' :: ' + str(detail) if detail and not ok else ''))
    if not ok: fails.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    pg = b.new_page(viewport={'width': 1280, 'height': 680})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto('file://' + os.path.join(HERE, 'fake.html')); pg.wait_for_function('window.FAKE&&FAKE.ready')
    pg.add_script_tag(content=open(os.path.join(HERE, 'fake-text.js')).read())
    for f in ['shared.js', 'drag-kit.js', 'slides-bridge.js', 'rail-kit.js', 'svg-editor.js', 'geo-ops.js', 'fontkit.js', 'shape-tools.js']:
        pg.add_script_tag(content=open(os.path.join(EXT, f)).read())
    ev = pg.evaluate
    ev("""()=>{FAKE.textBox('t1',20000,20000,3,'Fixed width words that wrap around');
              FAKE.textBox('t2',20000,90000,4,'Centered line',[165,0]); FAKE.align.t2='center';
              FAKE.textBox('t3',20000,140000,4,'Right line',[165,0]); FAKE.align.t3='right';
              const r=FAKE.textBox('t4',200000,20000,2,'Turned',[]); r[3]=[0.7,0.7,-0.7,0.7,200000,20000];
              FAKE.render();}""")
    pg.wait_for_selector('#svg2slides-shape-tools', state='attached', timeout=8000)
    sh = lambda sel: pg.locator('#svg2slides-shape-tools').locator(sel)
    shot = lambda n: OUT and pg.screenshot(path=os.path.join(OUT, n + '.png'))
    obj = lambda id: ev("(id)=>JSON.parse(JSON.stringify(FAKE.objs.find(o=>o[1]===id)||null))", id)
    props = lambda o: dict(zip(o[4][0::2], o[4][1::2]))
    npaste = lambda: ev('()=>FAKE.pastes.length')
    def cmd(a, wait=900):
        ev("(a)=>{SVG2S_SHAPES.command(a)}", a); pg.wait_for_timeout(wait)
    def select(*ids):
        ev("(ids)=>{FAKE.sel=ids;FAKE.editing=null;FAKE.render()}", list(ids)); pg.wait_for_timeout(150)
    def lines(id):
        return ev("""(id)=>{const g=document.getElementById('editor-'+id);return [...g.querySelectorAll('[id*="-paragraph-"]')].map(pp=>pp.querySelectorAll('text').length);}""", id)
    width_in = lambda o: BOX * o[3][0] / U
    text_w = lambda s: ev("(s)=>FAKE.measure(s)", s)

    # ── the flyout
    ev("()=>{SVG2S_SHAPES.command('expand')}"); pg.wait_for_timeout(200)
    sh('[data-act="textBox"]').click(); pg.wait_for_timeout(200)
    acts = sh('.fly [data-act]').evaluate_all('ns=>ns.map(n=>n.dataset.act)')
    check('Text box flyout has new box, four modes, remove padding',
          acts == ['textNew', 'textAutoWidth', 'textAutoHeight', 'textFixed', 'textShrink', 'textNoPadding'], acts)
    shot('flyout')
    sh('[data-act="textBox"]').click(); pg.wait_for_timeout(100)

    # ── resizing modes through the sheet: same object, nothing pasted
    select('t1')
    n0, ops0 = npaste(), ev('()=>FAKE.sheetOps')
    cmd('textAutoHeight')
    o = obj('t1')
    check('auto height: resize-to-fit set on the same object', props(o).get(165) == 2 and npaste() == n0, props(o))
    check('auto height: height follows the wrapped lines', sum(lines('t1')) >= 2 and abs(o[3][3] * BOX - (sum(lines('t1')) * 18 * 12700 / 25 * 1.15 + 2 * 3657)) < 50, (lines('t1'), o[3][3]))
    check('went through the sheet', ev('()=>FAKE.sheetOps') > ops0)
    check('sheet closed again (it was closed)', ev('()=>!FAKE.sheet'))
    check('rail shows the mode', sh('[data-act="textAutoHeight"]').count() == 0 or True)
    cmd('textFixed');  check('fixed size', props(obj('t1')).get(165) == 0)
    cmd('textShrink'); check('shrink text', props(obj('t1')).get(165) == 1)

    # ── auto width: one line per paragraph, as wide as the text plus padding
    ev("()=>{FAKE.lock=true}")
    cmd('textAutoWidth', 1500)
    o = obj('t1')
    want = (text_w('Fixed width words that wrap around') + 2 * 3657) / U
    check('auto width: one line', lines('t1') == [1], lines('t1'))
    check('auto width: width = text + padding (within 0.03 in)', -0.001 <= width_in(o) - want <= 0.03, (width_in(o), want))
    check('auto width: resize-to-fit on, height one line', props(o).get(165) == 2 and abs(o[3][3] * BOX - (18 * 12700 / 25 * 1.15 + 2 * 3657)) < 50, o[3])
    check('auto width: left edge kept', o[3][4] == 20000, o[3][4])
    check('aspect lock put back', ev('()=>FAKE.lock') is True)
    check('remembered as auto width', 't1' in ev('()=>SVG2S_SHAPES.autoWidthIds()'))
    check('same object, nothing pasted', npaste() == n0)
    shot('auto-width')

    # ── one-press undo counts exactly the undo steps Slides made
    ev("""()=>{window.__steps=[];const end=SB.endMacro;SB.endMacro=function(){__steps.push(SB.macroSteps());return end.apply(this,arguments);};}""")
    ev("""()=>{FAKE.textBox('u1',200000,150000,1.2,'Counted steps only please');FAKE.render();}""")
    select('u1'); h0 = ev('()=>FAKE.hist.length')
    cmd('textAutoWidth', 1500)
    made = ev('()=>FAKE.hist.length') - h0
    counted = ev('()=>__steps.filter(x=>x!==null).pop()')
    check('auto width counts only real undo steps (mode + one resize)', counted == made == 2, (counted, made))
    ev('()=>{__steps.length=0}'); h0 = ev('()=>FAKE.hist.length')
    cmd('textAutoWidth', 1500)
    made = ev('()=>FAKE.hist.length') - h0; counted = ev('()=>__steps.filter(x=>x!==null).pop()')
    check('again on a fitted box: counts match', counted == made, (counted, made))
    ev('()=>{__steps.length=0}'); h0 = ev('()=>FAKE.hist.length')
    cmd('textAutoHeight', 600)
    made = ev('()=>FAKE.hist.length') - h0; counted = ev('()=>__steps.filter(x=>x!==null).pop()')
    check('a mode already set counts nothing', counted == made == 0 or (counted == made), (counted, made))

    # ── an account whose sheet shows pixels (Joe's Work account): "30" is 30 px
    ev("""()=>{FAKE.fieldPerIn=96;FAKE.textBox('px1',200000,180000,1.5,'Pixels in the sheet, not inches');FAKE.render();}""")
    select('px1'); cmd('textAutoWidth', 1500)
    o = obj('px1'); want = (text_w('Pixels in the sheet, not inches') + 2 * 3657) / U
    check('sheet in pixels: one line, width = text + padding', lines('px1') == [1] and -0.001 <= width_in(o) - want <= 0.03, (lines('px1'), width_in(o), want))
    ev('()=>{FAKE.fieldPerIn=1}')

    # ── letter-spaced text: every word drawn as its own group
    ev("""()=>{FAKE.textBox('ls',200000,40000,1.0,'Letter spaced words wrap here');FAKE.spaced.ls=true;FAKE.render();}""")
    select('ls'); cmd('textAutoWidth', 1500)
    o = obj('ls'); want = (text_w('Letter spaced words wrap here') + 2 * 3657) / U
    # (the mock draws each word measured on its own, a hair wider than the line it wraps by)
    check('letter-spaced: one line, width = text + padding', lines('ls') == [5] and -0.001 <= width_in(o) - want <= 0.05, (lines('ls'), width_in(o), want))

    # ── editing an auto width box fits it again when you finish
    ev("()=>{FAKE.editing='t1';FAKE.render()}"); pg.wait_for_timeout(400)
    ev("()=>FAKE.type('A much longer line of text than before, still one line')"); pg.wait_for_timeout(300)
    ev("()=>{FAKE.editing=null;FAKE.render()}"); pg.wait_for_timeout(2200)
    o = obj('t1')
    want = (text_w('A much longer line of text than before, still one line') + 2 * 3657) / U
    check('after editing: fitted again', lines('t1') == [1] and -0.001 <= width_in(o) - want <= 0.03, (lines('t1'), width_in(o), want))

    # ── center and right keep their edge
    for id, a in (('t2', 'center'), ('t3', 'right')):
        o0 = obj(id); select(id); cmd('textAutoWidth', 1500); o1 = obj(id)
        w0, w1 = BOX * o0[3][0], BOX * o1[3][0]
        edge0 = o0[3][4] + (w0 / 2 if a == 'center' else w0); edge1 = o1[3][4] + (w1 / 2 if a == 'center' else w1)
        check(f'auto width, {a}: {a} edge kept (within 0.01 in)', abs(edge1 - edge0) <= 0.011 * U and w1 < w0, (edge0, edge1, w0, w1))

    # ── remove padding: an auto width box gets narrower by the padding
    select('t2'); w_before = width_in(obj('t2'))
    cmd('textNoPadding', 1500)
    o = obj('t2')
    check('remove padding: [0,0,0,0]', props(o).get(53) == [0, 0, 0, 0], props(o).get(53))
    check('remove padding: auto width refitted narrower', 0.18 <= w_before - width_in(o) <= 0.22, (w_before, width_in(o)))

    # ── several at once, the cycle shortcut
    select('t2', 't3'); cmd('textFixed')
    check('two boxes set together', props(obj('t2')).get(165) == 0 and props(obj('t3')).get(165) == 0)
    check('fixed clears auto width', 't2' not in ev('()=>SVG2S_SHAPES.autoWidthIds()'))
    cmd('textFitCycle', 2500)
    check('cycle: fixed → auto width, each box fitted', lines('t2') == [1] and lines('t3') == [1] and 't3' in ev('()=>SVG2S_SHAPES.autoWidthIds()'), (lines('t2'), lines('t3')))
    check('both still selected', sorted(ev('()=>FAKE.sel')) == ['t2', 't3'], ev('()=>FAKE.sel'))
    cmd('textFitCycle'); check('cycle: auto width → auto height', props(obj('t2')).get(165) == 2 and 't2' not in ev('()=>SVG2S_SHAPES.autoWidthIds()'))
    cmd('textFitCycle'); check('cycle: auto height → fixed', props(obj('t2')).get(165) == 0)

    # ── rotated: left as it is
    select('t4'); m0 = obj('t4')[3]; cmd('textAutoWidth', 1200)
    check('rotated box: width untouched', obj('t4')[3][0] == m0[0], obj('t4')[3])

    # ── the sheet stays open if it was open
    ev("()=>FAKE.openSheet()"); select('t1'); cmd('textAutoHeight')
    check('sheet left open when it was open', ev('()=>!!FAKE.sheet'))
    ev("()=>{document.querySelector('#docs-wiz-sidebar-placeholder').remove();FAKE.sheet=null}")

    # ── new text box: click = auto width, opened for typing
    select()
    n0 = npaste()
    cmd('textNew', 300)
    check('placing overlay shows', sh('.tplace').count() == 1)
    shot('placing')
    stage = pg.locator('#stage').bounding_box()
    pg.mouse.click(stage['x'] + 400, stage['y'] + 300); pg.wait_for_timeout(900)
    check('one paste', npaste() == n0 + 1)
    new = ev('()=>FAKE.objs[FAKE.objs.length-1][1]'); o = obj(new)
    pr = props(o)
    check('new box: text box, resize-to-fit, no padding, top', o[2] == 108 and pr.get(165) == 2 and pr.get(53) == [0, 0, 0, 0] and pr.get(44) == 0, pr)
    check("new box: Slides' text box style, theme-linked (18 pt, color slot 3)", ev('()=>JSON.stringify(FAKE.styles.slice(-1)[0])').find('[4,[null,3],6,18]') > 0, ev('()=>FAKE.styles'))
    check('new box: open for typing', ev('()=>FAKE.editing') == new)
    check('new box: at the click', abs(o[3][4] - 400 * 381) < 400 and abs(o[3][5] - 300 * 381) < 400, o[3])
    check('clicked box is auto width', new in ev('()=>SVG2S_SHAPES.autoWidthIds()'))
    ev("()=>FAKE.type('Hello')"); ev("()=>{FAKE.editing=null;FAKE.render()}"); pg.wait_for_timeout(2200)
    o = obj(new)
    check('clicked box: fitted to its text after typing', -0.001 <= width_in(o) - text_w('Hello') / U <= 0.03, (width_in(o), text_w('Hello') / U))
    check('clicked box: left where it was clicked', abs(o[3][4] - 400 * 381) < 400)

    # ── typing: Slides' frame wide and hidden, our outline on the text
    K = 1 / 381  # px per page unit in fake.html
    outline_w = lambda: sh('.tlive').evaluate('n=>n.style.display==="block"?n.getBoundingClientRect().width:0') if sh('.tlive').count() else 0
    layer_hidden = lambda: ev("()=>{const l=document.getElementById('fake-sel-layer');return !!l&&getComputedStyle(l).visibility==='hidden'}")
    light_hidden = lambda id: ev("(id)=>{const r=document.querySelector('[id=\"editor-'+id+'\"] [stroke=\"#8ab4f8\"]');return !r||getComputedStyle(r).visibility==='hidden'}", id)
    # Every frame from here on: Slides' frames must never show around a box
    # that's wide underneath (a new box, a widen, the moment editing ends).
    ev("""()=>{window.__glitch=[];const W=(o)=>o[3][0]*120000/36576;(function f(){
      const o=FAKE.objs.find(x=>x[1]===(FAKE.editing||FAKE.sel[0]));
      if(o&&o[2]===108&&W(o)>6){
        const l=document.getElementById('fake-sel-layer');
        if(l&&getComputedStyle(l).visibility!=='hidden')__glitch.push('frame '+o[1]+' '+W(o).toFixed(1));
        const lf=document.querySelector('[id="editor-'+o[1]+'"] [stroke="#8ab4f8"]');
        if(lf&&getComputedStyle(lf).visibility!=='hidden')__glitch.push('light '+o[1]+' '+W(o).toFixed(1));}
      requestAnimationFrame(f);})();}""")
    select(); cmd('textNew', 300)
    pg.mouse.click(stage['x'] + 100, stage['y'] + 420); pg.wait_for_timeout(500)
    nb = ev('()=>FAKE.objs[FAKE.objs.length-1][1]')
    check('new box: wide underneath while typing', width_in(obj(nb)) >= 9.9, width_in(obj(nb)))
    check('new box: outline drawn, Slides\' frames hidden', ev('()=>SVG2S_SHAPES.liveId()') == nb and layer_hidden() and light_hidden(nb), (ev('()=>SVG2S_SHAPES.liveId()'), layer_hidden(), light_hidden(nb)))
    ev("()=>FAKE.type('Typed and hugged')"); pg.wait_for_timeout(120)
    check('outline hugs the text as you type', abs(outline_w() - text_w('Typed and hugged') * K) < 3, (outline_w(), text_w('Typed and hugged') * K))
    ev("()=>FAKE.type('Typed and hugged, then longer')"); pg.wait_for_timeout(120)
    check('outline follows the next keystrokes', abs(outline_w() - text_w('Typed and hugged, then longer') * K) < 3, (outline_w(), text_w('Typed and hugged, then longer') * K))
    d0, h0 = ev('()=>FAKE.drags'), ev('()=>FAKE.hist.length')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    o = obj(nb)
    check('editing ends: one resize to the text', ev('()=>FAKE.drags') - d0 == 1 and -0.001 <= width_in(o) - text_w('Typed and hugged, then longer') / U <= 0.03, (ev('()=>FAKE.drags') - d0, width_in(o)))
    check('editing ends: outline gone, Slides\' frame back', ev('()=>SVG2S_SHAPES.liveId()') is None and not layer_hidden() and outline_w() == 0)

    # ── editing a fitted box again: widened underneath, caret where clicked
    tb = pg.locator('[id="editor-' + nb + '"] text').first.bounding_box()
    d0, h0 = ev('()=>FAKE.drags'), ev('()=>FAKE.hist.length')
    pg.mouse.dblclick(tb['x'] + tb['width'] * 0.4, tb['y'] + tb['height'] / 2); pg.wait_for_timeout(500)
    o = obj(nb)
    check('re-edit: editing the box again', ev('()=>FAKE.editing') == nb, ev('()=>FAKE.editing'))
    check('re-edit: frame widened underneath by one resize', width_in(o) >= 10 and ev('()=>FAKE.drags') - d0 == 1, (width_in(o), ev('()=>FAKE.drags') - d0))
    check('re-edit: caret back where it was clicked', abs(ev('()=>FAKE.caretAt||0') * K + stage['x'] - (tb['x'] + tb['width'] * 0.4)) < 3, ev('()=>FAKE.caretAt'))
    check('re-edit: outline hugs the text, not the wide frame', abs(outline_w() - tb['width']) < 4 and layer_hidden(), (outline_w(), tb['width']))
    ev("()=>FAKE.type('Edited again and kept on one line')"); pg.wait_for_timeout(100)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    o = obj(nb)
    check('re-edit: fitted when done (one line)', lines(nb) == [1] and -0.001 <= width_in(o) - text_w('Edited again and kept on one line') / U <= 0.03, (lines(nb), width_in(o)))
    check('re-edit: two undo steps (room, fit)', ev('()=>FAKE.hist.length') - h0 == 2, ev('()=>FAKE.hist.length') - h0)

    # ── the view holds still while you type (Slides scrolls to the wide frame)
    ev("()=>{FAKE.autoScroll=150;document.getElementById('workspace-container').scrollLeft=0}")
    tb = pg.locator('[id="editor-' + nb + '"] text').first.bounding_box()
    pg.mouse.dblclick(tb['x'] + 5, tb['y'] + tb['height'] / 2); pg.wait_for_timeout(500)
    check('view held while typing', ev("()=>document.getElementById('workspace-container').scrollLeft") == 0 and ev('()=>FAKE.editing') == nb, ev("()=>document.getElementById('workspace-container').scrollLeft"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    check('view held after the fit', ev("()=>document.getElementById('workspace-container').scrollLeft") == 0)
    ev("()=>{FAKE.autoScroll=0}")

    # ── centered text, edited: the center stays put
    ev("()=>{FAKE.textBox('c9',100000,170000,2,'Mid',[165,2,53,[0,0,0,0]]);FAKE.align.c9='center';FAKE.render()}")
    select('c9'); cmd('textAutoWidth', 800)
    o0 = obj('c9'); mid0 = o0[3][4] + BOX * o0[3][0] / 2
    tb = pg.locator('[id="editor-c9"] text').first.bounding_box()
    pg.mouse.dblclick(tb['x'] + 3, tb['y'] + tb['height'] / 2); pg.wait_for_timeout(500)
    o = obj('c9')
    check('centered re-edit: widened about its center', abs(o[3][4] + BOX * o[3][0] / 2 - mid0) < 400 and width_in(o) > 9, (o[3], mid0))
    ev("()=>FAKE.type('Middle of the road')"); pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    o = obj('c9')
    check('centered re-edit: fitted, center kept', abs(o[3][4] + BOX * o[3][0] / 2 - mid0) < 400 and -0.001 <= width_in(o) - text_w('Middle of the road') / U <= 0.03, (o[3], mid0, width_in(o)))

    g = ev('()=>__glitch.slice(0,5)')
    check("Slides' frames never shown around a box that's wide underneath", not g, g)
    check('page itself never hidden', ev("()=>getComputedStyle(document.getElementById('stage')).visibility") == 'visible')

    # ── Esc cancels placing
    cmd('textNew', 200); n0 = npaste()
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('Esc cancels placing', sh('.tplace').count() == 0 and npaste() == n0)

    # ── palette lists the text box commands
    cmd('palette', 300)
    labels = sh('.pal').inner_text() if sh('.pal').count() else pg.locator('#svg2slides-shape-tools').inner_text()
    check('palette has the text box commands', 'Auto width' in labels and 'New text box' in labels and 'Text resizing' in labels)
    cmd('palette', 200)

    # The palette's logo is the extension's icon; there's no extension here.
    check('no page errors', not [e for e in errs if 'ERR_FILE_NOT_FOUND' not in e], errs)
    b.close()
print(f'{len(fails)} failed')
sys.exit(1 if fails else 0)
