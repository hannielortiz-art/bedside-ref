# UI2 (Dec 4, 2026): the menu in three groups (At the bedside, Study, About and help); the About and help rows are
# plain text rows; the calculators line is short. Playwright with Chrome at 390 px, five themes, axe on the open menu.
# Run in the cloud after cloud_build.py build: python3 test_ui2.py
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
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
RUN = "async()=>{const r=await axe.run(document.getElementById('drawer'),{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
GROUPS = [('At the bedside', ['lookup', 'tools', 'unit', 'notes']), ('Study', ['review', 'quiz', 'scenarios', 'exam']),
          ('About and help', ['news', 'tour', 'faq', 'about', 'recommend', 'feedback', 'terms'])]
THEMES = ['light', 'sepia', 'dark', 'night', 'lowvision']
h = open(APP + '/index.html', encoding='utf-8').read()
blk = h[h.index('<div class="dlinks ui">'):]; blk = blk[:blk.index('</nav>')]
ok('three group headings in order', re.findall(r'<h3 class="dgrp">([^<]+)</h3>', blk) == [g for g, _ in GROUPS])
keys = re.findall(r'<button (?:class="dplain" )?data-(?:go|act)="([a-z]+)"', blk)
ok('15 menu rows in the grouped order', keys == sum([k for _, k in GROUPS], []), str(keys))
plain = re.findall(r'<button class="dplain"[^>]*>(.*?)</button>', blk)
ok('seven plain About and help rows without icon or subtitle', len(plain) == 7 and not any('<svg' in p or '<small' in p for p in plain))
ok('calculators line is short', '<small>MAP, P/F, drips, scores and more</small>' in blk)
ok('FAQ menu line says "Using the app" (no "the book" in the menu)', 'Using the book' not in blk)
with sync_playwright() as b0:
    b = b0.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context()
    for th in THEMES:
        pg = ctx.new_page(); pg.set_viewport_size({'width': 390, 'height': 844})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(500)
        st = {'theme': 'dark', 'tone': 'night'} if th == 'night' else {'theme': th}
        pg.evaluate("([s,d])=>{localStorage.clear();localStorage.setItem('bref.settings',JSON.stringify(s));localStorage.setItem('bref.disclaimer',JSON.stringify(d));localStorage.setItem('bref.seenver',JSON.stringify('2099-01-01.0000'));localStorage.setItem('bref.tour',JSON.stringify('done'));}", [st, DISC])
        pg.reload(); pg.wait_for_timeout(900)
        pg.click('#menuBtn'); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelector('.dlinks').scrollIntoView()"); pg.wait_for_timeout(150)
        pg.add_script_tag(content=AXE); v = pg.evaluate(RUN)
        ok('%s: axe on the open menu, 0 violations' % th, not v, '; '.join(v))
        hts = pg.evaluate("[...document.querySelectorAll('.dlinks button.dplain')].map(b=>b.getBoundingClientRect().height)")
        ok('%s: plain rows are at least 40 px tall' % th, len(hts) == 7 and min(hts) >= 40, str(hts))
        if th == 'light':
            pg.click('.dlinks button.dplain[data-go="news"]'); pg.wait_for_timeout(500)
            ok('a plain row still works (What’s new opens)', '#/news' in pg.url or pg.locator('#content').inner_text().find('What') >= 0)
        pg.close()
ok('no page errors', not errs, str(errs[:3]))
n = sum(1 for _, c in res if c)
print('%d of %d PASS' % (n, len(res)) if n == len(res) else 'FAILURES: %d of %d' % (len(res) - n, len(res)))
