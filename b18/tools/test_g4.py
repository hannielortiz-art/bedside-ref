# G4 accessibility pass (Playwright + axe-core). Run in the cloud after cloud_build.py build: python3 test_g4.py
# Needs axe-core: cd /root/axe && npm init -y && npm i axe-core@4 (the script installs it if missing).
# Part A: axe on every page in all five themes (light, sepia, dark, Night, low vision), then on the open panels and
# the interactive states (drawer, search, settings, outline, notes, What's new sheet, disclaimer, contact, lookup tabs,
# tapped scores, a quiz, Review, opened answers), with the WCAG 2.2 target-size rule on. Part B: keyboard and focus.
import os, re, subprocess, sys
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
HTML = open(APP + '/index.html', encoding='utf-8').read()
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
def fresh(b, theme='light', w=390, h=844, extra=None):
    pg = b.new_page(viewport={'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(700)
    pg.evaluate("([t,d,x])=>{let s=JSON.parse(localStorage.getItem('bref.settings')||'{}'); s.theme=t; localStorage.setItem('bref.settings', JSON.stringify(s)); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); if(x) for (const k in x) localStorage.setItem(k, JSON.stringify(x[k]));}", [theme, DISC, extra])
    pg.reload(); pg.wait_for_timeout(800)
    return pg
def hashgo(pg, h, t=600): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
active = lambda pg: pg.evaluate("(()=>{const a=document.activeElement; return a ? (a.id || a.className || a.tagName) : ''})()")
inside = lambda pg, sel: pg.evaluate("s=>!!document.querySelector(s) && document.querySelector(s).contains(document.activeElement)", sel)
PAGES = ['#/', '#/x22-60', '#/s6', '#/tools', '#/lookup', '#/review', '#/quiz', '#/exam', '#/scenarios', '#/news', '#/faq', '#/about', '#/terms']

# ---------- static checks on the built file ----------
ok('empty corner cells are not headers (18 in the book; 19 before D12 rebuilt the 13.1 table)', len(re.findall(r'<th\b[^>]*role="cell"[^>]*>\s*</th>', HTML)) == 18 and not re.search(r'<th(?![^>]*role="cell")[^>]*>\s*</th>', HTML))
ok('skip button is the first thing in the body', re.search(r'<body[^>]*>\s*<button type="button" id="skipBtn"', HTML) is not None)
ok('one h1 in the top bar (hidden visually)', '<h1 id="appH1" class="srt">' in HTML)
for sel in ['search', 'notes', 'outline', 'settings', 'newsSheet', 'hlpop']:
    ok('panel #%s is a modal dialog' % sel, re.search(r'<section id="%s"[^>]*role="dialog"[^>]*aria-modal="true"' % sel, HTML) is not None)
ok('toast is a polite status', '<div id="toast" role="status" aria-live="polite"' in HTML)
ok('menu button has aria-expanded and aria-controls', 'id="menuBtn" aria-label="Contents" aria-expanded="false" aria-controls="drawer"' in HTML)
ok('no role="tab" left (lookup lists are toggle buttons)', 'role="tab"' not in HTML and 'role="tablist"' not in HTML)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    # ---------------- Part A: axe ----------------
    for th in ['light', 'sepia', 'dark', 'night', 'lowvision']:
        pg = fresh(b, th); bad = {}
        for h in PAGES:
            hashgo(pg, h); v = axe(pg)
            if v: bad[h] = v
        ok('axe: no violations on %d pages, theme %s' % (len(PAGES), th), not bad, str(bad)[:600])
        pg.close()
    pg = fresh(b, 'light', extra={'bref.settings': {'flow': 'scroll'}})
    hashgo(pg, '#/x21-15', 1200); pg.mouse.wheel(0, 9000); pg.wait_for_timeout(900)
    ok('axe: continuous mode, two chapters loaded', not axe(pg), str(axe(pg))[:400])
    pg.close()
    for th in ['light', 'night', 'lowvision']:
        pg = fresh(b, th); st = {}
        def chk(name):
            v = axe(pg)
            if v: st[name] = v
        pg.click('#menuBtn'); pg.wait_for_timeout(400); chk('drawer'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.click('#searchBtn'); pg.wait_for_timeout(300); pg.fill('#q', 'norepinephrine'); pg.wait_for_timeout(700); chk('search'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.click('#setBtn'); pg.wait_for_timeout(400); chk('settings'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.click('#notesBtn'); pg.wait_for_timeout(400); chk('notes'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        hashgo(pg, '#/x22-60', 900); pg.evaluate("window.scrollTo(0, document.body.scrollHeight/3)"); pg.wait_for_timeout(500)
        if pg.is_visible('#fabOut'): pg.click('#fabOut'); pg.wait_for_timeout(400); chk('outline'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.evaluate("document.querySelectorAll('.ansbtn').forEach(b=>b.click())"); pg.wait_for_timeout(300); chk('answers open')
        hashgo(pg, '#/lookup')
        for t in ['labs', 'gloss', 'drugs']:
            pg.click('.lktabs button[data-tab="%s"]' % t); pg.wait_for_timeout(300); chk('lookup ' + t)
        hashgo(pg, '#/tools')
        pg.evaluate("for (const g of ['E','V','M']) document.querySelector('.sgrp[data-gcs=\"'+g+'\"] .sopts button').click()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelector('#calc-rass .sopts button') && document.querySelector('#calc-rass .sopts button').click()"); pg.wait_for_timeout(200)
        pg.fill('#cMapS', '120') if pg.query_selector('#cMapS') else None
        chk('tools tapped')
        hashgo(pg, '#/quiz'); qs = pg.query_selector('#content button[data-act^="qz"], #content .qzgo, #content button.btn')
        if qs: qs.click(); pg.wait_for_timeout(500); chk('quiz running')
        hashgo(pg, '#/news'); chk('news page')
        pg.click('#menuBtn'); pg.wait_for_timeout(300); pg.click('#drawer [data-act="feedback"]'); pg.wait_for_timeout(400); chk('contact'); pg.click('#fbClose'); pg.wait_for_timeout(300)
        pg.evaluate("localStorage.setItem('bref.seenver', JSON.stringify('2026-11-01.0000'))"); pg.reload(); pg.wait_for_timeout(1200); chk("what's new sheet"); pg.keyboard.press('Escape')
        pg.evaluate("localStorage.removeItem('bref.disclaimer')"); pg.reload(); pg.wait_for_timeout(900); chk('disclaimer')
        ok('axe: panels and interactive states, theme %s' % th, not st, str(st)[:700])
        pg.close()

    # ---------------- Part B: keyboard and focus ----------------
    pg = fresh(b)
    pg.keyboard.press('Tab'); ok('first Tab lands on Skip to content', active(pg) == 'skipBtn')
    ok('  and it is on screen when focused', pg.evaluate("document.getElementById('skipBtn').getBoundingClientRect().top >= 0"))
    hashgo(pg, '#/s6', 900); pg.focus('#skipBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok('Skip to content moves focus to the section heading', pg.evaluate("document.activeElement.tagName") == 'H2' and inside(pg, '#page'))
    ok('closed drawer: nothing in it can take focus', pg.evaluate("getComputedStyle(document.getElementById('drawer')).visibility") == 'hidden')
    seen = set()
    pg.focus('#skipBtn')
    for _ in range(25):
        pg.keyboard.press('Tab'); seen.add(pg.evaluate("document.getElementById('drawer').contains(document.activeElement)"))
    ok('  25 Tabs never enter the closed drawer', seen == {False})
    MB = '#menuBtn' if pg.is_visible('#menuBtn') else '#rbToc'   # build 9: phone reading screens use the toolbar's Contents button
    ok('build 9: phone reading screen shows the toolbar Contents button', MB == '#rbToc')
    pg.focus(MB); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    ok('menu: aria-expanded true when open', pg.get_attribute(MB, 'aria-expanded') == 'true')
    ok('  focus moves into the drawer', inside(pg, '#drawer'), active(pg))
    for _ in range(140): pg.keyboard.press('Tab')
    ok('  Tab stays inside the drawer', inside(pg, '#drawer'))
    pg.keyboard.press('Shift+Tab'); ok('  Shift+Tab stays inside too', inside(pg, '#drawer'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    ok('  Escape closes and focus returns to the menu button', pg.get_attribute(MB, 'aria-expanded') == 'false' and active(pg) == MB[1:], active(pg))
    pg.click(MB); pg.wait_for_timeout(400); pg.focus('#drawer .tocgrp[data-act="home"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(700)
    ok('drawer Home works from the keyboard', pg.evaluate("!!document.querySelector('.home')"))
    pg.focus('#bartitle'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    ok('top bar title opens the menu from the keyboard', pg.evaluate("document.getElementById('drawer').classList.contains('open')"))
    if not pg.locator('#drawer .tocrow:not(.cur) [data-go] >> visible=true').count(): pg.locator('#drawer .tocgrp.tg >> visible=true').first.click(); pg.wait_for_timeout(300)
    pg.locator('#drawer .tocrow:not(.cur) [data-go] >> visible=true').first.click(); pg.wait_for_timeout(900)
    ok('choosing a section from the menu puts focus on its heading', pg.evaluate("document.activeElement.tagName") == 'H2' and inside(pg, '#page'), active(pg))
    def kbopen(btn):   # build 9: Reading settings comes from the More menu on a phone reading screen
        if btn == '#rbMoreBtn':
            pg.focus(btn); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
            ok('More menu: focus on its first item, expanded', pg.evaluate("document.getElementById('rbMore').contains(document.activeElement)") and pg.get_attribute(btn, 'aria-expanded') == 'true')
            pg.focus('#rbMore [data-m="set"]'); pg.keyboard.press('Enter')
        else: pg.focus(btn); pg.keyboard.press('Enter')
    rb = pg.is_visible('#rbPill')
    for btn, panel, first in [('#rbMoreBtn' if rb else '#setBtn', '#settings', None), ('#searchBtn', '#search', 'q'), ('#rbNotes' if rb else '#notesBtn', '#notes', None)]:
        kbopen(btn); pg.wait_for_timeout(450)
        ok('%s: focus inside when open' % panel, inside(pg, panel) and (first is None or active(pg) == first), active(pg))
        for _ in range(60): pg.keyboard.press('Tab')
        ok('  Tab stays inside', inside(pg, panel))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        ok('  Escape returns focus to its button', active(pg) == btn[1:], active(pg))
    hashgo(pg, '#/x22-60', 900); pg.evaluate("window.scrollTo(0, document.body.scrollHeight/3)"); pg.wait_for_timeout(500)
    pg.focus('#fabOut'); pg.keyboard.press('Enter'); pg.wait_for_timeout(450)
    ok('On this page: focus on the current subsection', inside(pg, '#outline') and pg.evaluate("document.activeElement.classList.contains('oitem')"), active(pg))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(400); ok('  Escape returns to the button', active(pg) == 'fabOut', active(pg))
    tw = pg.evaluate("[...document.querySelectorAll('#content .tw')].map(w=>[w.scrollWidth>w.clientWidth+2, w.getAttribute('tabindex'), w.getAttribute('role'), w.getAttribute('aria-label')])")
    wide = [t for t in tw if t[0]]; narrow = [t for t in tw if not t[0]]
    ok('wide tables are keyboard stops with a name (%d of %d)' % (len(wide), len(tw)), wide and all(t[1] == '0' and t[2] == 'region' and t[3] for t in wide))
    ok('  names are unique', len({t[3] for t in wide}) == len(wide))
    ok('  tables that fit are not stops', all(t[1] is None and t[2] is None for t in narrow))
    w0 = pg.evaluate("document.querySelector('#content .tw[tabindex=\"0\"]') ? 1 : 0")
    if w0:
        pg.focus('#content .tw[tabindex="0"]'); pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
        ok('  arrow keys scroll a focused wide table sideways', pg.evaluate("document.activeElement.scrollLeft") > 0)
    pg.set_viewport_size({'width': 1280, 'height': 900}); pg.wait_for_timeout(700)
    ok('wider screen: the same tables are rechecked (fewer stops)', pg.evaluate("document.querySelectorAll('#content .tw[tabindex=\"0\"]').length") < len(wide))
    ok('pinned menu on a wide screen can take focus', pg.evaluate("getComputedStyle(document.getElementById('drawer')).visibility") == 'visible' and pg.get_attribute('#menuBtn', 'aria-expanded') == 'true')
    pg.click('#menuBtn'); pg.wait_for_timeout(500)
    ok('  hidden (collapsed) pinned menu cannot', pg.evaluate("getComputedStyle(document.getElementById('drawer')).visibility") == 'hidden' and pg.get_attribute('#menuBtn', 'aria-expanded') == 'false')
    pg.click('#menuBtn'); pg.wait_for_timeout(400); pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(500)
    pg.evaluate("document.activeElement.blur()"); pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
    ok('focus ring is visible on a keyboard-focused button', pg.evaluate("getComputedStyle(document.activeElement).outlineStyle") != 'none', active(pg))
    hashgo(pg, '#/lookup')
    pg.click('.lktabs button[data-tab="labs"]'); pg.wait_for_timeout(300)
    ok('lookup lists: a named group with pressed states', pg.evaluate("(()=>{const g=document.querySelector('.lktabs'); return g.getAttribute('role')==='group' && g.getAttribute('aria-label')==='Lists' && g.querySelector('[data-tab=labs]').getAttribute('aria-pressed')==='true' && g.querySelector('[data-tab=drugs]').getAttribute('aria-pressed')==='false'})()"))
    hashgo(pg, '#/tools')
    ok('score rows are named groups', pg.evaluate("[...document.querySelectorAll('.sgrp .sopts')].every(g=>g.getAttribute('role')==='group' && g.getAttribute('aria-label'))"))
    pg.click('#setBtn'); pg.wait_for_timeout(300)
    ok('settings rows are named groups', pg.evaluate("[...document.querySelectorAll('#settings .seg, #settings .fontpick')].every(g=>g.getAttribute('role')==='group' && g.getAttribute('aria-label'))"))
    pg.keyboard.press('Escape'); pg.close()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, reduced_motion='reduce')
    pg.goto(URL); pg.wait_for_timeout(700)
    ok('reduced motion: transitions off', pg.evaluate("parseFloat(getComputedStyle(document.getElementById('drawer')).transitionDuration)") < 0.01)
    ok('reduced motion: the disclaimer still works', pg.is_visible('#discOk'))
    pg.click('#discOk'); pg.wait_for_timeout(300)
    pg.close()
    b.close()
ok('no page errors', not errs, str(errs[:5]))
n = sum(1 for _, c in res if c)
print('\n%d of %d PASS' % (n, len(res)))
sys.exit(0 if n == len(res) else 1)
