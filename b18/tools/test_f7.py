# F7 spaced review checks (Playwright, 390 px, four themes). Run in the cloud after cloud_build.py build: python3 test_f7.py
# Also sweeps every numbered section: every Check yourself block and scenario gets a Review row, and every
# question opens in Review with its own answer (split by number where the book gives the answers in one paragraph).
import json, re, time
from playwright.sync_api import sync_playwright
URL = 'file:///root/fg/app/index.html'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
H = open('/root/fg/app/index.html').read()
M = json.loads(re.search(r'<script[^>]*id="meta"[^>]*>(.*?)</script>', H, re.S).group(1))
SECS = [c['id'] for c in M['chapters'] if c['kind'] == 'sec']
DAY = "Math.floor(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate()) / 864e5)"
REV = "JSON.parse(localStorage.getItem('bref.review')||'[]')"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    def reopen(ms):
        # the app keeps Review in memory, so reload after writing storage directly
        pg.evaluate("location.hash='#/review'"); pg.reload(); pg.wait_for_timeout(ms + 500)
        if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    pg.goto(URL); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    pg.wait_for_timeout(200)
    ok('Review tile on Home while empty shows no count (UI1b: the tile is always there)', pg.locator('.toolsbtn[data-go="review"]').count() == 1 and 'due' not in pg.inner_text('.toolsbtn[data-go="review"]') and 'come back here' in pg.inner_text('.toolsbtn[data-go="review"]'))
    ok('Review in the menu', pg.locator('.dlinks button[data-go="review"]').count() == 1)
    pg.evaluate("location.hash='#/review'"); pg.wait_for_timeout(400)
    ok('empty state', 'Nothing in Review yet' in pg.inner_text('#content'))
    # mark in the book: 22.60/26.35 Check yourself (numbered answer list) and the 26.36 scenario 1
    pg.evaluate("location.hash='#/s26/x26-36'"); pg.wait_for_timeout(700)
    row_hidden = pg.evaluate("getComputedStyle(document.querySelector('[id=\"rv-x26-36.s1\"] .rvrow')).display") == 'none'
    ok('scenario row hidden until the answer is open', row_hidden)
    pg.click('[id="rv-x26-36.s1"] .ansbtn'); pg.wait_for_timeout(150)
    ok('row shows once open', pg.is_visible('[id="rv-x26-36.s1"] .rvrow .rvb'))
    pg.click('[id="rv-x26-36.s1"] .rvb'); pg.wait_for_timeout(150)
    ok('scenario added', pg.get_attribute('[id="rv-x26-36.s1"] .rvb', 'aria-pressed') == 'true' and pg.evaluate(REV)[0]['k'] == 'x26-36.s1' and pg.evaluate(REV)[0]['ch'] == 's26')
    ok('scenario button says In Review', 'In Review' in pg.inner_text('[id="rv-x26-36.s1"] .rvb'))
    ok('text length unchanged by rows', pg.evaluate("document.querySelector('section.chap .rvrow').classList.contains('ui')"))
    # Check yourself 22.60 and 26.35 sits in 26.35's subsection
    cy = pg.evaluate("[...document.querySelectorAll('h4')].filter(h=>/^Check [Yy]ourself: 22.60/.test(h.textContent)).map(h=>h.id)[0]")
    ok('Check yourself heading has an id', cy == 'rv-x26-35.c1', str(cy))
    pg.evaluate("document.getElementById('%s').scrollIntoView()" % cy)
    btn = pg.evaluate("document.getElementById('%s').parentNode.querySelectorAll('.ansbtn').length" % cy)
    pg.evaluate("(()=>{let e=document.getElementById('%s');while(e&&!e.classList.contains('ansbtn'))e=e.nextElementSibling;e.click()})()" % cy); pg.wait_for_timeout(150)
    ok('5 question chips', pg.locator('.rvb[data-k^="x26-35.c1."]').count() == 5)
    pg.click('.rvb[data-k="x26-35.c1.3"]'); pg.wait_for_timeout(100)
    ok('question 3 added, due today', any(r['k'] == 'x26-35.c1.3' and r['due'] == pg.evaluate(DAY) for r in pg.evaluate(REV)))
    pg.click('.rvb[data-k="x26-35.c1.5"]'); pg.wait_for_timeout(100)
    pg.click('.rvb[data-k="x26-35.c1.5"]'); pg.wait_for_timeout(100)
    ok('tap again removes', len(pg.evaluate(REV)) == 2)
    # inline-answer block (22.33): answers in one paragraph
    pg.evaluate("location.hash='#/s22/x22-33'"); pg.wait_for_timeout(900)
    pg.evaluate("(()=>{let e=document.getElementById('rv-x22-33.c1');while(e&&!e.classList.contains('ansbtn'))e=e.nextElementSibling;e.click()})()"); pg.wait_for_timeout(150)
    pg.click('.rvb[data-k="x22-33.c1.6"]'); pg.wait_for_timeout(100)
    # Home button
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(400)
    ok('Home Review button with count', '3 due today' in pg.inner_text('.toolsbtn[data-go="review"]'), pg.inner_text('.toolsbtn[data-go="review"]') if pg.locator('.toolsbtn[data-go="review"]').count() else '')
    pg.click('.toolsbtn[data-go="review"]'); pg.wait_for_timeout(500)
    ok('review page counts', '3 due today' in pg.inner_text('.rvstat') and '0 coming up' in pg.inner_text('.rvstat'), pg.inner_text('.rvstat'))
    ok('first due card is the oldest (scenario)', 'scenario 1' in pg.inner_text('.rvsrc').lower() and '26.36' in pg.inner_text('.rvsrc'), pg.inner_text('.rvsrc'))
    ok('scenario card shows the case and question, no answer yet', 'What is the CPP' in pg.inner_text('.rvq') and pg.locator('.rvans').count() == 0)
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(200)
    ok('answer shown', 'The CPP is 80 minus 26' in pg.inner_text('.rvans'))
    pg.click('[data-act="rvgot"]'); pg.wait_for_timeout(200)
    r = [x for x in pg.evaluate(REV) if x['k'] == 'x26-36.s1'][0]
    ok('Got it: box 1, due tomorrow', r['box'] == 1 and r['due'] == pg.evaluate(DAY) + 1, str(r))
    ok('next card: 26.35 question 3', 'question 3' in pg.inner_text('.rvsrc').lower() and 'CPP' in pg.inner_text('.rvq'), pg.inner_text('.rvsrc'))
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(200)
    ok('matching answer 3 only', '75 minus 18 is 57' in pg.inner_text('.rvans') and 'inhibited mode' not in pg.inner_text('.rvans'), pg.inner_text('.rvans')[:120])
    pg.click('[data-act="rvmiss"]'); pg.wait_for_timeout(200)
    r = [x for x in pg.evaluate(REV) if x['k'] == 'x26-35.c1.3'][0]
    ok('Missed it: back tomorrow', r['box'] == 1 and r['due'] == pg.evaluate(DAY) + 1, str(r))
    ok('inline-split answer: 22.33 question 6', 'question 6' in pg.inner_text('.rvsrc').lower(), pg.inner_text('.rvsrc'))
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(200)
    a6 = pg.inner_text('.rvans')
    ok('split gives only answer 6', a6.strip().startswith('Answer') and 'No. The ECG misses many cases' in a6 and 'Name four' not in a6 and 'Sodium in the ventricle' not in a6 and 'Any four of' not in a6, a6[:160])
    # Open in the book
    pg.click('[data-act="rvopen"]'); pg.wait_for_timeout(900)
    ok('Open in the book goes to the question block', pg.evaluate('location.hash') == '#/s22/rv-x22-33.c1' and pg.evaluate("Math.abs(document.getElementById('rv-x22-33.c1').getBoundingClientRect().top) < 200"), pg.evaluate('location.hash'))
    pg.evaluate("location.hash='#/review'"); pg.wait_for_timeout(500)
    pg.click('[data-act="rvdel"]'); pg.wait_for_timeout(200)
    ok('Remove from Review', len(pg.evaluate(REV)) == 2 and 'Nothing due today' in pg.inner_text('#content'))
    ok('Coming up list', pg.locator('.rvlist p').count() == 2)
    # ladder: 1, 3, 7, 14, 30, then learned
    pg.evaluate("localStorage.setItem('bref.review', JSON.stringify([{k:'x26-36.s1',ch:'s26',box:0,due:%s,add:1}]))" % pg.evaluate(DAY))
    gaps = []
    for step in range(6):
        reopen(300)
        pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(100); pg.click('[data-act="rvgot"]'); pg.wait_for_timeout(150)
        rv = pg.evaluate(REV)
        if rv: gaps.append(rv[0]['due'] - pg.evaluate(DAY)); pg.evaluate("(()=>{const r=%s;r[0].due=%s;localStorage.setItem('bref.review',JSON.stringify(r))})()" % (REV, pg.evaluate(DAY)))
        else: gaps.append('learned')
    ok('ladder 1, 3, 7, 14, 30, learned', gaps == [1, 3, 7, 14, 30, 'learned'], str(gaps))
    ok('learned count', pg.evaluate("localStorage.getItem('bref.reviewdone')") == '1')
    # stale item dropped with a note
    pg.evaluate("localStorage.setItem('bref.review', JSON.stringify([{k:'x26-36.s99',ch:'s26',box:0,due:1,add:1}]))")
    reopen(400)
    ok('missing item removed with a note', 'no longer in the book' in pg.inner_text('#content') and pg.evaluate(REV) == [])
    # backup includes review (check the code path by building the JSON the same way)
    ok('backup carries review', "'bref.review'" in open('/root/fg/src/app-src/app.js').read().split('const BK_KEYS = [')[1].split(']')[0])   # N4: the backup is a keys map
    # sweep: every block gets a row; every question resolves with its own answer
    keys = []; rows = 0; blocks = 0
    for cid in SECS:
        pg.evaluate("location.hash='#/%s'" % cid); pg.wait_for_timeout(100)
        r = pg.evaluate("""(()=>{const s=document.querySelector('section.chap');
          const cy=[...s.querySelectorAll('h4')].filter(h=>/^Check [Yy]ourself/.test(h.textContent)).length + s.querySelectorAll('div.scen').length;
          return {n:cy, rows:s.querySelectorAll('.rvrow').length, keys:[...s.querySelectorAll('.rvb')].map(b=>b.dataset.k)}})()""")
        blocks += r['n']; rows += r['rows']; keys += [(cid, k) for k in r['keys']]
    ok('every Check yourself and scenario has a row', blocks == rows and blocks >= 104, '%d blocks, %d rows' % (blocks, rows))
    pg.evaluate("localStorage.setItem('bref.review', JSON.stringify(%s))" % json.dumps([{'k': k, 'ch': c, 'box': 0, 'due': 1, 'add': n} for n, (c, k) in enumerate(keys)]))
    reopen(1500)
    ok('all %d items found in the book' % len(keys), 'no longer' not in pg.inner_text('#content') and len(pg.evaluate(REV)) == len(keys))
    whole = 0; empty = 0; t0 = time.time()
    for n in range(len(keys)):
        pg.click('[data-act="rvshow"]')
        info = pg.evaluate("(()=>{const a=document.querySelector('.rvans');return {h:a.querySelector('.rvah').textContent, t:a.textContent.replace(/^Answers?.*?\\)?/, '').trim().length}})()")
        if info['h'].startswith('Answers ('): whole += 1
        if info['t'] < 3: empty += 1
        pg.click('[data-act="rvgot"]')
    ok('every question shows a non-empty answer', empty == 0, 'empty %d' % empty)
    ok('every question gets its own answer (no whole-list fallback)', whole == 0, 'whole-list fallback %d of %d' % (whole, len(keys)))
    print('sweep took %.0f s' % (time.time() - t0))
    # layout at 390 px in four themes
    pg.evaluate("localStorage.setItem('bref.review', JSON.stringify([{k:'x22-33.c1.6',ch:'s22',box:0,due:1,add:1},{k:'x26-36.s1',ch:'s26',box:1,due:%s,add:2}]))" % (pg.evaluate(DAY) + 3))
    for name, js in [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
                     ('sepia', "document.documentElement.setAttribute('data-theme','sepia');document.documentElement.removeAttribute('data-tone')"),
                     ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
                     ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]:
        reopen(400); pg.evaluate(js)
        pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(150)
        ok('no overflow review %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        pg.screenshot(path='/home/claude/tests/f7_rev_%s.png' % name, full_page=True)
        pg.evaluate("location.hash='#/s22/x22-33'"); pg.wait_for_timeout(800); pg.evaluate(js)
        pg.evaluate("(()=>{let e=document.getElementById('rv-x22-33.c1');while(e&&!e.classList.contains('ansbtn'))e=e.nextElementSibling;if(e.getAttribute('aria-expanded')!=='true')e.click()})()"); pg.wait_for_timeout(150)
        pg.evaluate("document.querySelector('.rvb[data-k=\"x22-33.c1.1\"]').scrollIntoView({block:'center'})")
        ok('no overflow book row %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        pg.screenshot(path='/home/claude/tests/f7_row_%s.png' % name)
        pg.evaluate("location.hash=''"); pg.wait_for_timeout(300); pg.evaluate(js)
        ok('no overflow Home %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
    ok('no console errors', not errs, '; '.join(errs[:3]))
    b.close()
fails = [n for n, c in res if not c]
print('%d/%d PASS' % (len(res) - len(fails), len(res)) + ('' if not fails else ' FAILED: ' + ', '.join(fails)))
