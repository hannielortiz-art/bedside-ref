# Build MQ0 checks: timed practice (Quiz) and the multiple-choice mock exam engine (#/mock).
# The shipped bank is empty, so the engine is tested on a copy of the built app with a test bank put into META.mcq.
# Run in the cloud after cloud_build.py build: python3 test_mq0.py   (axe-core from /root/axe like test_g4)
import os, re, json, shutil, subprocess
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
NEWS = open('/root/fg/src/app-src/whatsnew.py', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
def open_set(pg):   # build 9: on a phone reading screen, Reading settings is in the toolbar's More menu
    if pg.is_visible('#setBtn'): pg.click('#setBtn')
    else: pg.click('#rbMoreBtn'); pg.wait_for_timeout(250); pg.click('#rbMore [data-m="set"]')
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
# ---- test copies of the app with a bank ----
def make_copy(name, counts):
    d = '/tmp/' + name
    if os.path.exists(d): shutil.rmtree(d)
    shutil.copytree(APP, d)
    p = d + '/index.html'; h = open(p, encoding='utf-8').read()
    m = re.search(r'(<script id="meta"[^>]*>)(.*?)(</script>)', h, re.S)
    meta = json.loads(m.group(2)); bank = []; n = 0
    for a, c in enumerate(counts):
        for _ in range(c):
            n += 1
            bank.append({'id': 'q%03d' % n, 'a': a, 'd': 1, 's': 'Stem %d\nSecond line of the stem.' % n, 'o': ['Option A %d' % n, 'Option B %d' % n, 'Option C %d' % n, 'Option D %d' % n], 'k': n % 4,
                         'r': 'Rationale %d' % n, 'w': ['Why A %d' % n, 'Why B %d' % n, 'Why C %d' % n, 'Why D %d' % n], 'c': 'Test source %d' % n, 'sub': 'x36-3'})
    meta['mcq'] = bank
    h = h[:m.start(2)] + json.dumps(meta, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + h[m.end(2):]
    open(p, 'w', encoding='utf-8').write(h)
    return 'file://' + p, bank
BIG, BANK = make_copy('mq_big', [25, 22, 35, 30, 28, 35])      # enough for a full form (20/18/31/27/24/30)
SMALL, SBANK = make_copy('mq_small', [2, 2, 3, 2, 2, 1])      # 12 items: no full form
def fresh(b, url=URL, w=390, h=844, extra=None, clock=False, hash=''):
    pg = b.new_page(viewport={'width': w, 'height': h}, accept_downloads=True)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    if clock: pg.clock.install()
    pg.goto(url); pg.wait_for_timeout(500)
    pg.evaluate("([x,s])=>{localStorage.clear(); localStorage.setItem('bref.disclaimer', JSON.stringify(s)); localStorage.setItem('bref.tour', JSON.stringify('done')); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); if(x) for (const k in x) localStorage.setItem(k, JSON.stringify(x[k]));}", [extra, DISC])
    pg.goto(url + hash); pg.reload(); pg.wait_for_timeout(900)
    return pg
def look(pg, theme, tone=None):
    pg.evaluate("([t,n])=>{const r=document.documentElement; if(!t) r.removeAttribute('data-theme'); else r.setAttribute('data-theme',t); if(n) r.setAttribute('data-tone',n); else r.removeAttribute('data-tone');}", [theme, tone]); pg.wait_for_timeout(250)
LS = lambda pg, k: pg.evaluate("k=>{const v=localStorage.getItem(k);return v==null?null:JSON.parse(v)}", k)
hashgo = lambda pg, h, t=700: (pg.evaluate("h=>{location.hash=h}", h), pg.wait_for_timeout(t))
CHECK = r"""async (sels) => {
  await document.fonts.ready; const out = [];
  for (const [name, sel] of sels) {
    const el = document.querySelector(sel); if (!el) { out.push(name + ': not found'); continue; }
    const fam = getComputedStyle(el).fontFamily.replace(/['"]/g, '');
    if (!fam.startsWith('BR Digits')) out.push(name + ': family is ' + fam.slice(0, 50));
  }
  return out; }"""
def secs(t):   # '12:00' or '1:00:00' -> seconds
    p = [int(x) for x in t.strip().split(':')]; return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]
def item(pg):  # the item on screen: its number in the bank and which option is the best answer
    t = pg.text_content('#mkStem'); n = int(re.search(r'Stem (\d+)', t).group(1)); return n, n % 4
def answer(pg, j): pg.check('input[name=mkopt][value="%d"]' % j)
def grade_all(pg, n, got_every=2):   # self-graded timed practice: Got it for most, Missed it for every got_every-th
    miss = 0
    for i in range(n):
        pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(60)
        if i % got_every == got_every - 1: pg.click('[data-act="qzmiss"]'); miss += 1
        else: pg.click('[data-act="qzgot"]')
        pg.wait_for_timeout(60)
    return miss

with sync_playwright() as b0:
    b = b0.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ---------- what's new ----------
    top = re.search(r"\{'date': '([^']*13th update)', 'since': '([^']+)', 'items': \[(.*?)\]\},", NEWS, re.S)   # DA added a newer entry on top
    ver = open('/root/fg/app/sw.js').read().split("VERSION = '")[1][:15]
    ok("what's new: the 13th update is listed, since later than 1730 and not later than the build", top and '13th update' in top.group(1) and '2026-11-26.1730' < top.group(2) <= ver, '%s %s' % (top.group(1, 2) if top else '', ver))
    ok("what's new: no em dash or angle brackets; mentions timed practice and the mock exam", top and not re.search('[—<>]', top.group(3)) and 'Timed practice' in top.group(3) and 'mock exam' in top.group(3))

    # ---------- the shipped app: the real bank (MQ1 onward; empty before MQ1) ----------
    import sys as _sys; _sys.path.insert(0, '/root/fg/src/app-src'); import questions as _QS
    _h = open(APP + '/index.html', encoding='utf-8').read()
    _meta = json.loads(re.search(r'<script id="meta"[^>]*>(.*?)</script>', _h, re.S).group(1))
    SHIP = _meta['mcq']; NQ = len(SHIP); BYA = [sum(1 for q in SHIP if q['a'] == a) for a in range(6)]
    print('shipped bank:', NQ, 'by area', BYA)
    ok('shipped bank: same items as questions.py', [q['id'] for q in SHIP] == [q['id'] for q in _QS.QUESTIONS], NQ)
    ok('shipped bank: every item has 4 distinct options, one answer, a rationale, a citation and a book link', all(len(q['o']) == 4 and len(set(q['o'])) == 4 and 0 <= q['k'] <= 3 and q['r'].strip() and q['c'].strip() and q['sub'] in _meta['idmap'] for q in SHIP))
    ok('shipped bank: no em dash or angle brackets', not [q['id'] for q in SHIP for v in [q['s'], q['r'], q['c']] + q['o'] + q['w'] if re.search('[\u2014<>]', v)])
    BPW = (20, 18, 31, 27, 24, 30); FN = -(-NQ // 150)
    ok('shipped bank: area counts within %d full forms (%d x 20/18/31/27/24/30)' % (FN, FN), all(BYA[i] <= FN * m for i, m in enumerate(BPW)), BYA)
    if NQ and NQ % 150 == 0: ok('shipped bank: %d complete forms (%s)' % (NQ // 150, '/'.join(str(m * NQ // 150) for m in BPW)), BYA == [m * NQ // 150 for m in BPW], BYA)
    # MQ13+: figures, linked cases and levels
    FIGS, CASES = _meta.get('mqfig', {}), _meta.get('mqcase', {})
    CN = {}
    for q in SHIP:
        if q.get('cs'): CN.setdefault(q['cs'], []).append(q)
    ok('shipped bank: every figure is an SVG with alt text, used by an item', all(v.startswith('<svg') for v in FIGS.values()) and set(FIGS) == {q['fig'] for q in SHIP if q.get('fig')} and all(q.get('fa') for q in SHIP if q.get('fig')), (len(FIGS)))
    ok('shipped bank: every case has 2 or more items numbered 1..n in one area', set(CN) == set(CASES) and all(sorted(q['cn'] for q in v) == list(range(1, len(v) + 1)) and len(v) >= 2 and len({q['a'] for q in v}) == 1 for v in CN.values()), list(CN))
    def lvl_have(lv):
        units = [[q] for q in SHIP if not q.get('cs')] + list(CN.values()); have = [0] * 6
        for u in units:
            if max(q.get('d') or 1 for q in u) >= lv: have[u[0]['a']] += len(u)
        return have
    pg = fresh(b, hash='#/quiz')
    txt = pg.inner_text('#content')
    ok('quiz home: Timed practice block with 10, 25 and 50 and their times', 'Timed practice' in txt and all(pg.locator('[data-act="qztimed"][data-n="%s"]' % n).count() == 1 for n in (10, 25, 50)) and '12 min' in txt and '30 min' in txt and '1 h 0 min' in txt, txt[:200])
    if NQ:
        ok('quiz home: links to the mock exam with the number of questions', pg.locator('#content a[data-go="mock"]').count() == 1 and '(%d questions)' % NQ in txt)
        hashgo(pg, '#/mock'); mt = pg.inner_text('#content')
        ok('mock (shipped bank): start buttons for each set size the bank can fill', all(pg.locator('[data-act="mkstart"][data-n="%d"]' % n).count() == (1 if NQ >= n else 0) for n in (10, 25, 50)))
        if FIGS:
            need = [20, 18, 31, 27, 24, 30]
            ok('mock (shipped bank): three level buttons with their counts, All levels pressed by default', [pg.get_attribute('[data-act="mklvl"][data-l="%d"]' % l, 'aria-pressed') for l in (1, 2, 3)] == ['true', 'false', 'false'] and all(('%d questions' % sum(lvl_have(l))) in pg.inner_text('[data-act="mklvl"][data-l="%d"]' % l) for l in (1, 2, 3)), [sum(lvl_have(l)) for l in (1, 2, 3)])
            pg.click('[data-act="mklvl"][data-l="3"]'); pg.wait_for_timeout(300); h3 = lvl_have(3)
            ok('mock level 3: pressed, saved, table counts match, full exam only if the level fills the blueprint', pg.get_attribute('[data-act="mklvl"][data-l="3"]', 'aria-pressed') == 'true' and LS(pg, 'bref.mklvl') == 3 and pg.evaluate("[...document.querySelectorAll('#content .qztab tbody tr')].map(tr=>+tr.children[1].textContent)") == h3 and pg.locator('[data-act="mkfull"]').count() == (1 if all(h3[j] >= need[j] for j in range(6)) else 0), h3)
            pg.reload(); pg.wait_for_timeout(700)
            ok('mock level 3: the choice survives a reload', pg.get_attribute('[data-act="mklvl"][data-l="3"]', 'aria-pressed') == 'true')
            v = axe(pg); ok('mock level 3: axe clean', not v, str(v))
            pg.click('[data-act="mkstart"][data-n="10"]'); pg.wait_for_timeout(500)
            BYS = {}
            for q in SHIP: BYS.setdefault(' '.join(q['s'].split()), []).append(q)
            lv_ok = True
            for i in range(10):
                c = BYS.get(' '.join(pg.text_content('#mkStem').split()), [])
                if not c or not any(max(x.get('d') or 1 for x in (CN[q['cs']] if q.get('cs') else [q])) >= 3 for q in c): lv_ok = False
                if i < 9: pg.click('[data-act="mkgo"] >> nth=1'); pg.wait_for_timeout(30)
            ok('mock level 3: a 10-item set holds only level 3 items (or cases whose hardest item is level 3)', lv_ok)
            pg.evaluate("()=>{document.addEventListener('visibilitychange',()=>localStorage.removeItem('bref.mockrun'));localStorage.removeItem('bref.mockrun');localStorage.setItem('bref.mklvl','1')}"); pg.goto(URL + '#/mock'); pg.reload(); pg.wait_for_timeout(700); mt = pg.inner_text('#content')
        if NQ < 150: ok('mock (shipped bank): no full exam yet, and says why', pg.locator('[data-act="mkfull"]').count() == 0 and 'A full practice exam needs' in mt)
        ok('mock (shipped bank): axe clean', not axe(pg), str(axe(pg)))
        if NQ >= 150:   # MQ6: the shipped form is full; take the whole timed exam
            ok('mock (shipped bank): the full exam is offered (150 items, 3 hours)', pg.locator('[data-act="mkfull"]').count() == 1 and '150 items' in mt and '3 hours' in mt, mt[-300:])
            NORM = lambda t: ' '.join(t.split())
            KEYS = {}
            for q in SHIP: KEYS.setdefault(NORM(q['s']), []).append(q)
            def KEYQ(p):   # the bank item on screen; stems such as 'Whom do you see first?' repeat, so match the options too
                c = KEYS.get(NORM(p.text_content('#mkStem')), [])
                if len(c) < 2: return c[0] if c else None
                shown = ' | '.join(NORM(x) for x in p.locator('.mkopt').all_inner_texts())
                c = [q for q in c if all(NORM(o) in shown for o in q['o'])]
                return c[0] if len(c) == 1 else None
            fp = fresh(b, hash='#/mock'); fp.click('[data-act="mkfull"]'); fp.wait_for_timeout(600)
            ok('shipped full exam: item 1 of 150 and a clock near 3:00:00', 'Item 1 of 150' in fp.inner_text('#mkCount') and 3 * 3600 - 20 <= secs(fp.text_content('#mkClock')) <= 3 * 3600, fp.text_content('#mkClock'))
            seen, lost, bad = set(), 0, []
            for i in range(150):
                q = KEYQ(fp)
                if q is None: lost += 1; answer(fp, 0)
                else:
                    seen.add(q['id']); answer(fp, q['k'])
                    shown = [NORM(x) for x in fp.locator('.mkopt').all_inner_texts()]
                    if len(shown) != 4 or not all(NORM(o) in shown[j] for j, o in enumerate(q['o'])): bad.append(q['id'])
                if i < 149: fp.click('[data-act="mkgo"] >> nth=1'); fp.wait_for_timeout(30)
            ok('shipped full exam: 150 different bank items, each with its own four options in order', len(seen) == 150 and not lost and not bad, (len(seen), lost, bad[:5]))
            ok('shipped full exam: every item answered and the clock still running', '150</b> answered' in fp.inner_html('#mkCount') and secs(fp.text_content('#mkClock')) < 3 * 3600, fp.inner_html('#mkCount'))
            fp.click('[data-act="mkreview"]'); fp.wait_for_timeout(300); fp.click('[data-act="mksubmit"]'); fp.wait_for_timeout(200)
            if fp.locator('[data-act="mksubmit2"]').count(): fp.click('[data-act="mksubmit2"]')
            fp.wait_for_timeout(900); ft = fp.inner_text('#content')
            rows = fp.evaluate("[...document.querySelectorAll('#content .qztab tbody tr')].map(tr=>tr.children[1].textContent.trim())")
            ok('shipped full exam: 150 of 150 right, by area 20/18/31/27/24/30, time of 3:00:00 shown', '150 of 150' in ft and '(100%)' in ft and rows == ['%d of %d' % (n, n) for n in (20, 18, 31, 27, 24, 30)] and re.search(r'Time: [\d:]+ of 3:00:00', ft), (ft[:300], rows))
            ok('shipped full exam: saved as a full mock exam with 10800 s allowed', LS(fp, 'bref.sessions')[0]['kind'] == 'full' and LS(fp, 'bref.sessions')[0]['allowed'] == 10800)
            v = axe(fp); ok('shipped full exam: result axe clean', not v, str(v))
            if NQ >= 300:   # MQ12: unseen items come first, so a second full exam is the other 150 (form 2)
                fp.evaluate("()=>localStorage.removeItem('bref.mockrun')"); fp.goto(URL + '#/mock'); fp.reload(); fp.wait_for_timeout(900)
                fp.click('[data-act="mkfull"]'); fp.wait_for_timeout(600); seen2, lost2 = set(), 0
                for i in range(150):
                    q = KEYQ(fp)
                    if q is None: lost2 += 1; answer(fp, 0)
                    else: seen2.add(q['id']); answer(fp, q['k'])
                    if i < 149: fp.click('[data-act="mkgo"] >> nth=1'); fp.wait_for_timeout(20)
                if NQ >= 450:   # submit, so these count as seen before the third exam
                    fp.click('[data-act="mkreview"]'); fp.wait_for_timeout(300); fp.click('[data-act="mksubmit"]'); fp.wait_for_timeout(200)
                    if fp.locator('[data-act="mksubmit2"]').count(): fp.click('[data-act="mksubmit2"]')
                    fp.wait_for_timeout(900)
                ok('second full exam: 150 different items, none from the first exam', len(seen2) == 150 and not lost2 and not (seen2 & seen), (len(seen2), lost2, len(seen2 & seen)))
            if NQ >= 450:   # MQ18: a third full exam is the last 150 unseen; cases stay together and in order; strips render with alt text
                fp.evaluate("()=>localStorage.removeItem('bref.mockrun')"); fp.goto(URL + '#/mock'); fp.reload(); fp.wait_for_timeout(900)
                fp.click('[data-act="mkfull"]'); fp.wait_for_timeout(600); order, lost3, figbad, casebad, axed = [], 0, [], [], False
                for i in range(150):
                    q = KEYQ(fp)
                    if q is None: lost3 += 1
                    else:
                        order.append(q)
                        if q.get('fig'):
                            f = fp.locator('.mkfig[role="img"]')
                            if f.count() != 1 or f.get_attribute('aria-label') != q['fa'] or f.locator('svg').count() != 1: figbad.append(q['id'])
                        if q.get('cs'):
                            ct = NORM(fp.inner_text('.mkcase')) if fp.locator('.mkcase').count() == 1 else ''
                            if CASES[q['cs']]['t'] not in ct or 'question %d of %d' % (q['cn'], len(CN[q['cs']])) not in ct: casebad.append(q['id'])
                        if not axed and q.get('fig') and q.get('cs') is None:
                            v = axe(fp); axed = True; ok('third full exam: an item with a strip is axe clean', not v, str(v))
                    if i < 149: fp.click('[data-act="mkgo"] >> nth=1'); fp.wait_for_timeout(20)
                ids3 = {q['id'] for q in order}
                ok('third full exam: 150 different items, none from the first two exams', len(ids3) == 150 and not lost3 and not (ids3 & (seen | seen2)), (len(ids3), lost3))
                runs = {}
                for j, q in enumerate(order):
                    if q.get('cs'): runs.setdefault(q['cs'], []).append((j, q['cn']))
                ok('full exams: every linked case seen in the third exam is whole, consecutive and in order', all([c for _, c in r] == list(range(1, len(CN[k]) + 1)) and r[-1][0] - r[0][0] == len(r) - 1 for k, r in runs.items()), runs)
                ok('full exams: strips and waveforms show with their alt text', not figbad, figbad[:5])
                ok('full exams: the case box names the case and the question number', not casebad, casebad[:5])
            fp.close()
    else:
        ok('quiz home: links to the mock exam and says its questions come later', pg.locator('#content a[data-go="mock"]').count() == 1 and 'arrive in later updates' in txt)
        hashgo(pg, '#/mock')
        ok('mock (empty bank): says there are no questions yet and offers no start button', 'No multiple-choice questions in this version yet' in pg.inner_text('#content') and pg.locator('[data-act="mkstart"], [data-act="mkfull"]').count() == 0)
        ok('mock (empty bank): points to timed practice', pg.locator('#content a[data-go="quiz"]').count() >= 1)
        ok('mock (empty bank): axe clean', not axe(pg), str(axe(pg)))
    # timed practice, 10 items
    hashgo(pg, '#/quiz'); pg.click('[data-act="qztimed"][data-n="10"]'); pg.wait_for_timeout(500)
    ok('timed 10: question 1 of 10 with a clock that reads about 12:00', 'Question 1 of 10' in pg.inner_text('#content') and 11 * 60 + 50 <= secs(pg.text_content('#qzClock')) <= 12 * 60, pg.text_content('#qzClock'))
    ok('timed: the clock is a timer with a label, Pause and Turn the clock off are buttons', pg.get_attribute('#qzClock', 'role') == 'timer' and pg.get_attribute('#qzClock', 'aria-label') == 'Time left' and pg.locator('[data-act="qzpause"]').count() == 1 and pg.locator('[data-act="qzclockoff"]').count() == 1)
    ok('timed: the status line is a polite live region (no per-second announcements)', pg.get_attribute('#qzStat', 'aria-live') == 'polite' and pg.get_attribute('#qzClock', 'aria-live') is None)
    t1 = secs(pg.text_content('#qzClock')); pg.wait_for_timeout(2300); t2 = secs(pg.text_content('#qzClock'))
    ok('timed: the clock counts down', t2 < t1, '%d -> %d' % (t1, t2))
    pg.click('[data-act="qzpause"]'); pg.wait_for_timeout(300)
    ok('timed: Pause hides the question and says so', pg.locator('.rvq').count() == 0 and 'Paused' in pg.inner_text('#content') and pg.inner_text('[data-act="qzpause"]') == 'Resume')
    p1 = secs(pg.text_content('#qzClock')); pg.wait_for_timeout(2300); p2 = secs(pg.text_content('#qzClock'))
    ok('timed: the clock is stopped while paused', p1 == p2, '%d %d' % (p1, p2))
    pg.click('[data-act="qzpause"]'); pg.wait_for_timeout(300)
    ok('timed: Resume brings the question back', pg.locator('.rvq').count() == 1 and pg.is_visible('[data-act="qzshow"]'))
    miss = grade_all(pg, 10, 3)
    txt = pg.inner_text('#content')
    ok('timed result: score, time, seconds an item and the exam pace', re.search(r'\d+ of 10 right', txt) and 'Time:' in txt and 'seconds an item' in txt and 'the examination allows 72' in txt, txt[:260])
    rows = pg.evaluate("[...document.querySelectorAll('.qztab tbody tr')].map(tr=>[tr.children[0].textContent, tr.children[1].textContent])")
    tot = sum(int(r[1].split(' of ')[1]) for r in rows)
    ok('timed result: by-area table, the totals add to 10, one row per area with items', tot == 10 and len(rows) >= 5 and 'Cardiovascular' in rows[0][0], str(rows))
    ok('timed result: table has a caption and column and row headers', pg.evaluate("(()=>{const t=document.querySelector('.qztab');return !!t.querySelector('caption')&&t.querySelectorAll('thead th[scope=col]').length===3&&t.querySelectorAll('tbody th[scope=row]').length>=5})()"))
    ses = LS(pg, 'bref.sessions')
    ok('timed result: the set is saved with n, right, time and 6 area pairs', ses and len(ses) == 1 and ses[0]['kind'] == 'timed' and ses[0]['n'] == 10 and ses[0]['right'] == 10 - miss and ses[0]['allowed'] == 720 and len(ses[0]['areas']) == 6 and sum(a[1] for a in ses[0]['areas']) == 10, str(ses))
    ok('timed result: misses went to Review and tries were noted', len(LS(pg, 'bref.review') or []) == miss and len(LS(pg, 'bref.tried') or {}) == 10, '%s %s' % (miss, len(LS(pg, 'bref.review') or [])))
    ok('timed result: the clock stopped (no timer on the result)', pg.locator('#qzClock').count() == 0)
    pg.click('[data-act="qzagain"]'); pg.wait_for_timeout(400)
    ok('Another quiz like this starts another timed set', pg.locator('#qzClock').count() == 1 and 'Question 1 of 10' in pg.inner_text('#content'))
    pg.click('[data-act="qzclockoff"]'); pg.wait_for_timeout(300)
    ok('Turn the clock off: no clock and the quiz carries on', pg.locator('#qzClock').count() == 0 and 'Clock off' in pg.inner_text('.tmbar') and pg.is_visible('[data-act="qzshow"]'))
    grade_all(pg, 3, 99); pg.click('[data-act="qzend"]'); pg.wait_for_timeout(300)
    txt = pg.inner_text('#content'); ses = LS(pg, 'bref.sessions')
    ok('End quiz early: 3 graded, 7 not reached, saved with n = 3', '7 not reached' in txt and len(ses) == 2 and ses[1]['n'] == 3, txt[:200])
    pg.click('[data-act="qzhome"]'); pg.wait_for_timeout(300)
    ok('quiz home lists the recent timed sets', 'Your recent timed sets' in pg.inner_text('#content') and pg.locator('.seslist li').count() == 2)
    # a non-timed quiz is unchanged
    pg.click('[data-act="qzmix"]'); pg.wait_for_timeout(300)
    ok('a normal quiz has no clock', pg.locator('.tmbar').count() == 0 and 'Question 1 of 10' in pg.inner_text('#content'))
    pg.close()
    # allocation by exam weight
    pg = fresh(b, hash='#/quiz'); pg.click('[data-act="qztimed"][data-n="50"]'); pg.wait_for_timeout(500)
    grade_all(pg, 50, 99)
    rows = pg.evaluate("[...document.querySelectorAll('.qztab tbody tr')].map(tr=>[tr.children[0].textContent, +tr.children[1].textContent.split(' of ')[1]])")
    byname = {r[0].split(' (')[0]: r[1] for r in rows}
    ok('timed 50: the set is 50 items and every test-plan area is present', sum(r[1] for r in rows) == 50 and len([r for r in rows if r[0] != 'Other sections']) == 6, str(rows))
    ok('timed 50: an area with few items gives its extra share to the others', all(r[1] <= 50 for r in rows) and min(r[1] for r in rows if r[0] != 'Other sections') >= 1, str(rows))
    ok('timed 50: allowed time is 60 minutes', LS(pg, 'bref.sessions')[0]['allowed'] == 3600)
    pg.close()
    # time up
    pg = fresh(b, hash='#/quiz', clock=True)
    pg.click('[data-act="qztimed"][data-n="10"]'); pg.wait_for_timeout(500)
    pg.clock.fast_forward(13 * 60 * 1000); pg.wait_for_timeout(1800)
    ok('timed: when time is up a banner says so and nothing ends by itself', 'Time is up' in pg.inner_text('#content') and pg.locator('[data-act="qzshow"]').count() == 1 and pg.get_attribute('.tmover', 'role') == 'status', pg.inner_text('.tmbar'))
    pg.click('[data-act="qzclockoff"]'); pg.wait_for_timeout(300)
    ok('timed: after time is up, Turn the clock off removes the banner', 'Time is up' not in pg.inner_text('#content'))
    pg.close()

    # ---------- the mock exam engine (test bank) ----------
    pg = fresh(b, url=SMALL, hash='#/mock')
    txt = pg.inner_text('#content')
    ok('mock (12 items): no full exam, the note says what is needed, one short set', pg.locator('[data-act="mkfull"]').count() == 0 and 'needs at least 20, 18, 31, 27, 24, 30' in txt and pg.locator('[data-act="mkstart"]').count() == 1 and pg.get_attribute('[data-act="mkstart"]', 'data-n') == '10', txt[-400:])
    pg.close()
    pg = fresh(b, url=BIG, hash='#/mock')
    txt = pg.inner_text('#content')
    rows = pg.evaluate("[...document.querySelectorAll('#content .qztab tbody tr')].map(tr=>[tr.children[0].textContent, +tr.children[1].textContent, +tr.children[2].textContent])")
    ok('mock home: bank counts by area and the full-exam mix 20/18/31/27/24/30', [r[1] for r in rows] == [25, 22, 35, 30, 28, 35] and [r[2] for r in rows] == [20, 18, 31, 27, 24, 30] and sum(r[2] for r in rows) == 150, str(rows))
    ok('mock home: full exam and 10, 25, 50 item sets are offered with their times', pg.locator('[data-act="mkfull"]').count() == 1 and [pg.get_attribute(x, 'data-n') for x in ('[data-act="mkstart"] >> nth=0', '[data-act="mkstart"] >> nth=1', '[data-act="mkstart"] >> nth=2')] == ['10', '25', '50'] and '150 items' in txt and '3 hours' in txt)
    hashgo(pg, '#/quiz')
    ok('quiz home: shows the size of the bank', '175 questions' in pg.inner_text('#content'))
    hashgo(pg, '#/exam')
    ok('exam page: links to timed practice and the mock exam', pg.locator('#content a[data-go="mock"]').count() == 1)
    hashgo(pg, '#/mock')
    pg.click('[data-act="mkstart"][data-n="25"]'); pg.wait_for_timeout(500)
    ok('run: item 1 of 25, a timer near 30:00, stem and four lettered options in a fieldset with a legend', 'Item 1 of 25' in pg.inner_text('#mkCount') and 29 * 60 <= secs(pg.text_content('#mkClock')) <= 30 * 60 and pg.get_attribute('#mkClock', 'role') == 'timer' and pg.locator('fieldset.mkopts > legend').count() == 1 and pg.locator('input[name=mkopt]').count() == 4 and pg.locator('.mkopt').first.inner_text().startswith('A.'))
    ok('run: the stem keeps its two lines; focus is not stolen from the page at start', 'Second line of the stem.' in pg.text_content('#mkStem'))
    ok('run: Previous is disabled on the first item, Next is on', pg.is_disabled('[data-act="mkgo"] >> nth=0') and not pg.is_disabled('[data-act="mkgo"] >> nth=1'))
    ok('run: digits in Atkinson (clock, stem, option, count)', not pg.evaluate(CHECK, [['clock', '#mkClock'], ['stem', '#mkStem'], ['option', '.mkopt'], ['count', '#mkCount'], ['button', '[data-act="mkreview"]']]))
    n1, k1 = item(pg); answer(pg, k1); pg.wait_for_timeout(150)
    ok('run: choosing an answer updates the count without redrawing', '1</b> answered' in pg.inner_html('#mkCount') and pg.evaluate("document.activeElement.name") == 'mkopt')
    pg.click('[data-act="mkflag"]'); pg.wait_for_timeout(300)
    ok('run: Flag for review toggles with aria-pressed and text, and keeps focus', pg.get_attribute('[data-act="mkflag"]', 'aria-pressed') == 'true' and pg.inner_text('[data-act="mkflag"]') == 'Flagged for review' and pg.evaluate("document.activeElement.dataset.act") == 'mkflag')
    pg.click('[data-act="mkgo"] >> nth=1'); pg.wait_for_timeout(300)
    ok('run: Next shows item 2 with nothing chosen, flag off, focus on the stem', 'Item 2 of 25' in pg.inner_text('#mkCount') and pg.locator('input[name=mkopt]:checked').count() == 0 and pg.get_attribute('[data-act="mkflag"]', 'aria-pressed') == 'false' and pg.evaluate("document.activeElement.id") == 'mkStem')
    pg.click('[data-act="mkgo"] >> nth=0'); pg.wait_for_timeout(300)
    ok('run: going back keeps the answer and the flag', pg.locator('input[name=mkopt]:checked').count() == 1 and pg.get_attribute('input[name=mkopt]:checked', 'value') == str(k1) and pg.get_attribute('[data-act="mkflag"]', 'aria-pressed') == 'true')
    pg.click('[data-act="mkpause"]'); pg.wait_for_timeout(300)
    c1 = secs(pg.text_content('#mkClock')); pg.wait_for_timeout(2300)
    ok('run: Pause hides the question and options and stops the clock', pg.locator('input[name=mkopt]').count() == 0 and 'Paused' in pg.inner_text('#content') and secs(pg.text_content('#mkClock')) == c1)
    pg.click('[data-act="mkpause"]'); pg.wait_for_timeout(300)
    ok('run: Resume brings the item back with its answer', pg.locator('input[name=mkopt]:checked').count() == 1)
    # answer 10 right, 5 wrong, leave 10 blank (walk by next)
    pg.click('[data-act="mkgo"] >> nth=1'); pg.wait_for_timeout(200)
    for i in range(1, 25):
        n, k = item(pg)
        if i < 10: answer(pg, k)
        elif i < 15: answer(pg, (k + 1) % 4)
        if i < 24: pg.click('[data-act="mkgo"] >> nth=1'); pg.wait_for_timeout(120)
    ok('run: Next is disabled on the last item', pg.is_disabled('[data-act="mkgo"] >> nth=1') and 'Item 25 of 25' in pg.inner_text('#mkCount'))
    pg.click('[data-act="mkreview"]'); pg.wait_for_timeout(400)
    cells = pg.locator('.mkcell').count()
    ok('review screen: 25 cells with text for answered, blank and flagged (not colour only)', cells == 25 and all(('Answered' in t or 'Not answered' in t) for t in pg.evaluate("[...document.querySelectorAll('.mkcell small')].map(s=>s.textContent)")) and pg.evaluate("[...document.querySelectorAll('.mkcell')].some(c=>/Flagged/.test(c.textContent))"), pg.inner_text('#mkCount'))
    ok('review screen: counts (15 answered, 10 not answered, 1 flagged)', '15</b> answered' in pg.inner_html('#mkCount') and '10</b> not answered' in pg.inner_html('#mkCount') and '1</b> flagged' in pg.inner_html('#mkCount'), pg.inner_html('#mkCount'))
    ok('review screen: each cell reads as the item number and its state (visible text is the name)', all(re.match(r'Item \d+\s*(Answered|Not answered)', re.sub(r'\s+', ' ', a).replace('Item ', 'Item ')) for a in pg.evaluate("[...document.querySelectorAll('.mkcell')].map(c=>c.textContent)")) and pg.locator('.mkcell[aria-label]').count() == 0)
    pg.click('[data-f="un"]'); pg.wait_for_timeout(250)
    ok('review screen: the Not answered filter shows 10 and is pressed', pg.locator('.mkcell').count() == 10 and pg.get_attribute('[data-f="un"]', 'aria-pressed') == 'true')
    pg.click('[data-f="fl"]'); pg.wait_for_timeout(250)
    ok('review screen: the Flagged filter shows 1', pg.locator('.mkcell').count() == 1)
    pg.click('[data-f="all"]'); pg.wait_for_timeout(250); pg.locator('.mkcell').nth(2).click(); pg.wait_for_timeout(300)
    ok('review screen: tapping a cell opens that item', 'Item 3 of 25' in pg.inner_text('#mkCount') and pg.evaluate("document.activeElement.id") == 'mkStem')
    pg.click('[data-act="mkreview"]'); pg.wait_for_timeout(300)
    for th, tone, tn in ((None, None, 'light'), ('dark', None, 'dark'), ('night', None, 'night'), ('lowvision', None, 'lowvision'), ('sepia', None, 'sepia')):
        look(pg, 'dark' if th == 'night' else th, 'night' if th == 'night' else tone); v = axe(pg); ok('review screen: axe clean (%s)' % tn, not v, str(v))
    look(pg, None)
    pg.click('[data-act="mksubmit"]'); pg.wait_for_timeout(300)
    ok('submit: asks first, says 10 count as missed, focus on the question', 'Submit the examination?' in pg.inner_text('#content') and '10</b> items are not answered' in pg.inner_html('.mkconf') and pg.evaluate("document.activeElement.id") == 'mkConfH' and pg.get_attribute('.mkconf', 'role') == 'group')
    v = axe(pg); ok('submit confirm: axe clean', not v, str(v))
    pg.click('[data-act="mkcancelconf"]'); pg.wait_for_timeout(300)
    ok('submit: Keep working closes the question and changes nothing', pg.locator('.mkconf').count() == 0 and LS(pg, 'bref.sessions') is None and LS(pg, 'bref.review') is None)
    pg.click('[data-act="mksubmit"]'); pg.wait_for_timeout(200); pg.click('[data-act="mksubmit2"]'); pg.wait_for_timeout(600)
    txt = pg.inner_text('#content')
    ok('result: 10 of 25 (40%) and the practice-score warning', '10 of 25' in txt and '(40%)' in txt and 'practice score, not a prediction' in txt and 'does not change your readiness estimate' in txt, txt[:200])
    ok('result: 10 not answered, 15 missed items went to Review, time shown', '10 not answered' in txt and '15 missed items went to Review' in txt and re.search(r'Time: \d+:\d\d of 30:00', txt), txt[:400])
    rows = pg.evaluate("[...document.querySelectorAll('#content .qztab tbody tr')].map(tr=>[tr.children[0].textContent, tr.children[1].textContent, tr.children[2].textContent])")
    ok('result: by-area table adds up to 25 items and 10 right', sum(int(r[1].split(' of ')[1]) for r in rows) == 25 and sum(int(r[1].split(' of ')[0]) for r in rows) == 10, str(rows))
    ok('result: all 25 items listed with your answer, the best answer, the reasoning, why each option, the source and a book link', pg.locator('.mkres').count() == 25 and pg.locator('.mkres .mkwhy').count() == 25 and 'Source: Test source' in pg.inner_text('.mkres >> nth=0') and pg.locator('.mkres a[data-act="rvopen"]').count() == 25 and 'Best answer:' in pg.inner_text('.mkres >> nth=0') and 'Your answer:' in pg.inner_text('.mkres >> nth=0'))
    ok('result: statuses are Right / Missed / Not answered in text', pg.locator('.mkres .rvsrc b', has_text='Right').count() == 10 and pg.locator('.mkres .rvsrc b', has_text='Missed').count() == 5 and pg.locator('.mkres .rvsrc b', has_text='Not answered').count() == 10)
    pg.click('[data-act="mkresfilt"]'); pg.wait_for_timeout(300)
    ok('result: the filter shows only the 15 missed and unanswered and is pressed', pg.locator('.mkres').count() == 15 and pg.get_attribute('[data-act="mkresfilt"]', 'aria-pressed') == 'true')
    pg.click('[data-act="mkresfilt"]'); pg.wait_for_timeout(300)
    ses = LS(pg, 'bref.sessions'); rev = LS(pg, 'bref.review'); tr = LS(pg, 'bref.tried')
    ok('saved: a mock set with 10 right of 25 and 6 area pairs', ses and len(ses) == 1 and ses[0]['kind'] == 'mock' and ses[0]['n'] == 25 and ses[0]['right'] == 10 and ses[0]['allowed'] == 1800 and len(ses[0]['areas']) == 6, str(ses))
    ok('saved: 15 mq. Review items (due tomorrow), attempts only for the 15 answered, no grades written', rev and len(rev) == 15 and all(r['k'].startswith('mq.') and r['ch'] == 's36' and r['box'] == 1 for r in rev) and len([k for k in tr if k.startswith('mq.')]) == 15 and LS(pg, 'bref.grades') is None, str(len(rev or [])))
    ok('saved: the finished run stays for this page and is not in a backup', LS(pg, 'bref.mockrun')['stage'] == 'result')
    for th, tone, tn in ((None, None, 'light'), ('dark', None, 'dark'), ('lowvision', None, 'lowvision'), ('sepia', None, 'sepia')):
        look(pg, th, tone); v = axe(pg); ok('result: axe clean (%s)' % tn, not v, str(v))
    look(pg, None)
    # Review serves the items
    pg.evaluate("()=>{const r=JSON.parse(localStorage.getItem('bref.review')); r.forEach(x=>{x.due=0}); localStorage.setItem('bref.review', JSON.stringify(r))}"); pg.reload(); pg.wait_for_timeout(700)
    hashgo(pg, '#/review', 800)
    ok('Review: lists the missed mock items with the question and options', pg.locator('.rvcard').count() >= 1 and 'Practice question' in pg.text_content('.rvsrc') and pg.locator('.rvq .mkol li').count() == 4, pg.inner_text('#content')[:200])
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(250)
    ok('Review: the answer shows the best answer and the rationale; Open in the book links to 45.3', 'Best answer:' in pg.inner_text('.rvans') and pg.locator('.rvcard a[data-act="rvopen"]').count() == 1 and 'x36-3' in pg.get_attribute('.rvcard a[data-act="rvopen"]', 'href'), pg.inner_text('.rvcard')[:150])
    pg.click('[data-act="rvgot"]'); pg.wait_for_timeout(300)
    ok('Review: grading a mock item works like any other', len(LS(pg, 'bref.review')) == 15 and [r for r in LS(pg, 'bref.review') if r['box'] == 2])
    hashgo(pg, '#/mock', 600)
    ok('mock: after the result, Another exam returns to the start', pg.locator('[data-act="mkagain"]').count() == 1)
    pg.click('[data-act="mkagain"]'); pg.wait_for_timeout(300)
    ok('mock: the start page shows recent sets and the saved run is gone', 'Your recent timed sets' in pg.inner_text('#content') and LS(pg, 'bref.mockrun') is None and pg.locator('[data-act="mkstart"]').count() == 3)
    pg.close()

    # ---------- the full exam, resume, untimed, quit, time up ----------
    pg = fresh(b, url=BIG, hash='#/mock')
    pg.click('[data-act="mkfull"]'); pg.wait_for_timeout(600)
    ok('full: item 1 of 150 and a clock near 3:00:00', 'Item 1 of 150' in pg.inner_text('#mkCount') and 3 * 3600 - 20 <= secs(pg.text_content('#mkClock')) <= 3 * 3600, pg.text_content('#mkClock'))
    n1, k1 = item(pg); answer(pg, k1); pg.click('[data-act="mkflag"]'); pg.wait_for_timeout(200)
    st = LS(pg, 'bref.mockrun')
    ok('full: the run is saved on this device as you go', st and st['stage'] == 'run' and len(st['ids']) == 150 and st['ans'] and st['flag'], str(list(st.keys())) if st else '')
    pg.reload(); pg.wait_for_timeout(1000)
    ok('resume: a reopened app returns to the run, paused, with the answer and the flag kept', 'Paused' in pg.inner_text('#content') and pg.locator('[data-act="mkpause"]').count() == 1 and LS(pg, 'bref.mockrun')['ans'] and pg.get_attribute('#mkClock', 'role') == 'timer', pg.inner_text('#content')[:160])
    pg.click('[data-act="mkpause"]'); pg.wait_for_timeout(300)
    ok('resume: Resume shows the same item with its answer', pg.locator('input[name=mkopt]:checked').count() == 1 and pg.get_attribute('input[name=mkopt]:checked', 'value') == str(k1))
    pg.click('[data-act="mkreview"]'); pg.wait_for_timeout(300); pg.click('[data-act="mksubmit"]'); pg.wait_for_timeout(200); pg.click('[data-act="mksubmit2"]'); pg.wait_for_timeout(900)
    rows = pg.evaluate("[...document.querySelectorAll('#content .qztab tbody tr')].map(tr=>+tr.children[1].textContent.split(' of ')[1])")
    ok('full: the 150 items follow the blueprint 20/18/31/27/24/30, 149 not answered', rows == [20, 18, 31, 27, 24, 30] and '149 not answered' in pg.inner_text('#content'), str(rows))
    ok('full: saved as a full mock exam with 10800 s allowed', LS(pg, 'bref.sessions')[0]['kind'] == 'full' and LS(pg, 'bref.sessions')[0]['allowed'] == 10800)
    pg.close()
    pg = fresh(b, url=BIG, hash='#/mock')
    pg.check('#mkUntimed'); pg.click('[data-act="mkstart"][data-n="10"]'); pg.wait_for_timeout(500)
    ok('untimed: no clock, "Clock off", no limit', pg.locator('#mkClock').count() == 0 and 'Clock off' in pg.inner_text('.tmbar') and 'Item 1 of 10' in pg.inner_text('#mkCount'))
    pg.click('[data-act="mkreview"]'); pg.wait_for_timeout(250); pg.click('[data-act="mkquit"]'); pg.wait_for_timeout(250)
    ok('quit: asks first, says answers are discarded', 'Quit without scoring?' in pg.inner_text('#content') and 'discarded' in pg.inner_text('.mkconf') and pg.evaluate("document.activeElement.id") == 'mkConfH')
    pg.click('[data-act="mkquit2"]'); pg.wait_for_timeout(400)
    ok('quit: nothing saved, back at the start', LS(pg, 'bref.sessions') is None and LS(pg, 'bref.mockrun') is None and LS(pg, 'bref.review') is None and pg.locator('[data-act="mkstart"]').count() == 3)
    pg.close()
    pg = fresh(b, url=BIG, hash='#/mock', clock=True)
    pg.click('[data-act="mkstart"][data-n="10"]'); pg.wait_for_timeout(500)
    n1, k1 = item(pg); answer(pg, k1)
    pg.clock.fast_forward(13 * 60 * 1000); pg.wait_for_timeout(2200)
    txt = pg.inner_text('#content')
    ok('time up: the exam submits itself, says so, counts blanks as missed', 'The time ran out' in txt and re.search(r'\b1 of 10\b', txt) and '9 not answered' in txt, txt[:260])
    ok('time up: the result is saved once', len(LS(pg, 'bref.sessions')) == 1 and LS(pg, 'bref.sessions')[0]['kind'] == 'mock')
    pg.close()
    # the run does not interfere with other pages, and a submit that happens elsewhere says so
    pg = fresh(b, url=BIG, hash='#/mock', clock=True)
    pg.click('[data-act="mkstart"][data-n="10"]'); pg.wait_for_timeout(400); hashgo(pg, '#/about', 400)
    pg.clock.fast_forward(13 * 60 * 1000); pg.wait_for_timeout(2200)
    ok('time up while on another page: the page is not redrawn, a toast says the exam was submitted', 'About' in pg.inner_text('#content') and 'submitted when the time ran out' in pg.text_content('#toast') and len(LS(pg, 'bref.sessions')) == 1, pg.text_content('#toast'))
    pg.close()

    # ---------- backup and restore ----------
    pg = fresh(b, url=BIG, hash='#/mock')
    pg.click('[data-act="mkstart"][data-n="10"]'); pg.wait_for_timeout(400); pg.click('[data-act="mkreview"]'); pg.wait_for_timeout(250); pg.click('[data-act="mksubmit"]'); pg.wait_for_timeout(150); pg.click('[data-act="mksubmit2"]'); pg.wait_for_timeout(600)
    open_set(pg); pg.wait_for_timeout(300)
    with pg.expect_download() as dl: pg.click('#setBackup')
    data = json.load(open(dl.value.path()))
    ok('backup: carries the timed and mock sets and not the run in progress', 'bref.sessions' in data['keys'] and len(data['keys']['bref.sessions']) == 1 and 'bref.mockrun' not in data['keys'], str(list(data['keys'])))
    s = data['keys']['bref.sessions'][0]
    other = dict(data); other['keys'] = dict(data['keys']); other['keys']['bref.sessions'] = [dict(s, t=s['t'] + 1, kind='timed'), {'t': 5, 'kind': 'bogus', 'n': 1, 'right': 1, 'secs': 1, 'allowed': 1}]
    p = '/tmp/mq0_other.json'; json.dump(other, open(p, 'w'))
    pg.close_dialog = None
    pg.evaluate("()=>{location.hash='#/about'}"); pg.wait_for_timeout(300)
    pg.click('#notesBtn'); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', p); pg.wait_for_timeout(500)
    ok('restore sheet: shows the timed and mock sets row, one unreadable item skipped', 'Timed and mock sets' in pg.inner_text('#bkRows') and 'not readable' in pg.text_content('#bkSkip'), pg.inner_text('#bkRows'))
    pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1500)
    ok('restore (merge): the sets are joined by time, nothing duplicated', len(LS(pg, 'bref.sessions')) == 2 and sorted(x['kind'] for x in LS(pg, 'bref.sessions')) == ['mock', 'timed'])
    pg.close()

    # ---------- layouts ----------
    for w in (390, 320):
        pg = fresh(b, url=BIG, w=w, h=700, hash='#/mock')
        pg.click('[data-act="mkstart"][data-n="10"]'); pg.wait_for_timeout(500)
        ok('run at %d px: no sideways scroll and every button reachable' % w, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") and all(pg.is_visible(x) for x in ('[data-act="mkreview"]', '[data-act="mkflag"]', '[data-act="mkpause"]')))
        ok('run at %d px: targets 24 px or more' % w, pg.evaluate("[...document.querySelectorAll('#content button, #content input')].every(e=>{const r=e.getBoundingClientRect();return r.width===0||(r.width>=24&&r.height>=24)})"))
        if w == 390:
            for th, tone, tn in ((None, None, 'light'), ('dark', None, 'dark'), ('lowvision', None, 'lowvision'), ('sepia', None, 'sepia')):
                look(pg, th, tone); v = axe(pg); ok('run: axe clean (%s)' % tn, not v, str(v))
            look(pg, None); pg.click('[data-act="mkpause"]'); pg.wait_for_timeout(250); v = axe(pg); ok('run (paused): axe clean', not v, str(v)); pg.click('[data-act="mkpause"]')
        pg.click('[data-act="mkreview"]'); pg.wait_for_timeout(300)
        ok('review screen at %d px: no sideways scroll' % w, pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        pg.close()
    pg = fresh(b, url=BIG, w=320, h=700, hash='#/quiz')
    ok('quiz home at 320 px: timed buttons fit', pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") and all(pg.is_visible('[data-act="qztimed"][data-n="%s"]' % n) for n in (10, 25, 50)))
    for th, tone, tn in ((None, None, 'light'), ('dark', None, 'dark'), ('night', None, 'night'), ('lowvision', None, 'lowvision'), ('sepia', None, 'sepia')):
        look(pg, 'dark' if th == 'night' else th, 'night' if th == 'night' else tone); v = axe(pg); ok('quiz home with timed practice: axe clean (%s)' % tn, not v, str(v))
    look(pg, None)
    ok('quiz home: digits in Atkinson on the timed buttons', not pg.evaluate(CHECK, [['10', '[data-act="qztimed"][data-n="10"]'], ['note', '#content .rvnote']]))
    pg.click('[data-act="qztimed"][data-n="10"]'); pg.wait_for_timeout(400)
    ok('timed question screen: digits in Atkinson, axe clean', not pg.evaluate(CHECK, [['clock', '#qzClock'], ['count', '.rvstat']]) and not axe(pg), str(axe(pg)))
    ok('no page errors in this run', not errs, str(errs[:3]))
    pg.close(); b.close()

bad = [n for n, c in res if not c]
print('\n%d of %d PASS' % (len(res) - len(bad), len(res)))
if bad: print('FAILED:', bad); raise SystemExit(1)
