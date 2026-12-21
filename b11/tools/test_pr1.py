# PR1 (Nov 29, 2026, Hanniel 23:32): the two icon-only print buttons on every subsection (Print and Topic sheet) looked
# different but both went straight to the print dialog, so a reader could print the wrong thing. Now each subsection has one
# Print button that opens a sheet, "What do you want to print?", with Full subsection (preselected every time) and
# One-page topic sheet, each described, then Print or Cancel. The section-level Print button still prints the section.
# Checks: source, one button per subsection and no Topic sheet button, the sheet names the subsection, full is preselected,
# Escape and Cancel print nothing and return focus, each choice prints what it says (print header), Tab stays inside, axe at
# zero with the sheet open in five themes at 390 px and at 1280 px. D: landscape and touch screens (toolbar on any touch
# screen, 46 px on short landscape, pinned contents above it, safe-area insets), desktop with a mouse unchanged.
# Build 11 (IP1, iPad): part D now expects the iPhone's glass tab bar and reading toolbar on every touch screen.
# Run in the cloud after cloud_build.py build: python3 test_pr1.py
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
THEMES = ['light', 'sepia', 'dark', 'night', 'lowvision']
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info)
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
    pg.evaluate("()=>{window.__printed=0; window.print=()=>{window.__printed++}}")
    return pg
def go(pg, h, t=1300): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
def open_for(pg, sub):
    pg.evaluate("s=>{const b=document.querySelector('#content .prsub[data-sub=\"'+s+'\"]'); b.scrollIntoView({block:'center'}); b.click()}", sub)
    pg.wait_for_selector('#prPop:not([hidden])', timeout=3000); pg.wait_for_timeout(150)
STATE = """()=>({open:!document.getElementById('prPop').hidden, where:document.getElementById('prWhere').textContent, full:document.getElementById('prFull').checked,
  sheet:document.getElementById('prSheet').checked, act:document.activeElement&&(document.activeElement.id||document.activeElement.className), sub:document.activeElement&&document.activeElement.dataset&&document.activeElement.dataset.sub,
  printed:window.__printed, ts:document.body.classList.contains('tsmode'), head:(document.querySelector('.prhead')||{}).textContent||''})"""

# ---------- A. source ----------
ok("What's new mentions the print choice", 'topic sheet' in WN and 'asks' in WN)
ok('#prPop is an A11Y layer (Tab stays inside, focus returns)', re.search(r"const A11Y_LAYERS = \[[^\]]*'#prPop'", JS) is not None)
ok('#prPop is a labelled modal dialog with a fieldset of two named radios', re.search(r'<section id="prPop" class="panel sheet" role="dialog" aria-modal="true" aria-labelledby="prH" hidden>', IX) is not None
   and '<legend class="srt">Print choice</legend>' in IX and 'id="prFull" value="full" checked' in IX and 'id="prSheet" value="sheet"' in IX)
ok('no separate Topic sheet button is created any more', "tb.dataset.act = 'topicsheet'" not in JS and "pb.dataset.act = 'printchoice'" in JS)
ok('closeAll hides the sheet; print hides it', "$('#prPop').hidden = true;" in JS and '@media print { #prPop { display: none !important; } }' in CSS)
ok('PR1 CSS uses no font shorthand', not re.search(r'#prPop[^{]*\{[^}]*\bfont:', CSS))
ok('About keeps describing it', 'On a subsection, Print asks first: the full subsection, or a one-page topic sheet' in IX)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(has_touch=True)
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2})
    go(pg, '#/s48')
    n = pg.evaluate("()=>({prsub:document.querySelectorAll('#content .prsub').length, ts:document.querySelectorAll('#content .tsbtn').length, h3:[...document.querySelectorAll('#content h3')].filter(h=>!h.classList.contains('secrefhead')).length, sec:document.querySelectorAll('#content .pinrow .prbtn').length})")
    ok('Section 40: one Print button on each of its %d subsections, no Topic sheet button, the section Print button stays' % n['h3'], n['prsub'] == n['h3'] == 6 and n['ts'] == 0 and n['sec'] == 1, n)
    sz = pg.evaluate("()=>{const r=document.querySelector('#content .prsub').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]}")
    ok('subsection Print button is at least 24 x 24 px', sz[0] >= 24 and sz[1] >= 24, sz)

    open_for(pg, 'x48-4')
    s = pg.evaluate(STATE)
    ok('the sheet opens, names 40.4 Halo vest, Full subsection preselected, focus on it', s['open'] and s['where'].startswith('40.4 Halo Vest') and s['full'] and not s['sheet'] and s['act'] == 'prFull', s)
    for _ in range(6): pg.keyboard.press('Tab')
    ok('Tab stays inside the sheet', pg.evaluate("()=>document.getElementById('prPop').contains(document.activeElement)"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    s = pg.evaluate(STATE)
    ok('Escape closes, prints nothing, focus returns to the 40.4 Print button', not s['open'] and s['printed'] == 0 and s['sub'] == 'x48-4', s)

    open_for(pg, 'x48-4')
    pg.click('label[for="prSheet"]'); pg.evaluate("()=>document.getElementById('prGo').click()")
    pg.wait_for_function("()=>window.__printed>0", timeout=5000)
    s = pg.evaluate(STATE)
    ok('One-page topic sheet prints the topic sheet of 40.4', s['printed'] == 1 and s['ts'] and s['head'].startswith('Bedside Ref topic sheet: 40.4') and not s['open'], s)
    pg.evaluate("()=>window.dispatchEvent(new Event('afterprint'))"); pg.wait_for_timeout(250)

    open_for(pg, 'x48-4')
    s = pg.evaluate(STATE)
    ok('reopening preselects Full subsection again', s['full'] and not s['sheet'], s)
    pg.evaluate("()=>document.getElementById('prCancel').click()"); pg.wait_for_timeout(200)
    s = pg.evaluate(STATE)
    ok('Cancel closes and prints nothing', not s['open'] and s['printed'] == 1 and s['sub'] == 'x48-4', s)

    open_for(pg, 'x48-2')
    pg.evaluate("()=>document.getElementById('prGo').click()")
    pg.wait_for_function("()=>window.__printed>1", timeout=5000)
    s = pg.evaluate(STATE)
    ok('Full subsection prints the full 40.2, not a topic sheet', s['printed'] == 2 and not s['ts'] and s['head'].startswith('Bedside Ref: 40.2'), s)
    pg.evaluate("()=>window.dispatchEvent(new Event('afterprint'))"); pg.wait_for_timeout(250)

    pg.evaluate("()=>document.querySelector('#content .pinrow .prbtn').click()")
    pg.wait_for_function("()=>window.__printed>2", timeout=5000)
    ok('the section Print button still prints the section directly (no sheet)', pg.evaluate("()=>document.getElementById('prPop').hidden"))
    pg.evaluate("()=>window.dispatchEvent(new Event('afterprint'))"); pg.wait_for_timeout(250)
    pg.close()

    for th in THEMES:
        pg = fresh(ctx, {'theme': th, 'uiv': 2})
        go(pg, '#/s48'); open_for(pg, 'x48-3')
        v = axe(pg)
        ok('axe: sheet open, %s, 390 px: 0 violations' % th, not v, v)
        pg.close()
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2}, 1280, 900)
    go(pg, '#/s48'); open_for(pg, 'x48-5')
    v = axe(pg)
    ok('axe: sheet open, light, 1280 px: 0 violations', not v, v)
    r = pg.evaluate("()=>{const a=document.getElementById('prGo').getBoundingClientRect(),c=document.getElementById('prCancel').getBoundingClientRect(),w=document.getElementById('prPop').getBoundingClientRect();return [a.height>=36,c.height>=36,w.right<=innerWidth,w.bottom<=innerHeight]}")
    ok('1280 px: Print and Cancel are standard app buttons (at least 36 px tall, as .btn) and the sheet fits the window', all(r), r)
    pg.close()

    # ---------- D. landscape and touch screens (Hanniel 23:47): the toolbar on any touch screen, shorter on short landscape,
    # the pinned contents list ends above it, safe-area insets; desktop (mouse) unchanged ----------
    ok('CSS: the toolbar media query adds touch screens at any width', '@media screen and (max-width: 760px), screen and (pointer: coarse) {' in CSS)
    ok('CSS: the top bar, toolbar and contents list pad for the left and right safe-area insets',
       '#bar { padding-left: calc(6px + env(safe-area-inset-left)); padding-right: calc(6px + env(safe-area-inset-right)); }' in CSS
       and '#bbar { padding-left: calc(4px + env(safe-area-inset-left)); padding-right: calc(4px + env(safe-area-inset-right)); }' in CSS and '#drawer { padding-left: env(safe-area-inset-left); }' in CSS)
    ok('the toolbar toast and the FAQ say phones, tablets and narrow windows', 'The bottom toolbar shows on phones, tablets, and narrow windows.' in JS and 'On phones, tablets, and narrow windows (and in landscape) the bottom toolbar' in IX)
    ok("What's new mentions landscape and tablets", 'landscape' in WN and 'tablet' in WN)
    tctx = b.new_context(has_touch=True)
    BB = """()=>{const b=document.getElementById('bbar'),r=b.getBoundingClientRect(),d=document.getElementById('drawer').getBoundingClientRect();
      return {shown:getComputedStyle(b).display!=='none',h:Math.round(r.height),top:Math.round(r.top),left:Math.round(r.left),right:Math.round(r.right),w:Math.round(r.width),
      dbot:Math.round(d.bottom),dright:Math.round(d.right),dvis:getComputedStyle(document.getElementById('drawer')).visibility,
      coarse:matchMedia('(pointer: coarse)').matches,ow:document.documentElement.scrollWidth<=innerWidth+1,ih:innerHeight,iw:innerWidth}}"""
    # build 11 (IP1, iPad): every touch screen reads with the floating reading toolbar and has the glass tab bar on Home;
    # from 600 px wide the tab bar is a centered capsule (at most 540 px); with Contents pinned (1100 px and up) it centers
    # over the page beside Contents and Contents runs to the bottom of the screen
    for name, w, h in (('iPad mini landscape', 1133, 744), ('iPad Pro 13 landscape', 1376, 1032), ('iPhone landscape', 844, 390), ('iPad mini portrait', 744, 1133), ('iPad Pro 13 portrait', 1032, 1376)):
        pg = fresh(tctx, {'theme': 'light', 'uiv': 2}, w, h)
        go(pg, '#/s48')
        r = pg.evaluate(BB)
        pill = pg.evaluate("()=>{const e=document.getElementById('rbPill'),r=e.getBoundingClientRect();return {shown:getComputedStyle(e).display!=='none'&&r.height>0,bot:Math.round(innerHeight-r.bottom),n:e.querySelectorAll('button').length,l:Math.round(r.left),rt:Math.round(r.right)}}")
        ok('%s (%d x %d, touch): reading screen shows the reading toolbar (5 buttons near the bottom), tab bar hidden, no sideways scroll' % (name, w, h), r['coarse'] and not r['shown'] and pill['shown'] and pill['n'] == 5 and 0 <= pill['bot'] <= 24 and r['ow'], [r, pill])
        if w >= 1100:
            ok('%s: reading toolbar sits beside the pinned contents, not over it' % name, r['dvis'] == 'visible' and pill['l'] >= r['dright'], [r, pill])
        go(pg, '#/'); r2 = pg.evaluate(BB)
        ok('%s: Home shows the tab bar' % name, r2['shown'] and r2['h'] >= 44 and r2['ow'], r2)
        if w >= 600 and h > 500:
            ok('%s: the tab bar is a centered capsule at most 540 px wide' % name, r2['w'] <= 540 and r2['top'] < r2['ih'] - r2['h'], r2)
        if w >= 1100:
            ok('%s: the pinned contents list runs to the bottom and the tab bar sits beside it' % name, r2['dvis'] == 'visible' and r2['dbot'] >= r2['ih'] - 1 and r2['left'] >= r2['dright'], r2)
        if name == 'iPhone landscape':
            go(pg, '#/s48'); v = axe(pg)
            ok('axe: iPhone landscape, chapter page: 0 violations', not v, v)
        if name == 'iPad Pro 13 landscape':
            v = axe(pg)
            ok('axe: iPad Pro 13 landscape, Home: 0 violations', not v, v)
        pg.close()
    tctx.close()
    mctx = b.new_context()
    pg = fresh(mctx, {'theme': 'light', 'uiv': 2}, 1280, 800)
    go(pg, '#/s48')
    r = pg.evaluate(BB)
    ok('desktop 1280 px with a mouse: no bottom toolbar, contents list runs to the bottom (unchanged)', not r['coarse'] and not r['shown'] and r['dbot'] >= 795, r)
    pg.close(); mctx.close()
    b.close()

ok('no page errors', not errs, errs[:3])
npass = sum(1 for _, c in res if c)
print('PR1: %d of %d passed' % (npass, len(res)))
print('PASS' if npass == len(res) else 'FAIL')
