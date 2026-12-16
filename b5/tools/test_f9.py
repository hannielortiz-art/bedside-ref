# F9 exam countdown and readiness estimate checks (Playwright, 390 px, four themes). Run in the cloud after cloud_build.py build: python3 test_f9.py
import json, re, html as H_
from playwright.sync_api import sync_playwright
URL = 'file:///root/fg/app/index.html'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
H = open('/root/fg/app/index.html').read()
M = json.loads(re.search(r'<script[^>]*id="meta"[^>]*>(.*?)</script>', H, re.S).group(1))
CHS = M['chapters']; IDX = {c['id']: i for i, c in enumerate(CHS)}
BYNUM = {str(c['num']): i for i, c in enumerate(CHS) if c['kind'] == 'sec' and c.get('num')}
# expected test-plan areas, read independently from the General source (45.3 table; names from the 47 headings by weight)
S = open('/root/fg/src/3_general_source.html', encoding='utf-8').read()
i = S.find('id="x36-3"'); t453 = S[i:S.find('</table>', i)]
s47 = S[S.find('id="s38"'):S.find('id="s39"')]
N47 = {m.group(3): H_.unescape(m.group(2)) for m in re.finditer(r'<h3 id="x38-\d">(\d+\.\d+) (.*?)(?: &mdash; | \()(\d+)%\)?</h3>', s47)}
T2 = re.compile(r'(\d{1,2})(?:\.(\d+))?(?:\s*(?:[–-]|to(?=\s*\d))\s*(\d{1,2})(?:\.(\d+))?)?')  # ED0: ranges read 'N to M'
AREAS = []
for row in re.findall(r'<tr>(.*?)</tr>', t453, re.S)[1:]:
    c = [H_.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
    w = int(re.search(r'\((\d+)%\)', c[0]).group(1)); chs = set(); subs = []
    for m in T2.finditer(c[1]):
        a_, b_, c_, d_ = m.groups()
        if b_ is None and c_: chs |= {str(x) for x in range(int(a_), int(c_) + 1)}
        elif b_ is None: chs.add(a_)
        else: subs.append((a_, int(b_), int(d_ or b_)))
    AREAS.append({'w': w, 'name': N47.get(str(w), c[0].split(' (')[0]), 'chs': chs, 'subs': subs})
SUBN = {}
for c in CHS:
    SUBN[c['id']] = (str(c.get('num') or ''), None)
    for x in c.get('subs') or []:
        mm = re.fullmatch(r'(\d+)\.(\d+)', x.get('num') or '')
        SUBN[x['id']] = (mm.group(1), int(mm.group(2))) if mm else (str(c.get('num') or ''), None)
def area_of(k):
    ch, mi = SUBN.get(re.match(r'^(.*?)\.[cs]\d+', k).group(1), ('', None))
    for j, a in enumerate(AREAS):
        if mi is not None and any(r[0] == ch and r[1] <= mi <= r[2] for r in a['subs']): return j
    for j, a in enumerate(AREAS):
        if ch in a['chs'] and not any(mi is not None and r[0] == ch and r[1] <= mi <= r[2] for aa in AREAS for r in aa['subs']): return j
    return -1
NSC = S.count('<div class="scen">'); NIT = 519 + NSC   # 519 Check yourself questions (518 until INS4 added 1, 515 until D6 added 3, 482 until HF1 added 3, 485 until HF2 added 5, 490 until AF1 added 5, 495 until AF2 added 5, 500 until D1 added 3, 503 until D2 added 3, 506 until D3 added 3, 509 until D4 added 6) + the book's scenarios (20 at F9, 32 from F11)
DAY = "Math.floor(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate()) / 864e5)"
ISO = "((n)=>{const d=new Date();d.setDate(d.getDate()+n);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})"
TRY = "JSON.parse(localStorage.getItem('bref.tried')||'{}')"
GR = "JSON.parse(localStorage.getItem('bref.grades')||'[]')"
def nooverflow(pg): return pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    def reload_to(h, ms=600):
        pg.evaluate("location.hash='%s'" % h); pg.reload(); pg.wait_for_timeout(ms)
        if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    def setdate(n):
        pg.evaluate("localStorage.setItem('bref.examdate', JSON.stringify(%s(%d)))" % (ISO, n))
    pg.goto(URL); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    ok('six test-plan areas in 45.3, weights 13 12 21 18 16 20, names from 47', [a['w'] for a in AREAS] == [13, 12, 21, 18, 16, 20] and sum(a['w'] for a in AREAS) == 100 and len(N47) == 6 and all(str(a['w']) in N47 for a in AREAS), str([(a['name'], a['w']) for a in AREAS]))
    ok('menu Exam countdown entry', pg.locator('.dlinks button[data-go="exam"]').count() == 1)
    ok('All level, no date: no exam block on Home', pg.locator('.home .examcd').count() == 0)
    pg.click('.lvlpick [data-v="ccrn"]'); pg.wait_for_timeout(300)
    kids = pg.evaluate("[...document.querySelector('.home').children].map(e=>e.className.split(' ')[0])")
    ok('CCRN prep: exam block first after the chooser', kids.index('examcd') == kids.index('lvlpick') + 1 and kids.index('examcd') < kids.index('lvllist'), str(kids))
    # build 5: the new look shows the countdown as the Today row under Start/Continue and hides the older block (Low vision keeps it)
    ok('CCRN prep, no date: Set your exam date', 'Set your examination date' in pg.text_content('.examcd') and 'CCRN date' in pg.inner_text('.nl-today') and not pg.is_visible('.home .examcd'))
    pg.click('.nl-today [data-go="exam"]'); pg.wait_for_timeout(400)
    ok('exam page', pg.evaluate('location.hash') == '#/exam' and 'CCRN examination countdown' in pg.inner_text('h2') and 'No examination date yet' in pg.inner_text('#content'))
    d45 = pg.evaluate(ISO + '(45)')
    pg.fill('#exDate', d45); pg.click('[data-act="exsave"]'); pg.wait_for_timeout(300)
    t = pg.inner_text('.exbox')
    ok('save: 45 days to go, about 6 weeks', '45 days to go' in t and 'about 6 weeks' in t, t[:80])
    ok('date saved on the device', pg.evaluate("JSON.parse(localStorage.getItem('bref.examdate'))") == d45)
    pg.fill('#exDate', ''); pg.click('[data-act="exsave"]'); pg.wait_for_timeout(200)
    ok('empty date is not saved', pg.evaluate("JSON.parse(localStorage.getItem('bref.examdate'))") == d45)
    for n, want in [(0, 'Today'), (1, 'Tomorrow'), (-3, 'has passed'), (13, '13 days to go')]:
        setdate(n); reload_to('#/exam', 400)
        ok('countdown %+d: %s' % (n, want), want in pg.inner_text('.exdays') and ('weeks' not in pg.inner_text('.exdays') if n == 13 else True))
    setdate(45); reload_to('', 600)
    ok('Home shows days (Today row) and readiness prompt', '45 days to CCRN' in pg.inner_text('.nl-today') and '45 days to go' in pg.text_content('.examcd') and 'grade 20 more practice questions' in pg.text_content('.examcd') and 'not a prediction of passing' in pg.text_content('.examcd'))
    pg.click('.lvlpick [data-v="all"]'); pg.wait_for_timeout(300)
    kids = pg.evaluate("[...document.querySelector('.home').children].map(e=>e.className.split(' ')[0])")
    ok('All level with a date: block right after tools (before pins)', 'examcd' in kids and kids.index('examcd') == kids.index('hometools') + 1, str(kids))
    pg.evaluate("localStorage.setItem('bref.pins', JSON.stringify([{id:'s25',t:1}]))"); reload_to('', 500)
    kids = pg.evaluate("[...document.querySelector('.home').children].map(e=>e.className.split(' ')[0])")
    ok('with a pin: tools, exam, pins', 'shelf' in kids and kids.index('hometools') < kids.index('examcd') < kids.index('shelf'), str(kids))
    pg.evaluate("localStorage.setItem('bref.pins', '[]')"); reload_to('', 500)
    for lv in ['newgrad', 'experienced']:
        pg.click('.lvlpick [data-v="%s"]' % lv); pg.wait_for_timeout(200)
        ok('%s level with a date shows the block' % lv, pg.locator('.home .examcd').count() == 1)
    pg.click('.lvlpick [data-v="ccrn"]'); pg.wait_for_timeout(200)
    reload_to('#/exam', 500)
    names = pg.evaluate("[...document.querySelectorAll('#content > .prow [data-act=qzdom]')].map(b=>[b.querySelector('.n').textContent, b.querySelector('b').textContent, b.querySelector('small').textContent])")
    ok('six area rows with weights and 47 names', [x[0] for x in names] == ['%d%%' % a['w'] for a in AREAS] and [x[1] for x in names] == [a['name'] for a in AREAS], str(names[:2]))
    # expected item counts per area from the Quiz index (keys and chapters)
    allitems = pg.evaluate("(()=>{const out=[];const CHx=JSON.parse(document.getElementById('meta').textContent).chapters;CHx.forEach((c,i)=>{const t=c.kind==='sec'&&document.getElementById('c'+i);if(!t)return;let sub=c.id;const ord={};t.content.querySelectorAll('h3[id], h4, div.scen').forEach(el=>{if(el.tagName==='H3'){sub=el.id;return;}const sc=el.tagName==='DIV';if(!sc&&!/^Check yourself/i.test(el.textContent))return;const tt=sub+(sc?'s':'c'),n=ord[tt]=(ord[tt]||0)+1,base=sub+'.'+(sc?'s':'c')+n;if(sc){if(el.querySelector('.scen-a'))out.push([base,i]);return;}let qs=null,has=false;for(let e=el.nextElementSibling;e&&!/^H[1-4]$/.test(e.tagName)&&!e.classList.contains('scen');e=e.nextElementSibling){const st=e.querySelector('strong');if(st&&/^Answers/.test(st.textContent.trim())){has=true;break;}if(!qs&&e.tagName==='OL')qs=e;}if(qs&&has)[...qs.children].forEach((x,k)=>out.push([base+'.'+(k+1),i]));});});return out;})()")
    ok('%d practice items' % NIT, len(allitems) == NIT, str(len(allitems)))
    exp_n = [sum(1 for k, i in allitems if area_of(k) == j) for j in range(len(AREAS))]
    got_n = [int(re.search(r'(\d+) practice item', x[2]).group(1)) for x in names]
    ok('items per area match the 45.3 map (one area each)', exp_n == got_n and all(n > 0 for n in got_n), '%s vs %s, none %d' % (exp_n, got_n, NIT - sum(exp_n)))
    ok('thin areas flagged (under 20 items)', all(('Few practice items here' in x[2]) == (n < 20) for x, n in zip(names, exp_n)))
    ok('items tried 0 of all, coverage 0%', ('0 of %d' % NIT) in pg.inner_text('table.extab') and '0%' in pg.inner_text('table.extab'))
    ok('score not shown before 20 grades', 'Not yet' in pg.inner_text('.exr'))
    ok('plain statement: does not predict passing', 'This does not predict whether you will pass.' in pg.inner_text('.exwarn'))
    facts = pg.inner_text('ul.exfacts')
    ok('exam facts as the handbook states them', '3-hour test of 150 multiple-choice items' in facts and '125 are scored' in facts and 'other 25' in facts and 'November 12, 2025' in facts and 'Clinical Judgment 80%' in facts and 'Professional Caring and Ethical Practice 20%' in facts)
    src = pg.inner_text('#xref-1')
    ok('handbook source listed', 'CCRN Exam Handbook - Direct Care' in src and 'November 2026' in src and 'ccrnexamhandbook.pdf' in src)
    ok('every fact cited to it', pg.locator('ul.exfacts sup.cite a[href="#xref-1"]').count() == 2)
    pg.click('ul.exfacts sup.cite a >> nth=0'); pg.wait_for_timeout(300)
    ok('citation link stays on the page', pg.evaluate('location.hash') == '#/exam')
    # area quiz: 47.2 Respiratory
    j = [a['w'] for a in AREAS].index(12)
    pg.click('#content > .prow [data-act="qzdom"][data-d="%d"]' % j); pg.wait_for_timeout(400)
    ok('area quiz opens on #/quiz', pg.evaluate('location.hash') == '#/quiz' and 'Question 1 of 10' in pg.inner_text('.rvstat'))
    chs = []; keys1 = []
    for n in range(10):
        chs.append(int(pg.get_attribute('[data-act="rvopen"]', 'data-ch')))
        pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(60)
        pg.click('[data-act="qzmiss"]' if n in (2, 6) else '[data-act="qzgot"]'); pg.wait_for_timeout(60)
    ok('all 10 from Respiratory sections', all(CHS[c]['num'] == '25' for c in chs), str(set(chs)))
    tr = pg.evaluate(TRY); keys1 = set(tr.keys())
    ok('tries saved per item (10 keys, 8 right)', len(tr) == 10 and sum(v['r'] for v in tr.values()) == 8 and all(v['a'] == 1 for v in tr.values()))
    ok('grades saved (10)', pg.evaluate(GR) == [1, 1, 0, 1, 1, 1, 0, 1, 1, 1])
    pg.click('[data-act="qzagain"]'); pg.wait_for_timeout(300)
    for n in range(10):
        pg.click('[data-act="qzshow"]'); pg.wait_for_timeout(50); pg.click('[data-act="qzgot"]'); pg.wait_for_timeout(50)
    tr = pg.evaluate(TRY)
    resp_n = exp_n[j]
    ok('next area quiz asks untried items first', len(tr) == 20 if resp_n >= 20 else len(tr) == resp_n, '%d keys, area has %d' % (len(tr), resp_n))
    # Review grade counts too
    pg.evaluate("localStorage.setItem('bref.review', JSON.stringify([{k:'x26-36.s1',ch:'s26',box:0,due:1,add:1}]))"); reload_to('#/review')
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(100); pg.click('[data-act="rvgot"]'); pg.wait_for_timeout(150)
    ok('Review grade recorded', pg.evaluate(TRY).get('x26-36.s1', {}).get('r') == 1 and len(pg.evaluate(GR)) == 21)
    # readiness number, checked against an independent calculation
    reload_to('#/exam', 500)
    tr = pg.evaluate(TRY); gr = pg.evaluate(GR); rv = [r['k'] for r in pg.evaluate("JSON.parse(localStorage.getItem('bref.review')||'[]')")]
    triedk = set(tr) | set(rv)
    cov = sum(a['w'] * sum(1 for k, i in allitems if area_of(k) == j and k in triedk) / n for j, (a, n) in enumerate(zip(AREAS, exp_n))) / sum(a['w'] for a in AREAS)
    acc = sum(gr) / len(gr); score = round(100 * cov * acc)
    band = 'early' if score < 40 else 'building' if score < 70 else 'strong practice'
    ok('score = round(100 x coverage x accuracy)', ('%d of 100' % score) in pg.inner_text('.exscore') and band in pg.inner_text('.exscore'), '%s / expected %d %s' % (pg.inner_text('.exscore'), score, band))
    ok('tried count', ('%d of %d' % (len([1 for k, i in allitems if k in triedk]), NIT)) in pg.inner_text('table.extab'))
    ok('coverage and accuracy shown', ('%d%%' % round(100 * cov)) in pg.inner_text('table.extab') and ('%d%% of %d' % (round(100 * acc), len(gr))) in pg.inner_text('table.extab'))
    def nextarea():
        best = None
        for j, (a, n) in enumerate(zip(AREAS, exp_n)):
            its = [k for k, i in allitems if area_of(k) == j]
            t = sum(1 for k in its if k in triedk); aa = sum(tr[k]['a'] for k in its if k in tr); rr = sum(tr[k]['r'] for k in its if k in tr)
            pr = a['w'] * (1 - (t / n) * (rr / aa if aa else 0))
            if best is None or pr > best[0]: best = (pr, a['name'])
        return best[1]
    ok('study next = most exam weight left', nextarea() in pg.inner_text('.exnext'), pg.inner_text('.exnext'))
    # synthetic high score band
    pg.evaluate("localStorage.setItem('bref.grades', JSON.stringify(Array(50).fill(1)))")
    allk = {k: {'a': 1, 'r': 1, 'd': 1} for k, i in allitems}
    pg.evaluate("localStorage.setItem('bref.tried', %s)" % json.dumps(json.dumps(allk)))
    reload_to('#/exam', 500)
    ok('nothing left: no Study next', pg.locator('.exnext').count() == 0)
    ok('all tried, all right: 100 strong practice', '100 of 100' in pg.inner_text('.exscore') and 'strong practice' in pg.inner_text('.exscore') and ('%d of %d' % (NIT, NIT)) in pg.inner_text('table.extab'))
    reload_to('', 500)
    ok('Home readiness line', 'Readiness estimate: 100 of 100 (strong practice)' in pg.text_content('.examcd'))
    # read more and the coverage map link
    reload_to('#/exam', 400)
    pg.click('ul.exfacts [data-act="rvopen"]'); pg.wait_for_timeout(500)
    ok('Read more opens 45.1', pg.evaluate('location.hash').endswith('/x36-1'))
    reload_to('#/exam', 400)
    pg.click('.exmore a >> nth=0'); pg.wait_for_timeout(500)
    ok('45.3 link opens 45.3', pg.evaluate('location.hash').endswith('/x36-3'))
    reload_to('#/exam', 400)
    pg.click('.exmore a >> nth=1'); pg.wait_for_timeout(500)
    ok('Section 47 link opens 47', pg.evaluate('location.hash').startswith('#/s38'))
    # clear with Undo
    reload_to('#/exam', 400)
    pg.click('[data-act="exclear"]'); pg.wait_for_timeout(200)
    ok('Clear removes the date', 'No examination date yet' in pg.inner_text('#content'))
    pg.click('#toast button'); pg.wait_for_timeout(200)
    ok('Undo restores it', '45 days to go' in pg.inner_text('.exbox'))
    # layout, four themes
    pg.evaluate("localStorage.setItem('bref.grades', JSON.stringify([1,0,1,1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1]))")
    for name, js in [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
                     ('sepia', "document.documentElement.setAttribute('data-theme','sepia');document.documentElement.removeAttribute('data-tone')"),
                     ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
                     ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]:
        reload_to('#/exam', 400); pg.evaluate(js); pg.wait_for_timeout(100)
        ok('no overflow exam page %s' % name, nooverflow(pg))
        pg.screenshot(path='/home/claude/tests/f9_exam_%s.png' % name, full_page=True)
        reload_to('', 400); pg.evaluate(js); pg.wait_for_timeout(100)
        ok('no overflow Home %s' % name, nooverflow(pg))
        pg.evaluate("document.querySelector('.examcd').scrollIntoView()"); pg.screenshot(path='/home/claude/tests/f9_home_%s.png' % name)
    ok('no console errors', not errs, '; '.join(errs[:3]))
    b.close()
fails = [n for n, c in res if not c]
print('%d/%d PASS' % (len(res) - len(fails), len(res)) + ('' if not fails else ' FAILED: ' + ', '.join(fails)))
