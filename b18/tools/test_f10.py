# F10 scenario self-checks (Playwright, 390 px, four themes). Run in the cloud after cloud_build.py build: python3 test_f10.py
import json, re, html as H_
from playwright.sync_api import sync_playwright
URL = 'file:///root/fg/app/index.html'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
S = open('/root/fg/src/3_general_source.html', encoding='utf-8').read()
EXP = []   # (label, question) in book order, from the General source
GRP = []   # (subsection number, count) in book order
for m in re.finditer(r'<div class="scen">(.*?)<p class="scen-q">(.*?)</p>', S, re.S):
    h3 = re.findall(r'<h3 id="x[^"]+">(\d+\.\d+) ', S[:m.start()])[-1]
    if GRP and GRP[-1][0] == h3: GRP[-1][1] += 1
    else: GRP.append([h3, 1])
    k = re.search(r'<p class="scen-k">(.*?)</p>', m.group(1), re.S).group(1)
    EXP.append((H_.unescape(re.sub('<[^>]+>', '', k)).strip(), H_.unescape(re.sub('<[^>]+>', '', m.group(2))).strip()))
TRY = "JSON.parse(localStorage.getItem('bref.tried')||'{}')"
REV = "JSON.parse(localStorage.getItem('bref.review')||'[]')"
def nooverflow(pg): return pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    def reload_to(h, ms=600):
        pg.evaluate("location.hash='%s'" % h); pg.reload(); pg.wait_for_timeout(ms)
        if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    pg.goto(URL); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    NS = len(EXP)
    ok('%d scenarios in the book (20 at F10, 32 from F11, 33 from D28, 36 from D29, 37 from D32, 38 from D35, 39 from D36, 40 from D40, 41 from D46)' % NS, NS == 41, str(NS))
    ok('Home button', pg.locator('.hometools [data-go="scenarios"]').count() == 1)
    ok('menu entry', pg.locator('.dlinks button[data-go="scenarios"]').count() == 1)
    pg.click('.hometools [data-go="scenarios"]'); pg.wait_for_timeout(500)
    ok('page opens', pg.evaluate('location.hash') == '#/scenarios' and 'Scenario self-checks' in pg.inner_text('h2'))
    rows = pg.evaluate("[...document.querySelectorAll('#content .prow .pitem')].map(b=>[b.querySelector('.n').textContent, b.querySelector('b').textContent, b.querySelector('small').innerText, b.dataset.id, +b.dataset.ch])")
    ok('one row per scenario, in book order, with the book labels', [('Scenario %s · %s' % (r[0], r[1])) for r in rows] == [e[0] for e in EXP], str(rows[:1]))
    ok('each row shows its question', all(e[1] in r[2] for r, e in zip(rows, EXP)))
    ok('all start Not tried yet', all('Not tried yet' in r[2] for r in rows))
    heads = pg.evaluate("[...document.querySelectorAll('#content h3.qzh')].map(h=>h.textContent)")
    cnt = pg.evaluate("[...document.querySelectorAll('#content h3.qzh')].map(h=>{let n=0;for(let e=h.nextElementSibling;e&&e.tagName!=='H3';e=e.nextElementSibling)if(e.classList.contains('prow'))n++;return n})")
    ok('groups by subsection match the book', [h.split(' ')[0] for h in heads] == [g[0] for g in GRP] and cnt == [g[1] for g in GRP], '%s %s' % (heads, cnt))
    # open one in the book
    pg.click('#content .prow .pitem >> nth=6'); pg.wait_for_timeout(700)
    rid = rows[6][3]
    ok('row opens the card in the book', pg.evaluate('location.hash').endswith('/' + rid) and pg.evaluate("!!document.getElementById(%s)" % json.dumps(rid)))
    ok('answer still hidden there', pg.evaluate("(()=>{const e=document.getElementById(%s);const a=e.querySelector('.ansbox');return !!a && a.classList.contains('closed') && a.querySelector('.scen-a').offsetHeight===0})()" % json.dumps(rid)),
       pg.evaluate("document.getElementById(%s).querySelector('.ansbox')?.outerHTML.slice(0,120)" % json.dumps(rid)))
    ok('Back chip to the list', 'Scenario self-checks' in pg.inner_text('#backchip') and pg.is_visible('#backchip'))
    pg.click('#backchip'); pg.wait_for_timeout(500)
    ok('Back returns to the list', pg.evaluate('location.hash') == '#/scenarios')
    # scenario quiz: two rounds cover all 20
    pg.click('#content [data-act="qzscen"]'); pg.wait_for_timeout(400)
    ok('scenario quiz opens', pg.evaluate('location.hash') == '#/quiz' and 'Question 1 of 10' in pg.inner_text('.rvstat'))
    seen = []
    rounds = (NS + 9) // 10
    for rnd in range(rounds):
        for n in range(min(10, NS - 10 * rnd)):
            src = pg.text_content('.rvsrc'); seen.append(src)
            pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(50)
            pg.click('[data-act="qzmiss"]' if (rnd == 0 and n == 0) else '[data-act="qzgot"]'); pg.wait_for_timeout(50)
        if rnd < rounds - 1: pg.click('[data-act="qzagain"]'); pg.wait_for_timeout(300)
    ok('only scenarios asked', all(s.startswith('Scenario') for s in seen), seen[0])
    ok('rounds of 10 cover all %d (untried first)' % NS, len(set(seen)) == NS, str(len(set(seen))))
    tr = pg.evaluate(TRY)
    ok('grades saved for every scenario', len([k for k in tr if re.search(r'\.s\d+$', k)]) == NS)
    ok('the miss went to Review', len(pg.evaluate(REV)) == 1)
    reload_to('#/scenarios', 500)
    smalls = pg.evaluate("[...document.querySelectorAll('#content .prow small')].map(s=>s.innerText)")
    ok('status shown: all but one right, 1 In Review', sum('1 of 1 right' in s for s in smalls) == NS - 1 and sum('In Review' in s for s in smalls) == 1, str(smalls[:2]))
    reload_to('#/quiz', 400)
    ok('Quiz home has Scenarios only', pg.locator('[data-act="qzscen"]').count() == 1)
    pg.click('[data-act="qzscen"]'); pg.wait_for_timeout(300)
    ok('Scenarios only from Quiz home', pg.text_content('.rvsrc').startswith('Scenario'))
    for name, js in [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
                     ('sepia', "document.documentElement.setAttribute('data-theme','sepia');document.documentElement.removeAttribute('data-tone')"),
                     ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
                     ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]:
        reload_to('#/scenarios', 400); pg.evaluate(js); pg.wait_for_timeout(100)
        ok('no overflow list %s' % name, nooverflow(pg))
        pg.screenshot(path='/home/claude/tests/f10_list_%s.png' % name)
        reload_to('', 400); pg.evaluate(js); pg.wait_for_timeout(100)
        ok('no overflow Home %s' % name, nooverflow(pg))
    ok('no console errors', not errs, '; '.join(errs[:3]))
    b.close()
fails = [n for n, c in res if not c]
print('%d/%d PASS' % (len(res) - len(fails), len(res)) + ('' if not fails else ' FAILED: ' + ', '.join(fails)))
