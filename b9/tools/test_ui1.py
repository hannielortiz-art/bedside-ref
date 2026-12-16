# UI1a and UI1b (Nov 27, 2026): the look (cards and the bottom toolbar as phone defaults, the toolbar marks where you are,
# lighter top bar and drawer, short motion off under reduced motion) and faster bedside lookup (tile Home, recently viewed in
# search, answers in search results). Playwright with Chrome at 390 px and 1280 px, five themes, axe.
# Run in the cloud after cloud_build.py build: python3 test_ui1.py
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
WN = open(SRC + '/app-src/whatsnew.py', encoding='utf-8').read()
CSS = open(SRC + '/app-src/app.css', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
def bbtap(pg, act):   # build 9: phone reading screens hide the tab bar; the same actions are on the round search button and the reading toolbar
    if pg.is_visible('#bbar'): pg.click('#bbar button[data-act="%s"]' % act); return
    if act == 'settings': pg.click('#rbMoreBtn'); pg.wait_for_timeout(250); pg.click('#rbMore [data-m="set"]'); return
    pg.click({'search': '#searchBtn', 'toc': '#rbToc', 'notes': '#rbNotes'}[act])
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
# WCAG relative luminance contrast of two CSS colors, computed in the page
CONTRAST = """([a,b])=>{const p=(c)=>{const x=document.createElement('i');x.style.color=c;document.body.appendChild(x);const m=getComputedStyle(x).color.match(/[\\d.]+/g).map(Number);x.remove();return m;};
 const L=(c)=>{const v=p(c).slice(0,3).map(n=>{n/=255;return n<=0.03928?n/12.92:Math.pow((n+0.055)/1.055,2.4)});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]};
 const l1=L(a),l2=L(b);return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);}"""
BARBG = "(()=>{const b=document.getElementById('bar'),s=getComputedStyle(b);return s.backgroundImage==='none'?s.backgroundColor:getComputedStyle(document.documentElement).getPropertyValue('--paper').trim()})()"
THEMES = ['light', 'sepia', 'dark', 'night', 'lowvision']


def fresh(ctx, settings=None, extra=None, w=390, h=844):
    pg = ctx.new_page(); pg.set_viewport_size({'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("([s,d,x])=>{localStorage.clear(); if(s) localStorage.setItem('bref.settings', JSON.stringify(s)); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify('done')); if(x) for (const k in x) localStorage.setItem(k, JSON.stringify(x[k]));}", [settings, DISC, extra])
    pg.reload(); pg.wait_for_timeout(900)
    return pg


def go(pg, h, t=900): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
saved = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('bref.settings')||'{}')")
onbtn = lambda pg: pg.evaluate("(()=>{const b=document.querySelector('#bbar button.on');return b?[b.dataset.act,b.getAttribute('aria-current')]:null})()")

ok("What's new fourth update (UI1)", "'date': 'November 27, 2026, fourth update'" in WN and 'new Home' in WN)
ok('DEFAULTS: cards, toolbar on, uiv 2', "tables: 'cards', bbar: 'on'" in JS and 'uiv: 2' in JS)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context()
    # ---------- A. defaults on a fresh install, and how saved settings from before UI1 are treated ----------
    pg = fresh(ctx)
    ok('fresh install: data-tables cards and data-bbar on', pg.get_attribute('html', 'data-tables') == 'cards' and pg.get_attribute('html', 'data-bbar') == 'on')
    ok('fresh install: toolbar shown at 390 px', pg.is_visible('#bbar'))
    ok('fresh install: saved with uiv 2', saved(pg).get('uiv') == 2, saved(pg))
    ok('Home marked in the toolbar (aria-current=page)', onbtn(pg) == ['home', 'page'], onbtn(pg))
    lab = pg.eval_on_selector_all('#bbar button span', 'b=>b.map(x=>x.textContent)')
    ok('toolbar labels: the last reads Settings, not a second Aa', lab == ['Home', 'Contents', 'Search', 'Notes', 'Settings'] and pg.get_attribute('#bbar button[data-act="settings"]', 'aria-label') == 'Aa reading settings', lab)
    go(pg, '#/s34', 1200)
    hn = pg.evaluate("(()=>{const e=document.querySelector('#content h2 .h2num'),s=getComputedStyle(e);return [parseFloat(s.width),parseFloat(s.fontSize),e.scrollWidth]})()")
    ok('section number circle has room (diameter at least 1.9 x the digit size)', hn[0] >= 1.9 * hn[1] - 0.5, hn)
    go(pg, '#/tools', 900)
    li = pg.evaluate("(()=>{const l=document.querySelectorAll('ol.calcrefs > li')[9],s=getComputedStyle(l,'::before');return [parseFloat(s.width),parseFloat(s.fontSize),s.content]})()")
    ok('calculator source list circle 19 px for two digits, digits 11 px (build 5: nothing under 11 pt)', abs(li[0] - 19) < 0.6 and abs(li[1] - 11) < 0.1, li)
    go(pg, '#/s42', 1200)
    st = pg.evaluate("(()=>{const l=document.querySelector('#content ol > li');const s=getComputedStyle(l,'::before');return [parseFloat(s.width),parseFloat(s.fontSize)]})()")
    ok('chapter step circle at least 1.8 x the digit size', st[0] >= 1.8 * st[1] - 0.5, st)
    go(pg, '#/')
    pg.close()
    pg = fresh(ctx, {'theme': 'light', 'tables': 'scroll', 'bbar': 'off', 'fs': 110})
    s = saved(pg)
    ok('old saved scroll/off (no uiv): new defaults applied once', s.get('tables') == 'cards' and s.get('bbar') == 'on' and s.get('uiv') == 2, s)
    ok('old saved other settings kept (text size 110, light)', s.get('fs') == 110 and s.get('theme') == 'light', s)
    pg.reload(); pg.wait_for_timeout(700)
    ok('after migration the values stay (no second change)', saved(pg).get('tables') == 'cards')
    pg.close()
    pg = fresh(ctx, {'tables': 'cards', 'bbar': 'on'})
    ok('old saved cards/on (a choice) kept', saved(pg).get('tables') == 'cards' and saved(pg).get('bbar') == 'on')
    pg.close()
    pg = fresh(ctx, {'tables': 'scroll', 'bbar': 'off', 'uiv': 2})
    ok('a choice saved after UI1 (scroll, off) is kept', saved(pg).get('tables') == 'scroll' and saved(pg).get('bbar') == 'off' and pg.get_attribute('html', 'data-bbar') == 'off', saved(pg))
    pg.click('#setBtn'); pg.wait_for_timeout(300)
    ok('Aa shows Scroll and Off pressed', pg.get_attribute('#settings .seg[data-key="tables"] button[data-v="scroll"]', 'aria-pressed') == 'true' and pg.get_attribute('#settings .seg[data-key="bbar"] button[data-v="off"]', 'aria-pressed') == 'true')
    pg.close()
    # ---------- B. cards on a 6-column Section 51 table; toolbar marks the place ----------
    pg = fresh(ctx)
    go(pg, '#/lab-potassium', 1300)
    t = pg.evaluate("(()=>{const t=document.querySelector('#content table.labt');const r=t.querySelector('tbody tr, tr:not(.cardh)');return {cls:t.className, disp:getComputedStyle(t).display, rows:getComputedStyle(t.querySelectorAll('tr')[1]).display, lbl:t.querySelectorAll('tr')[1].querySelectorAll('td[data-lbl]').length, w:t.getBoundingClientRect().width}})()")
    ok('Section 51 labt table shown as cards (cardok, block rows, labelled cells)', 'cardok' in t['cls'] and t['disp'] == 'block' and t['rows'] == 'block' and t['lbl'] >= 5, t)
    ok('cards fit the phone width (no sideways scroll)', t['w'] <= 390 and not pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"), t['w'])
    ok('in a chapter the toolbar marks Contents (page)', onbtn(pg) == ['toc', 'page'], onbtn(pg))
    bbtap(pg, 'search'); pg.wait_for_timeout(400)
    ok('search open: Search marked (true)', onbtn(pg) == ['search', 'true'], onbtn(pg))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('search closed: back to Contents', onbtn(pg) == ['toc', 'page'], onbtn(pg))
    bbtap(pg, 'settings'); pg.wait_for_timeout(400)
    ok('Aa open: Aa marked', onbtn(pg) == ['settings', 'true'], onbtn(pg))
    pg.evaluate("document.getElementById('scrim').click()"); pg.wait_for_timeout(300)
    bbtap(pg, 'toc'); pg.wait_for_timeout(400)
    ok('menu open: Contents marked (true)', onbtn(pg) == ['toc', 'true'], onbtn(pg))
    pg.evaluate("document.getElementById('scrim').click()"); pg.wait_for_timeout(300)
    go(pg, '#/tools')
    ok('on calculators nothing is marked', onbtn(pg) is None, onbtn(pg))
    st = pg.evaluate("(()=>{const b=document.querySelector('#bbar button[data-act=home]');return getComputedStyle(b).boxShadow})()")
    go(pg, '#/')
    # PR2 (Nov 30, 2026): the marked item is a solid pale block with a bold label (the bar above it was dropped with the deep red toolbar)
    # Build 5 (Dec 16, 2026): lighter bars. The marked item is the accent color, heavier than the others, with a filled icon
    mk = pg.evaluate("(()=>{const b=document.querySelector('#bbar button.on'),o=document.querySelector('#bbar button:not(.on)'),s=getComputedStyle(b),t=getComputedStyle(o);return [s.fontWeight,t.fontWeight,s.color,t.color,getComputedStyle(b.querySelector('svg')).fillOpacity,getComputedStyle(o.querySelector('svg')).fill,b.getAttribute('aria-current'),s.backgroundColor]})()")
    # build 9: on phones the glass tab bar marks the item with a neutral lozenge behind it (Hanniel matched the example's colors), not the accent color
    lz = mk[7] not in ('rgba(0, 0, 0, 0)', 'transparent')
    ok('marked item: accent color or a lozenge, heavier label, filled icon, with aria-current (not color alone)', int(mk[0]) >= 700 and int(mk[0]) > int(mk[1]) and (mk[2] != mk[3] or lz) and float(mk[4]) > 0 and mk[5] == 'none' and mk[6], mk)
    pg.close()
    # ---------- C. top bar, drawer and toolbar contrast in five themes; focus outline on the bar ----------
    for th in THEMES:
        pg = fresh(ctx, {'theme': th})
        bg = pg.evaluate(BARBG)
        tc = pg.evaluate("getComputedStyle(document.getElementById('bartitle')).color")
        ic = pg.evaluate("getComputedStyle(document.getElementById('searchBtn')).color")
        c1 = pg.evaluate(CONTRAST, [tc, bg]); c2 = pg.evaluate(CONTRAST, [ic, bg])
        ok('%s: top bar title contrast %.1f (AA 4.5)' % (th, c1), c1 >= 4.5, (tc, bg))
        ok('%s: top bar icons contrast %.1f (3.0 for icons)' % (th, c2), c2 >= 3.0, (ic, bg))
        on = pg.evaluate("(()=>{const b=document.querySelector('#bbar button.on'),s=getComputedStyle(b);return [s.color,/^rgba\\(0, 0, 0, 0\\)$|transparent/.test(s.backgroundColor)?getComputedStyle(document.getElementById('bbar')).backgroundColor:s.backgroundColor]})()")   # build 5: the marked item sits on the bar itself
        # build 9: a see-through lozenge is measured as it shows, laid over the page color
        on[1] = pg.evaluate("""(c)=>{const m=c.match(/rgba?\\(([^)]+)\\)/); if(!m) return c; const v=m[1].split(',').map(Number); if(v.length<4||v[3]>=1) return c;
            const bb=getComputedStyle(document.body).backgroundColor, p=(/, 0\\)$/.test(bb)?getComputedStyle(document.documentElement).backgroundColor:bb).match(/rgba?\\(([^)]+)\\)/)[1].split(',').map(Number), a=v[3];
            return 'rgb('+[0,1,2].map(i=>Math.round(v[i]*a+p[i]*(1-a))).join(', ')+')'}""", on[1])
        c3 = pg.evaluate(CONTRAST, on)
        ok('%s: toolbar marked item contrast %.1f' % (th, c3), c3 >= 4.5, on)
        meta = pg.get_attribute('meta[name="theme-color"]', 'content')
        want = {'light': '#fbf7f2', 'sepia': '#f3ead9', 'dark': '#1b1e21', 'night': '#130d0a', 'lowvision': '#000000'}[th]   # build 5: the lighter bars take the page color
        ok('%s: theme-color meta %s' % (th, want), meta == want, meta)
        if th == 'lowvision':
            bb = pg.evaluate("getComputedStyle(document.getElementById('bar')).borderBottomColor")
            ok('lowvision: black bar with the yellow border kept', bg in ('rgb(0, 0, 0)', '#000') and bb == 'rgb(255, 212, 0)', (bg, bb))
        pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
        pg.evaluate("document.getElementById('searchBtn').focus()")
        oc = pg.evaluate("(()=>{const s=getComputedStyle(document.getElementById('searchBtn'));return [s.outlineStyle,s.outlineColor,s.outlineWidth]})()")
        c4 = pg.evaluate(CONTRAST, [oc[1], bg])
        ok('%s: focus outline on the bar visible (contrast %.1f, 3.0)' % (th, c4), oc[0] != 'none' and c4 >= 3.0, oc)
        pg.close()
        pg = fresh(ctx, {'theme': th}, w=1280, h=800)
        go(pg, '#/s34')
        d = pg.evaluate("(()=>{const g=[...document.querySelectorAll('#drawer .tocgrp.tg')];const s=getComputedStyle(g[0]);return [s.color,s.backgroundColor,s.textTransform,getComputedStyle(document.getElementById('drawer')).backgroundColor,s.boxShadow]})()")
        dbg = d[1] if d[1] not in ('rgba(0, 0, 0, 0)', 'transparent') else d[3]
        c5 = pg.evaluate(CONTRAST, [d[0], dbg])
        ok('%s: sidebar Part row contrast %.1f' % (th, c5), c5 >= 4.5, d)
        if th == 'lowvision': ok('lowvision: sidebar keeps yellow rows', d[1] == 'rgb(255, 212, 0)', d)
        else: ok('%s: sidebar Part rows are cards (own color or a shadow), names not in capitals (build 5)' % th, d[1] not in ('rgba(0, 0, 0, 0)', 'transparent') and (d[1] != d[3] or d[4] != 'none') and d[2] == 'none', d)
        pg.close()
    # ---------- D. motion, and none under reduced motion ----------
    pg = fresh(ctx)
    pg.click('#searchBtn'); pg.wait_for_timeout(30)
    ok('search sheet rises in (animation ui1sheet)', pg.evaluate("getComputedStyle(document.getElementById('search')).animationName") == 'ui1sheet')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("location.hash='#/tools'"); pg.wait_for_timeout(40)
    ok('a new page slides in (ui1pg, translate only)', pg.evaluate("getComputedStyle(document.getElementById('page')).animationName") == 'ui1pg' and 'opacity' not in CSS.split('@keyframes ui1pg')[1].split('@keyframes')[0])
    pg.close()
    rctx = b.new_context(reduced_motion='reduce')
    pg = fresh(rctx)
    pg.click('#searchBtn'); pg.wait_for_timeout(30)
    ok('reduced motion: no sheet animation', pg.evaluate("getComputedStyle(document.getElementById('search')).animationName") == 'none')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("location.hash='#/tools'"); pg.wait_for_timeout(40)
    ok('reduced motion: no page animation', pg.evaluate("getComputedStyle(document.getElementById('page')).animationName") == 'none')
    ok('reduced motion: no press scale', pg.evaluate("getComputedStyle(document.querySelector('#bbar button')).transitionProperty") in ('none', 'all'))
    pg.close(); rctx.close()
    # ---------- E. tile Home ----------
    pg = fresh(ctx, None, {'bref.review': [{'k': 'q.test', 'ch': 's34', 'box': 0, 'due': 0, 'add': 1}], 'bref.position': {'ch': 's34', 'r': 0.4}})
    ok('Home is the tile layout', pg.locator('.home.tiles').count() == 1)
    ok('search box on Home', pg.is_visible('.home .hsearch'))
    tiles = pg.eval_on_selector_all('.home .hometools .tile b', 'b=>b.map(x=>x.textContent)')
    ok('8 tiles in order', [x.split(':')[0] for x in tiles] == ['Quick lookup', 'Calculators', 'Laboratory', 'Infusions', 'Review', 'Quiz', 'Scenarios', 'My unit'], tiles)
    ok('Review tile shows the due count', '1 due today' in pg.inner_text('.home .rvhome'), pg.inner_text('.home .rvhome'))
    ok('Continue card shows section and progress', 'About 40% through' in pg.inner_text('.home .gostart.hero') and pg.locator('.home .hero .hbar').count() == 1, pg.inner_text('.home .gostart.hero'))
    ok('no cover on Home (it heads About)', pg.locator('.home .appcov').count() == 0)
    ok('two tile columns at 390 px', pg.evaluate("getComputedStyle(document.querySelector('.home .hometools')).gridTemplateColumns.split(' ').length") == 2)
    ff = pg.evaluate("getComputedStyle(document.querySelector('.home .tile small')).fontFamily")
    ok('tile text digits font first', ff.replace('"', "'").startswith("'BR Digits'"), ff)
    ok('no page overflow on Home at 390 px', not pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"))
    pg.click('.home .hsearch'); pg.wait_for_timeout(400)
    ok('Home search box opens search', not pg.evaluate("document.getElementById('search').hidden"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('.home .tile[data-v="labs"]'); pg.wait_for_timeout(700)
    ok('Labs tile opens Quick lookup on Labs', pg.evaluate('location.hash') == '#/lookup' and pg.get_attribute('.lktabs button[data-tab="labs"]', 'aria-pressed') == 'true')
    go(pg, '#/')
    pg.click('.home .tile[data-v="inf"]'); pg.wait_for_timeout(700)
    ok('Infusions tile opens Quick lookup on Infusions', pg.get_attribute('.lktabs button[data-tab="inf"]', 'aria-pressed') == 'true')
    go(pg, '#/'); pg.click('.home .gostart.hero'); pg.wait_for_timeout(900)
    ok('Continue opens the saved section', '/s34' in pg.evaluate('location.hash') or pg.evaluate("location.hash").startswith('#/s34'), pg.evaluate('location.hash'))
    go(pg, '#/about')
    ok('About opens with the book cover, above the text', pg.locator('.covabout .appcov').count() == 1 and pg.evaluate("document.querySelector('.covabout').nextElementSibling.id") == 'content')
    ok('cover on About shows the author line', 'Hanniel G. Ortiz' in pg.inner_text('.covabout'))
    pg.set_viewport_size({'width': 1280, 'height': 800}); go(pg, '#/')
    ok('four tile columns at 1280 px', pg.evaluate("getComputedStyle(document.querySelector('.home .hometools')).gridTemplateColumns.split(' ').length") == 4)
    pg.close()
    # ---------- F. search: recently viewed and answers ----------
    pg = fresh(ctx)
    go(pg, '#/s30'); go(pg, '#/x26-35'); go(pg, '#/s6'); go(pg, '#/')   # the last one is the Continue card, so the list skips it
    pg.click('#searchBtn'); pg.wait_for_timeout(400)
    rv = pg.eval_on_selector_all('#results .recres b', 'b=>b.map(x=>x.textContent)')
    ok('empty search lists recently viewed (newest first, Continue section skipped)', len(rv) == 2 and rv[0].startswith('26.35') and rv[1].startswith('30'), rv)
    ok('recently viewed times are 24-hour', re.search(r'Today \d\d:\d\d', pg.inner_text('#results')) is not None)
    pg.fill('#q', 'potassium'); pg.wait_for_timeout(600)
    first = pg.evaluate("document.querySelector('#results .res').className")
    ok('potassium: an answer comes first', 'ans' in first, first)
    at = pg.inner_text('#results .res.ans')
    ok('lab answer shows range and action threshold', 'LAB VALUE' in at.upper() and 'Usual adult range' in at and '3.5 to 5.0' in at and 'Action threshold' in at, at[:200])
    ok('infusion answer for potassium chloride shows label dosing', pg.locator('#results .res.ans:has-text("Potassium chloride")').count() == 1)
    ff = pg.evaluate("getComputedStyle(document.querySelector('#results .res.ans .lkkv')).fontFamily")
    ok('answer digits font first', ff.replace('"', "'").startswith("'BR Digits'"), ff)
    v = axe(pg); ok('axe zero, search answers (light)', not v, v)
    pg.click('#results .res.ans'); pg.wait_for_timeout(1000)
    ok('lab answer opens its Section 51 row', pg.evaluate('location.hash').endswith('/lab-potassium'), pg.evaluate('location.hash'))
    pg.click('#searchBtn'); pg.wait_for_timeout(300)
    pg.fill('#q', 'MAP'); pg.wait_for_timeout(600)
    ok('MAP: calculator answer', pg.locator('#results .res.ans[data-calc="calc-map"]').count() == 1)
    pg.click('#results .res.ans[data-calc="calc-map"]'); pg.wait_for_timeout(900)
    top = pg.evaluate("document.getElementById('calc-map').getBoundingClientRect().top")
    ok('calculator answer opens Bedside calculators at MAP', pg.evaluate('location.hash') == '#/tools' and 0 <= top < 200, top)
    pg.click('#searchBtn'); pg.wait_for_timeout(300)
    pg.fill('#q', 'heparin -HIT'); pg.wait_for_timeout(600)
    ok('no answer cards when the search uses -word', pg.locator('#results .res.ans').count() == 0)
    pg.keyboard.press('Escape')
    pg.close()
    # ---------- G. axe on the changed screens ----------
    for th in ('light', 'night', 'lowvision'):
        pg = fresh(ctx, {'theme': th})
        v = axe(pg); ok('axe zero, tile Home, %s' % th, not v, v)
        # open Section 51 and scroll to its first lab table (a jump to #/lab-sodium would add the gold flash, which fades over
        # about 2 s; axe measured during the fade flags it in Night, before UI1 too)
        go(pg, '#/s34', 1200); pg.evaluate("document.querySelector('#content table.labt').scrollIntoView()"); pg.wait_for_timeout(400)
        v = axe(pg); ok('axe zero, Section 51 as cards, %s' % th, not v, v)
        bbtap(pg, 'toc'); pg.wait_for_timeout(500)
        v = axe(pg); ok('axe zero, menu open, %s' % th, not v, v)
        pg.evaluate("document.getElementById('scrim').click()"); pg.wait_for_timeout(300)
        pg.click('#searchBtn'); pg.wait_for_timeout(300); pg.fill('#q', 'norepinephrine'); pg.wait_for_timeout(600)
        v = axe(pg); ok('axe zero, search answers, %s' % th, not v, v)
        pg.close()
    ok('no console errors', not errs, errs[:3])
    b.close()
print('%d/%d PASS' % (sum(r[1] for r in res), len(res)))
