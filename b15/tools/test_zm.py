# ZM (Nov 28, 2026): figure zoom. Every photo (.photo) and drawn figure (.fig) in a chapter gets an Enlarge button and
# opens a full-screen viewer when tapped: fit on open, + and - buttons, wheel, double tap, drag, pinch, keys, Fit, Close,
# Escape and a tap outside close it, focus returns to the figure's button, the caption shows, print hides the buttons.
# Playwright with Chrome at 390 px and 1280 px, five themes, axe.
# Run in the cloud after cloud_build.py build: python3 test_zm.py
import os, re, subprocess
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
SRC = '/root/fg/src'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
JS = open(SRC + '/app-src/app.js', encoding='utf-8').read()
CSS = open(SRC + '/app-src/app.css', encoding='utf-8').read()
WN = open(SRC + '/app-src/whatsnew.py', encoding='utf-8').read()
IX = open(APP + '/index.html', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
def fresh(ctx, settings, w=390, h=844):
    pg = ctx.new_page(); pg.set_viewport_size({'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("([s,d])=>{localStorage.clear(); localStorage.setItem('bref.settings', JSON.stringify(s)); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify('done'));}", [settings, DISC])
    pg.reload(); pg.wait_for_timeout(900)
    return pg
def go(pg, h, t=1300): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
ST = """()=>{const v=document.getElementById('zoomView'),c=document.getElementById('zmCard').getBoundingClientRect(),s=document.getElementById('zmStage').getBoundingClientRect();
  return {open:!v.hidden, pct:document.getElementById('zmPct').textContent, cw:Math.round(c.width), ch:Math.round(c.height), cl:Math.round(c.left), ct:Math.round(c.top), cr:Math.round(c.right), cb:Math.round(c.bottom),
  sl:Math.round(s.left), st:Math.round(s.top), sr:Math.round(s.right), sb:Math.round(s.bottom), cap:document.getElementById('zmCap').textContent.slice(0,40), cls:document.getElementById('zmCard').className,
  act:document.activeElement&&(document.activeElement.id||document.activeElement.className), out:document.getElementById('zmOut').disabled, ovf:document.body.style.overflow,
  tf:document.getElementById('zmCard').style.transform}}"""
NFIG = """()=>({fig:document.querySelectorAll('#content .fig').length, photo:document.querySelectorAll('#content .photo').length, btn:document.querySelectorAll('#content .zmb').length,
  labels:[...document.querySelectorAll('#content .zmb')].map(b=>b.getAttribute('aria-label'))})"""

# ---------- A. source ----------
ok("What's new: November 28, 2026, third update (figure zoom)", "'date': 'November 28, 2026, third update'" in WN and 'full screen' in WN)
ok('#zoomView is the first A11Y layer (Tab stays inside, focus returns)', "const A11Y_LAYERS = ['#zoomView'," in JS)
ok('viewer is a labelled modal dialog', re.search(r'<section id="zoomView" role="dialog" aria-modal="true" aria-labelledby="zmH" hidden>', IX) is not None)
ok('print hides the Enlarge buttons and the viewer', '@media print { #content .zmb, #zoomView { display: none !important; } }' in CSS)
ok('built app: 52 photos and 59 drawn figures in the chapters', IX.count('<div class="photo') == 52 and IX.count('<div class="fig">') == 59, (IX.count('<div class="photo'), IX.count('<div class="fig">')))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(has_touch=True)
    # ---------- B. Section 16 on a phone: buttons, open, fit, zoom, close ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2})
    go(pg, '#/s16')
    n = pg.evaluate(NFIG)
    ok('s16: every photo and figure has an Enlarge button (%d figures, %d photos)' % (n['fig'], n['photo']), n['btn'] == n['fig'] + n['photo'] and n['fig'] >= 9 and n['photo'] >= 1, n['btn'])
    ok('s16: button names say which figure', 'Enlarge Figure 16-3' in n['labels'] and all(l.startswith('Enlarge ') for l in n['labels']), n['labels'][:4])
    sz = pg.evaluate("()=>{const r=document.querySelector('#content .zmb').getBoundingClientRect();return [r.width,r.height]}")
    ok('s16: Enlarge button is 44 x 44 px', sz == [44, 44], sz)   # Dec 15, 2026: 44 pt tap target (Apple HIG)
    # tap the drawing itself (Figure 16-2)
    pg.evaluate("()=>{const f=[...document.querySelectorAll('#content .fig')].find(x=>/Figure 16-2/.test(x.textContent));f.scrollIntoView({block:'center'})}"); pg.wait_for_timeout(300)
    box = pg.evaluate("()=>{const f=[...document.querySelectorAll('#content .fig')].find(x=>/Figure 16-2/.test(x.textContent));const r=f.querySelector('svg').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}")
    pg.mouse.click(box[0], box[1]); pg.wait_for_timeout(500)
    s = pg.evaluate(ST)
    ok('tap on Figure 16-2 opens the viewer with its caption', s['open'] and s['cap'].startswith('Figure 16-2'), s['cap'])
    ok('opens at Fit (100%%), whole figure inside the stage, Zoom out off', s['pct'] == '100%' and s['cl'] >= s['sl'] and s['cr'] <= s['sr'] and s['ct'] >= s['st'] and s['cb'] <= s['sb'] and s['out'], s)
    ok('focus moves to Close; the page behind does not scroll', s['act'] == 'zmX' and s['ovf'] == 'hidden', (s['act'], s['ovf']))
    ok('heading names the figure', pg.text_content('#zmH') == 'Enlarged Figure 16-2', pg.text_content('#zmH'))
    w0 = s['cw']
    pg.click('#zmIn'); pg.wait_for_timeout(200); s = pg.evaluate(ST)
    ok('+ zooms to 150%', s['pct'] == '150%' and abs(s['cw'] - w0 * 1.5) < 3 and not s['out'], (s['pct'], s['cw'], w0))
    pg.click('#zmOut'); pg.wait_for_timeout(200); s = pg.evaluate(ST)
    ok('- goes back to 100%', s['pct'] == '100%', s['pct'])
    # double tap on the figure: zoom in there; again: back to fit
    c = pg.evaluate("()=>{const r=document.getElementById('zmCard').getBoundingClientRect();return [r.left+r.width*0.3,r.top+r.height*0.5]}")
    pg.touchscreen.tap(c[0], c[1]); pg.wait_for_timeout(80); pg.touchscreen.tap(c[0], c[1]); pg.wait_for_timeout(250)
    s = pg.evaluate(ST)
    ok('double tap zooms to 250%', s['pct'] == '250%', s['pct'])
    tf0 = s['tf']
    # drag with one finger (pointer events from a mouse drag)
    pg.mouse.move(195, 400); pg.mouse.down(); pg.mouse.move(120, 380, steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
    s = pg.evaluate(ST)
    ok('drag moves the zoomed figure, scale kept', s['tf'] != tf0 and s['pct'] == '250%', (tf0, s['tf']))
    pg.touchscreen.tap(c[0], c[1]); pg.wait_for_timeout(80); pg.touchscreen.tap(c[0], c[1]); pg.wait_for_timeout(250)
    ok('double tap again goes back to Fit', pg.evaluate(ST)['pct'] == '100%')
    # pinch with two fingers (Chrome DevTools touch events)
    cdp = ctx.new_cdp_session(pg)
    def touch(kind, pts): cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    touch('touchStart', [(170, 420), (220, 420)]); pg.wait_for_timeout(50)
    for k in range(1, 7): touch('touchMove', [(170 - 12 * k, 420), (220 + 12 * k, 420)]); pg.wait_for_timeout(30)
    touch('touchEnd', []); pg.wait_for_timeout(300)
    pct = int(pg.evaluate(ST)['pct'].rstrip('%'))
    ok('pinch apart zooms in', pct >= 200, pct)
    pg.click('#zmFit'); pg.wait_for_timeout(200)
    ok('Fit returns to 100%', pg.evaluate(ST)['pct'] == '100%')
    # keyboard
    pg.keyboard.press('+'); pg.wait_for_timeout(150); a = pg.evaluate(ST)['pct']
    pg.keyboard.press('0'); pg.wait_for_timeout(150); z = pg.evaluate(ST)['pct']
    ok('keys: + zooms in, 0 fits', a == '125%' and z == '100%', (a, z))
    pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
    ok('Tab stays inside the viewer', pg.evaluate("()=>document.getElementById('zoomView').contains(document.activeElement)"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300); s = pg.evaluate(ST)
    ok('Escape closes; scrolling comes back', not s['open'] and s['ovf'] == '', s['ovf'])
    back = pg.evaluate("()=>{const a=document.activeElement;return a&&a.classList.contains('zmb')?a.getAttribute('aria-label'):String(a&&a.tagName)}")
    ok('focus goes back to that figure\'s Enlarge button', back == 'Enlarge Figure 16-2', back)
    ok('still on the same chapter page', pg.evaluate("()=>location.hash") == '#/s16')
    # photo: the Enlarge button, then a tap outside the photo closes
    pg.evaluate("()=>document.querySelector('#content .photo').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    pg.click('#content .photo .zmb'); pg.wait_for_timeout(600); s = pg.evaluate(ST)
    ok('photo opens through its Enlarge button, fitted', s['open'] and 'zmphoto' in s['cls'] and s['cw'] > 200 and s['cb'] <= s['sb'] + 1, s)
    ok('photo image loaded in the viewer', pg.evaluate("()=>{const i=document.querySelector('#zmCard img');return !!i&&i.complete&&i.naturalWidth>0}"))
    v = axe(pg); ok('light: viewer open, axe clean', not v, v)
    pg.mouse.click(20, s['sb'] - 10); pg.wait_for_timeout(500)
    ok('a tap outside the photo closes', not pg.evaluate(ST)['open'])
    # a new page closes the viewer
    pg.click('#content .photo .zmb'); pg.wait_for_timeout(400); go(pg, '#/s13', 900)
    ok('moving to another page closes the viewer', not pg.evaluate(ST)['open'])
    n = pg.evaluate(NFIG)
    ok('s13: buttons on its figures and photos too', n['btn'] == n['fig'] + n['photo'] and n['btn'] >= 2, n)
    ok('photos without alt text are named from their caption', all(l != 'Enlarge photo' for l in n['labels']), n['labels'])
    # print
    pg.emulate_media(media='print'); d = pg.evaluate("()=>getComputedStyle(document.querySelector('#content .zmb')).display"); pg.emulate_media(media='screen')
    ok('print: Enlarge buttons hidden', d == 'none', d)
    pg.close()
    # ---------- C. five themes: chapter page with buttons, and the open viewer ----------
    for th in ['sepia', 'dark', 'night', 'lowvision']:
        pg = fresh(ctx, {'theme': th, 'uiv': 2})
        go(pg, '#/s16')
        v = axe(pg); ok('%s: s16 with Enlarge buttons, axe clean' % th, not v, v)
        pg.evaluate("()=>{const b=[...document.querySelectorAll('#content .zmb')].find(x=>x.getAttribute('aria-label')==='Enlarge Figure 16-7');b.scrollIntoView({block:'center'});b.click()}"); pg.wait_for_timeout(500)
        s = pg.evaluate(ST)
        ok('%s: viewer open on Figure 16-7' % th, s['open'] and s['cap'].startswith('Figure 16-7'), s['cap'])
        v = axe(pg); ok('%s: viewer open, axe clean' % th, not v, v)
        pg.click('#zmX'); pg.wait_for_timeout(300)
        ok('%s: Close button closes' % th, not pg.evaluate(ST)['open'])
        pg.close()
    # ---------- D. desktop: wheel zoom, keyboard opening ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2, 'bbar': 'off'}, 1280, 900)
    go(pg, '#/s16')
    pg.focus('#content .fig .zmb'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    s = pg.evaluate(ST)
    ok('desktop: Enter on an Enlarge button opens the viewer', s['open'] and s['act'] == 'zmX', s['act'])
    ok('desktop: figure drawn wide (fit uses the space)', s['cw'] > 900, s['cw'])
    pg.mouse.move(640, 450); pg.mouse.wheel(0, -400); pg.wait_for_timeout(250)
    pct = int(pg.evaluate(ST)['pct'].rstrip('%'))
    ok('desktop: mouse wheel zooms in', pct > 150, pct)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('desktop: Escape closes', not pg.evaluate(ST)['open'])
    pg.close()
    b.close()
ok('no page errors', not errs, errs[:3])
print('%d of %d passed' % (sum(1 for _, c in res if c), len(res)))
if not all(c for _, c in res): raise SystemExit(1)
