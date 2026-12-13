"""Icon finder against the fake page, with the icon API stubbed from real Iconify data.

    python3 tools/fake-slides/icons_test.py
"""
import os, sys, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); EXT=os.path.join(HERE,'..','..','extension')
fails=[]
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ')+name+(' :: '+str(detail) if detail and not ok else ''))
    if not ok: fails.append(name)
FIX=open(os.path.join(HERE,'icon_fixture.json')).read()
STUB="""(fix)=>{const items=JSON.parse(fix);window.__calls=[];SVG2S_ICONS._setFetcher(async(path)=>{window.__calls.push(path);
 const one=path.match(/^\\/api\\/icons\\/icon\\/([^/]+)\\/([^/?]+)/);if(one){const it=items.find(i=>i.set===one[1]&&i.name===one[2]);return it?Object.assign({credit_line:''},it):null;}
 const u=new URL('https://x'+path);const q=(u.searchParams.get('q')||'').toLowerCase();const sets=(u.searchParams.get('set')||'').split(',').filter(Boolean);
 const words=q.split(/\\s+/).filter(Boolean);
 let it=items.filter(i=>(!sets.length||sets.includes(i.set))&&words.every(w=>i.name.includes(w)));
 const facets={set:{}};it.forEach(i=>{facets.set[i.set]=(facets.set[i.set]||0)+1});
 const lim=+(u.searchParams.get('limit')||60),pgn=+(u.searchParams.get('page')||0);return {total:it.length,page:pgn,items:it.slice(pgn*lim,pgn*lim+lim),facets};});}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    pg=b.new_page(viewport={'width':1280,'height':680})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+os.path.join(HERE,'fake.html')); pg.wait_for_function('window.FAKE&&FAKE.ready')
    for f in ['shared.js','drag-kit.js','svg-convert.js','slides-bridge.js','rail-kit.js','svg-editor.js','geo-ops.js','fontkit.js','shape-tools.js','icon-finder.js']:
        pg.add_script_tag(content=open(os.path.join(EXT,f)).read())
    pg.evaluate("()=>{FAKE.objs=[];FAKE.render()}")
    pg.wait_for_selector('#svg2slides-shape-tools', state='attached', timeout=8000)
    sr="document.querySelector('#svg2slides-shape-tools').shadowRoot"
    check('finder loaded', pg.evaluate("()=>!!window.SVG2S_ICONS"))
    pg.evaluate(STUB, FIX)
    pg.evaluate("()=>{SVG2S_SHAPES.command('expand')}"); pg.wait_for_timeout(200)
    acts=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.rail > [data-act]')].map(n=>n.dataset.act)")
    check('rail has Icons in its core', 'icons' in acts[:6], acts)
    pg.evaluate("()=>SVG2S_SHAPES.command('icons')"); pg.wait_for_timeout(400)
    check('palette opens', pg.evaluate(f"()=>!!{sr}.querySelector('.ifp')"))
    # typing keeps the box focused across re-renders
    pg.evaluate(f"()=>{sr}.querySelector('.ifp .sb input').focus()")
    for ch in 'rock':
        pg.keyboard.type(ch); pg.wait_for_timeout(260)
    pg.wait_for_timeout(500)
    foc=pg.evaluate(f"()=>{{const r={sr};const i=r.querySelector('.ifp .sb input');return [r.activeElement===i, i.value]}}")
    check('search box keeps focus while typing', foc==[True,'rock'], foc)
    # search
    pg.evaluate(f"()=>{{const i={sr}.querySelector('.ifp .sb input');i.value='rocket';i.dispatchEvent(new Event('input'))}}"); pg.wait_for_timeout(700)
    tiles=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.ifp .tile')].map(t=>t.getAttribute('aria-label'))")
    check('search shows the deck set first, one drawing per idea, plus spots', tiles[:1]==['rocket'] and any('(color)' in t for t in tiles), tiles)
    pg.evaluate("()=>SVG2S_ICONS._state().style.set='ph'"); 
    pg.evaluate("()=>SVG2S_ICONS._state()")
    ph=pg.evaluate("()=>SVG2S_ICONS._tidy([{name:'rocket'},{name:'rocket-fill'},{name:'rocket-launch'},{name:'rocket-launch-bold'}],'ph','outline').map(x=>x.name)")
    check('Phosphor outline keeps regular only', ph==['rocket','rocket-launch'], ph)
    phs=pg.evaluate("()=>SVG2S_ICONS._tidy([{name:'rocket'},{name:'rocket-fill'}],'ph','solid').map(x=>x.name)")
    check('Phosphor solid prefers fill', phs==['rocket-fill'], phs)
    pg.evaluate("()=>{SVG2S_ICONS._state().style.set='lucide'}")
    secs=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.ifp .sec .st .t')].map(t=>t.textContent)")
    other=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.ifp .evg .tile')].map(t=>t.getAttribute('aria-label'))")
    check('every other set listed below the recommended one', secs[-1:]==['Every set'] and other and all('·' in t and 'Lucide' not in t for t in other), (secs,other[:4]))
    # synonyms: "growth" finds nothing by name, then trending-up etc.
    pg.evaluate(f"()=>{{const i={sr}.querySelector('.ifp .sb input');i.value='growth';i.dispatchEvent(new Event('input'))}}"); pg.wait_for_timeout(900)
    tiles=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.ifp .tile')].map(t=>t.getAttribute('aria-label'))")
    check('slide words widen to what icons call them', 'trending up' in tiles and 'sprout' in tiles, tiles)
    # place one
    n0=pg.evaluate("()=>FAKE.pastes.length")
    pg.evaluate(f"()=>{{const t={sr}.querySelector('.ifp .tile');t.click()}}"); pg.wait_for_timeout(1500)
    n1=pg.evaluate("()=>FAKE.pastes.length")
    check('click places one icon (one paste)', n1==n0+1, (n0,n1))
    meta=pg.evaluate("()=>Object.values(SVG2S_ICONS._store().meta).map(m=>m.k)")
    check('placed icon remembered for the deck', any(k.startswith('lucide:') for k in meta), meta)
    note=pg.evaluate(f"()=>{sr}.querySelector('.ifp .ft').textContent")
    check('footer says what happened', 'Placed' in note, note)
    # the icon just placed stays selected: clicks in the palette keep placing, not replacing
    pg.evaluate(f"()=>{sr}.querySelector('.ifp .sb input').dispatchEvent(new MouseEvent('mouseup',{{bubbles:true,composed:true}}))"); pg.wait_for_timeout(400)
    pg.evaluate("()=>document.body.dispatchEvent(new KeyboardEvent('keyup',{bubbles:true}))"); pg.wait_for_timeout(400)
    rp0=pg.evaluate(f"()=>!!{sr}.querySelector('.ifp .rp')")
    check('own placement does not switch to Replace', not rp0)
    # a new word never shows the old word's tiles
    pg.evaluate(f"()=>{{const i={sr}.querySelector('.ifp .sb input');i.value='zzzq';i.dispatchEvent(new Event('input'))}}"); pg.wait_for_timeout(60)
    stale=pg.evaluate(f"()=>{{const bd={sr}.querySelector('.ifp .bd');const old=[...bd.querySelectorAll('.tile')].filter(t=>/trending|sprout/.test(t.title));return {{dim:bd.classList.contains('stale'),old:old.length,inert:old.length?getComputedStyle(old[0].closest('.sec')).pointerEvents:'none'}}}}")
    check('older results dim and go inert under a new word', stale['old']==0 or (stale['dim'] and stale['inert']=='none'), stale)
    pg.evaluate(f"()=>{{const i={sr}.querySelector('.ifp .sb input');i.value='growth';i.dispatchEvent(new Event('input'))}}"); pg.wait_for_timeout(900)
    nm=pg.evaluate("(id)=>SVG2S_ICONS.nameFor(id)", pg.evaluate("()=>Object.keys(SVG2S_ICONS._store().meta)[0]"))
    check('Layers gets the icon name', bool(nm), nm)
    # pick several and place as a row
    pg.evaluate(f"()=>{{const ts=[...{sr}.querySelectorAll('.ifp .tile')].filter(t=>!t.classList.contains('spot')).slice(0,3);ts.forEach(t=>t.dispatchEvent(new MouseEvent('click',{{bubbles:true,shiftKey:true}})))}}"); pg.wait_for_timeout(300)
    ft=pg.evaluate(f"()=>{sr}.querySelector('.ifp .ft').textContent")
    check('⇧-click picks several', '3 picked' in ft, ft)
    pg.evaluate(f"()=>{{[...{sr}.querySelectorAll('.ifp .ft .pb')][0].click()}}"); pg.wait_for_timeout(1800)
    n2=pg.evaluate("()=>FAKE.pastes.length")
    last=pg.evaluate("()=>FAKE.pastes[FAKE.pastes.length-1].filter(e=>e[0]===3).length")
    check('Place 3 lands in one paste', n2==n1+1 and last>=3, (n2,last))
    # style: color change redraws without a new search; deck match
    calls=pg.evaluate("()=>window.__calls.length")
    mt=pg.evaluate(f"()=>{sr}.querySelector('.ifp .mt .l').textContent")
    check('style chip reads the deck', mt=='Matches this deck', mt)
    # empty query: in this deck + recent
    pg.evaluate(f"()=>{{const i={sr}.querySelector('.ifp .sb input');i.value='';i.dispatchEvent(new Event('input'))}}"); pg.wait_for_timeout(700)
    secs=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.ifp .sec .st .t')].map(t=>t.textContent)")
    check('browse shows In this deck, Recent, Browse, Spots', secs[:3]==['In this deck','Recent','Browse'] and 'Spot illustrations' in secs, secs)
    allset=pg.evaluate(f"()=>[...{sr}.querySelectorAll('.ifp .evg .tile')].length")
    check('empty search: your own SVG, then the whole recommended set last', secs[-2:]==['Your own SVG','All Lucide icons'] and allset>0, (secs,allset))
    # replace: select a placed icon
    pid=pg.evaluate("()=>Object.keys(SVG2S_ICONS._store().meta)[0]")
    pg.evaluate("(id)=>{FAKE.sel=[id];FAKE.render();document.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}))}", pid); pg.wait_for_timeout(600)
    rp=pg.evaluate(f"()=>{{const n={sr}.querySelector('.ifp .rp');return n&&n.textContent}}")
    check('selecting a placed icon offers Replace', rp and rp.startswith('Replace'), rp)
    # restyle it in place from the style panel
    pg.evaluate(f"()=>{{const b={sr}.querySelector('.ifp .mt');if(!{sr}.querySelector('.ifp .stp'))b.click()}}"); pg.wait_for_timeout(200)
    pg.evaluate(f"()=>{{const c=[...{sr}.querySelectorAll('.ifp .stp .srow .ch')].find(x=>x.textContent==='2');c&&c.click()}}"); pg.wait_for_timeout(300)
    ap=pg.evaluate(f"()=>{{const b=[...{sr}.querySelectorAll('.ifp .stp .acts button')].find(x=>/Apply to this icon/.test(x.textContent));return !!b}}")
    check('a selected icon offers Apply to this icon after a weight change', ap)
    pg.evaluate(f"()=>{{const c=[...{sr}.querySelectorAll('.ifp .stp .srow .ch')].find(x=>x.textContent==='1.5');c&&c.click();const b={sr}.querySelector('.ifp .mt');b.click()}}"); pg.wait_for_timeout(300)
    before=pg.evaluate("()=>FAKE.pastes.length")
    pg.evaluate(f"()=>{{const t={sr}.querySelector('.ifp .tile');t.click()}}"); pg.wait_for_timeout(1800)
    after=pg.evaluate("()=>FAKE.pastes.length")
    gone=pg.evaluate("(id)=>!FAKE.objs.some(o=>o[1]===id)", pid)
    check('replace swaps it (old one gone, one paste)', after==before+1 and gone, (before,after,gone))
    # your own SVG: code pasted into the search box goes on the slide
    pg.evaluate("()=>{FAKE.sel=[];FAKE.render()}"); pg.wait_for_timeout(200)
    n0=pg.evaluate("()=>FAKE.pastes.length")
    pg.evaluate(f"()=>{{const i={sr}.querySelector('.ifp .sb input');const dt=new DataTransfer();dt.setData('text/plain','<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 200 100\"><rect width=\"200\" height=\"100\" fill=\"#e11\"/></svg>');i.dispatchEvent(new ClipboardEvent('paste',{{clipboardData:dt,bubbles:true,cancelable:true}}))}}"); pg.wait_for_timeout(1800)
    n1=pg.evaluate("()=>FAKE.pastes.length")
    v=pg.evaluate(f"()=>{sr}.querySelector('.ifp .sb input').value")
    check('pasting SVG code in the search box places it (not a search)', n1==n0+1 and v=='', (n0,n1,v))
    # Escape closes
    pg.evaluate(f"()=>{sr}.querySelector('.ifp .sb input').dispatchEvent(new KeyboardEvent('keydown',{{key:'Escape',bubbles:true}}))")
    pg.evaluate(f"()=>{sr}.querySelector('.ifp .sb input') && {sr}.querySelector('.ifp .sb input').dispatchEvent(new KeyboardEvent('keydown',{{key:'Escape',bubbles:true}}))"); pg.wait_for_timeout(200)
    check('Escape closes the palette', pg.evaluate(f"()=>!{sr}.querySelector('.ifp')"))
    check('no page errors', not errs, errs[:3])
    b.close()
print(f'{len(fails)} failed'); sys.exit(1 if fails else 0)
