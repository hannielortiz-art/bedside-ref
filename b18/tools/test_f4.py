# F4 (build 7): Quick mode is gone. Every section always shows its full text: no Quick | Deep switch, no Show text or
# Hide text buttons, no Reading depth row in Settings, and an older saved "quick" setting no longer folds anything.
# Playwright, 390 px, four themes. Run in the cloud: python3 test_f4.py
from playwright.sync_api import sync_playwright
import json
URL = 'file:///root/fg/app/index.html'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
def open_set(pg):   # build 9: on a phone reading screen, Reading settings is in the toolbar's More menu
    if pg.is_visible('#setBtn'): pg.click('#setBtn')
    else: pg.click('#rbMoreBtn'); pg.wait_for_timeout(250); pg.click('#rbMore [data-m="set"]')
HIDP = "Array.from(document.querySelectorAll('section.chap > p, section.chap .keeptogether > p')).filter(e=>!e.className && getComputedStyle(e).display==='none').length"
GONE = "['.qbtn','.qx','.depthseg'].map(s=>document.querySelectorAll('section.chap '+s).length)"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    for sid in ['s20', 's22', 's4', 'sFWD']:
        pg.evaluate("location.hash='#/%s'" % sid); pg.wait_for_timeout(600)
        g = pg.evaluate(GONE)
        ok('%s: no Show text buttons, no folded paragraphs, no Quick | Deep switch' % sid, g == [0, 0, 0], g)
        ok('%s: no paragraph is hidden' % sid, pg.evaluate(HIDP) == 0, pg.evaluate(HIDP))
        t = pg.evaluate("document.querySelector('#page').innerText")
        ok('%s: the page does not say Show text or Hide text' % sid, 'Show text' not in t and 'Hide text' not in t)
    ok('reading depth is deep', pg.evaluate("document.documentElement.dataset.depth") == 'deep')
    pg.evaluate("location.hash='#/s20'"); pg.wait_for_timeout(600)
    np_ = pg.evaluate("document.querySelectorAll('section.chap > p').length")
    ok('section 20 shows its running text (%d paragraphs)' % np_, np_ > 20, np_)
    ok('the title row still has Print and the pin', pg.locator('section.chap .pinrow button').count() >= 2, pg.locator('section.chap .pinrow button').count())
    # a "quick" setting saved by an older version, or restored from a backup, folds nothing and is saved back as deep
    pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('bref.settings')||'{}');s.depth='quick';localStorage.setItem('bref.settings',JSON.stringify(s));})()")
    pg.reload(); pg.wait_for_timeout(900)
    ok('older saved Quick setting: depth is deep after a reload', pg.evaluate("document.documentElement.dataset.depth") == 'deep')
    ok('older saved Quick setting: nothing hidden, no buttons', pg.evaluate(HIDP) == 0 and pg.evaluate(GONE) == [0, 0, 0], (pg.evaluate(HIDP), pg.evaluate(GONE)))
    ok('older saved Quick setting: Advanced blocks are still on the page', pg.evaluate("Array.from(document.querySelectorAll('#content div.adv')).every(b=>getComputedStyle(b).display!=='none')"))
    # Settings: no Reading depth row; changing another setting saves depth as deep
    open_set(pg); pg.wait_for_timeout(300)
    ok('Settings has no Reading depth row', pg.locator('#settings .seg[data-key="depth"]').count() == 0 and 'Reading depth' not in pg.inner_text('#settings'))
    ok('Settings note no longer explains Quick', 'Show text' not in pg.inner_text('#settings') and 'Quick shows' not in pg.inner_text('#settings'))
    pg.click('#settings .seg[data-key="align"] button[data-v="justify"]'); pg.wait_for_timeout(200)
    pg.click('#settings .seg[data-key="align"] button[data-v="left"]'); pg.wait_for_timeout(200)
    sd = pg.evaluate("JSON.parse(localStorage.getItem('bref.settings')).depth")
    ok('saved settings carry depth deep', sd == 'deep', sd)
    pg.click('#setClose'); pg.wait_for_timeout(200)
    # help pages
    for h, name in (('#/faq', 'Questions and answers'), ('#/about', 'About this app')):
        pg.evaluate("location.hash='%s'" % h); pg.wait_for_timeout(500)
        t = pg.evaluate("document.querySelector('#page').textContent")
        ok('%s: no Quick and Deep entry' % name, 'Quick and Deep' not in t and 'Quick or Deep' not in t and 'Show text' not in t, len(t))
    # a search hit in running text opens in view
    pg.evaluate("location.hash='#/s20'"); pg.wait_for_timeout(600)
    phrase = pg.evaluate("(()=>{const q=Array.from(document.querySelectorAll('section.chap > p')).find(e=>!e.className && e.textContent.trim().split(/\\s+/).length>12); const w=q.textContent.trim().replace(/\\s+/g,' ').split(' '); return w.slice(3,9).join(' ').replace(/[^A-Za-z0-9 ]/g,' ').replace(/\\s+/g,' ').trim()})()")
    pg.evaluate("location.hash='#/s1'"); pg.wait_for_timeout(400)
    pg.click('#searchBtn'); pg.fill('#q', '"' + phrase + '"'); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(700)
    pg.locator('#results .res[data-s]').first.click(); pg.wait_for_timeout(900)
    vis = pg.evaluate("(()=>{const m=document.querySelector('mark.hit');if(!m)return null;const r=m.getBoundingClientRect();return [r.height>0, r.top, innerHeight]})()")
    ok('search hit in running text is shown', vis and vis[0] and 0 < vis[1] < vis[2], (phrase, vis))
    # themes
    for name, js in [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
                     ('sepia', "document.documentElement.setAttribute('data-theme','sepia');document.documentElement.removeAttribute('data-tone')"),
                     ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
                     ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]:
        for sid in ['s20', 's22', 's4']:
            pg.evaluate("location.hash='#/%s'" % sid); pg.wait_for_timeout(400); pg.evaluate(js); pg.wait_for_timeout(100)
            ok('no overflow %s %s' % (name, sid), not pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"))
            ok('nothing hidden %s %s' % (name, sid), pg.evaluate(HIDP) == 0 and pg.evaluate(GONE) == [0, 0, 0])
    ok('no console errors', not errs, errs[:3])
    b.close()
print('%d/%d PASS' % (sum(r[1] for r in res), len(res)))
import sys; sys.exit(0 if all(r[1] for r in res) else 1)
