# F8 weak-area quiz checks (Playwright, 390 px, four themes). Run in the cloud after cloud_build.py build: python3 test_f8.py
import json, re
from playwright.sync_api import sync_playwright
URL = 'file:///root/fg/app/index.html'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
H = open('/root/fg/app/index.html').read()
M = json.loads(re.search(r'<script[^>]*id="meta"[^>]*>(.*?)</script>', H, re.S).group(1))
CHS = M['chapters']; IDX = {c['id']: i for i, c in enumerate(CHS)}
SECS = [c['id'] for c in CHS if c['kind'] == 'sec']
DAY = "Math.floor(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate()) / 864e5)"
REV = "JSON.parse(localStorage.getItem('bref.review')||'[]')"
QS = "JSON.parse(localStorage.getItem('bref.quizstats')||'{}')"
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
    ok('Home Quiz button', pg.locator('.toolsbtn[data-go="quiz"]').count() == 1)
    ok('menu Quiz entry', pg.locator('.dlinks button[data-go="quiz"]').count() == 1)
    # expected questions per chapter, from the book's own Review rows (F7)
    exp = {}
    for cid in SECS:
        pg.evaluate("location.hash='#/%s'" % cid); pg.wait_for_timeout(90)
        n = pg.evaluate("document.querySelectorAll('section.chap .rvb').length")
        if n: exp[cid] = n
    pg.evaluate("location.hash='#/quiz'")
    pg.wait_for_timeout(500)
    ok('quiz page', pg.evaluate('location.hash') == '#/quiz' and 'Quiz' in pg.inner_text('h2'))
    ok('no weak areas yet', 'No weak areas yet' in pg.inner_text('#content') and pg.locator('[data-act="qzweak"]').count() == 0)
    got = pg.evaluate("Object.fromEntries([...document.querySelectorAll('.qzpick [data-act=qzsec]')].map(b=>[b.dataset.ci, parseInt(b.querySelector('small').textContent)]))")
    got = {CHS[int(k)]['id']: v for k, v in got.items()}
    ok('picker counts match the book for every section', got == exp, 'sections %d vs %d' % (len(got), len(exp)))
    NSC = open('/root/fg/src/3_general_source.html', encoding='utf-8').read().count('<div class="scen">')
    NIT = 519 + NSC   # 519 Check yourself questions (518 until INS4 added 1, 515 until D6 added 3, 482 until HF1 added 3, 485 until HF2 added 5, 490 until AF1 added 5, 495 until AF2 added 5, 500 until D1 added 3, 503 until D2 added 3, 506 until D3 added 3, 509 until D4 added 6) + the book's scenarios (20 at F8, 32 from F11)
    ok('%d questions in all (519 Check yourself + %d scenarios)' % (NIT, NSC), sum(got.values()) == NIT and ('%d questions' % NIT) in pg.inner_text('.qzpick summary'), str(sum(got.values())))
    # section quiz on 26
    pg.evaluate("document.querySelector('.qzpick').open=true")
    pg.click('.qzpick [data-act="qzsec"][data-ci="%d"]' % IDX['s26']); pg.wait_for_timeout(400)
    ok('progress line', 'Question 1 of 10' in pg.inner_text('.rvstat'))
    chs = []; srcs = []
    for n in range(10):
        chs.append(pg.get_attribute('[data-act="rvopen"]', 'data-ch')); srcs.append(pg.inner_text('.rvsrc'))
        ok_q = pg.locator('.rvans').count() == 0
        pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(80)
        if n == 0: ok('answer hidden until Show answer, then shown', ok_q and pg.inner_text('.rvans').strip() != '')
        pg.click('[data-act="qzmiss"]' if n in (1, 4, 7) else '[data-act="qzgot"]'); pg.wait_for_timeout(80)
    ok('all 10 from Section 26', set(chs) == {str(IDX['s26'])}, str(set(chs)))
    ok('10 different questions', len(set(srcs)) == 10)
    ok('end screen score', '7 of 10 right' in pg.inner_text('#content') and '3 missed questions went to Review' in pg.inner_text('#content'))
    ok('section table', '7 of 10' in pg.inner_text('table.qztab') and 'Neurologic' in pg.inner_text('table.qztab'))
    rv = pg.evaluate(REV)
    ok('misses in Review, due tomorrow', len(rv) == 3 and all(r['ch'] == 's26' and r['box'] == 1 and r['due'] == pg.evaluate(DAY) + 1 for r in rv), str(rv[:1]))
    ok('stats saved', pg.evaluate(QS).get('s26') == {'a': 10, 'm': 3}, str(pg.evaluate(QS)))
    pg.click('[data-act="qzagain"]'); pg.wait_for_timeout(300)
    ok('Another quiz like this', 'Question 1 of 10' in pg.inner_text('.rvstat') and pg.get_attribute('[data-act="rvopen"]', 'data-ch') == str(IDX['s26']))
    pg.click('[data-act="qzend"]'); pg.wait_for_timeout(200)
    ok('End before answering goes to quiz home', pg.locator('.qzpick').count() == 1)
    ok('weak area listed', 'Neurologic Critical Care' in pg.inner_text('#content') and '3 missed of 10 tried' in pg.inner_text('#content') and '3 in Review' in pg.inner_text('#content'))
    # weak quiz draws from the weakest sections
    pg.evaluate("localStorage.setItem('bref.quizstats', JSON.stringify({s22:{a:10,m:8}, s26:{a:10,m:3}, s25:{a:20,m:1}}))")
    pg.evaluate("localStorage.setItem('bref.review', '[]')")
    reload_to('#/quiz')
    order = pg.evaluate("[...document.querySelectorAll('#content > .prow [data-act=qzsec]')].map(b=>+b.dataset.ci)")
    ok('weak list order 22, 26, 25', order == [IDX['s22'], IDX['s26'], IDX['s25']], str(order))
    pg.click('[data-act="qzweak"]'); pg.wait_for_timeout(400)
    chs = set()
    for n in range(10):
        chs.add(pg.get_attribute('[data-act="rvopen"]', 'data-ch')); pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(60); pg.click('[data-act="qzgot"]'); pg.wait_for_timeout(60)
    ok('weak quiz uses the weakest sections only', chs <= {str(IDX['s22']), str(IDX['s26'])} and len(chs) >= 1, str(chs))
    ok('all right: nothing to Review', '10 of 10 right' in pg.inner_text('#content') and pg.locator('[data-go="review"].btn').count() == 0 and pg.evaluate(REV) == [])
    # end early with answers
    pg.click('[data-act="qzhome"]'); pg.wait_for_timeout(200); pg.click('[data-act="qzmix"]'); pg.wait_for_timeout(300)
    pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(60); pg.click('[data-act="qzmiss"]'); pg.wait_for_timeout(60)
    pg.click('[data-act="qzend"]'); pg.wait_for_timeout(200)
    ok('End early shows the score so far', '0 of 1 right' in pg.inner_text('#content') and len(pg.evaluate(REV)) == 1)
    # Review grades count too
    pg.evaluate("localStorage.setItem('bref.review', JSON.stringify([{k:'x26-36.s1',ch:'s26',box:0,due:1,add:1}]))"); reload_to('#/review')
    before = pg.evaluate(QS).get('s26')
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(100); pg.click('[data-act="rvmiss"]'); pg.wait_for_timeout(150)
    after = pg.evaluate(QS).get('s26')
    ok('Review Missed it counts as a miss', after == {'a': before['a'] + 1, 'm': before['m'] + 1}, '%s -> %s' % (before, after))
    ok('Review links to the quiz', pg.locator('#content a[data-go="quiz"]').count() == 1)
    # layout at 390 px, four themes: quiz home (picker open), card with answer, end screen
    for name, js in [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
                     ('sepia', "document.documentElement.setAttribute('data-theme','sepia');document.documentElement.removeAttribute('data-tone')"),
                     ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
                     ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]:
        pg.evaluate("location.hash=''"); pg.wait_for_timeout(200); pg.evaluate("location.hash='#/quiz'"); pg.wait_for_timeout(300)
        if pg.locator('[data-act="qzhome"]').count(): pg.click('[data-act="qzhome"]'); pg.wait_for_timeout(150)
        pg.evaluate(js); pg.evaluate("document.querySelector('.qzpick').open=true")
        ok('no overflow quiz home %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        pg.screenshot(path='/home/claude/tests/f8_home_%s.png' % name)
        pg.click('[data-act="qzweak"]'); pg.wait_for_timeout(250); pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(100)
        ok('no overflow quiz card %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        pg.screenshot(path='/home/claude/tests/f8_card_%s.png' % name)
        pg.click('[data-act="qzmiss"]'); pg.wait_for_timeout(100); pg.click('[data-act="qzend"]'); pg.wait_for_timeout(150)
        ok('no overflow quiz end %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        pg.screenshot(path='/home/claude/tests/f8_end_%s.png' % name)
        pg.evaluate("location.hash=''"); pg.wait_for_timeout(300); pg.evaluate(js)
        ok('no overflow Home %s' % name, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
    ok('no console errors', not errs, '; '.join(errs[:3]))
    b.close()
fails = [n for n, c in res if not c]
print('%d/%d PASS' % (len(res) - len(fails), len(res)) + ('' if not fails else ' FAILED: ' + ', '.join(fails)))
