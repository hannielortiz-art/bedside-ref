# FX1 (Dec 1, 2026, Hanniel Nov 30 18:15): opening a drug monograph in Section 49 made iPhone Safari show "A problem
# repeatedly occurred on .../#/s32" (the page crashed twice, typical of running out of memory). Cause: every table had
# min-width 420 px, so on a phone (about 352 px of content) each two-column table, which never becomes a card, scrolled
# sideways and got a sticky first column. Section 49 is almost all two-column tables: 597 sticky cells, each with its own
# shadow line (Section 22, five times longer, had 180; the whole app 1956 at 390 px). Fix: build-time class 'c2' on tables
# whose rows all have 2 cells or fewer (a11yTables), and '#content table.c2 { min-width: 0; }', so two-column tables wrap
# to the screen. Tables of 3 or more columns keep cards, or the sideways scroll with a pinned first column.
# Checks: source; Section 49 at 390 and 430 px: no sticky cell, every two-column table fits, no page-level sideways
# scroll; app-wide sticky cells at 390 px well under the old count; 3-column tables in the Scroll choice still pin the first
# column; every Section 49 tip row is styled (the norepinephrine Watch Out! row was missed by style_e1.py until Dec 1);
# the amiodarone monograph opens from search and from a jump menu; axe clean on Section 49 in five themes; no errors.
# Run in the cloud after cloud_build.py build: python3 test_fx1.py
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
    return pg
def go(pg, h, t=1300): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
STICKY = "()=>[...document.querySelectorAll('#content *')].filter(e=>getComputedStyle(e).position==='sticky').length"
TWO = """()=>{const t=[...document.querySelectorAll('#content .tw > table')].filter(x=>[...x.rows].every(r=>r.cells.length<=2));
  return {n:t.length, c2:t.filter(x=>x.classList.contains('c2')).length, wide:t.filter(x=>x.closest('.tw').classList.contains('twx')).length, stk:t.filter(x=>x.classList.contains('stk')).length}}"""
NOOVER = "()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1"

# ---------- A. source ----------
ok("app.js marks tables whose rows all have 2 cells or fewer with class c2", "tb.classList.toggle('c2', Array.from(tb.rows).every((r) => r.cells.length <= 2))" in JS)
ok('app.css drops the 420 px minimum for c2 tables (and keeps it for the others)', '#content table.c2 { min-width: 0; }' in CSS and re.search(r'#content table \{ width: 100%; min-width: 420px;', CSS) is not None)
ok("What's new names the fix", 'December 1, 2026' in WN and 'A problem repeatedly occurred' in WN)
ok('no font shorthand added', not re.search(r'table\.c2[^{]*\{[^}]*\bfont:', CSS))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(has_touch=True, is_mobile=True)
    # ---------- B. Section 49 on a phone ----------
    for w in (390, 430):
        pg = fresh(ctx, {'theme': 'light', 'uiv': 2}, w=w)
        go(pg, '#/s32')
        st = pg.evaluate(STICKY); t2 = pg.evaluate(TWO)
        ok('Section 49 at %d px: no sticky cells (was 597 at 390 px)' % w, st == 0, st)
        ok('Section 49 at %d px: every two-column table is c2 and fits the screen (%d tables)' % (w, t2['n']), t2['n'] >= 45 and t2['c2'] == t2['n'] and t2['wide'] == 0 and t2['stk'] == 0, t2)
        ok('Section 49 at %d px: no sideways scroll of the page' % w, pg.evaluate(NOOVER))
        if w == 390:
            tr = pg.evaluate("()=>[['Watch Out!','tipwarn'],['Memory tip','tipmem'],['Survival tip','tipsurv'],['Nursing considerations','tipnurse']].map(([l,c])=>{const rows=[...document.querySelectorAll('#content tr')].filter(r=>{const s=r.querySelector('td:first-child strong');return s&&s.textContent.trim()===l});return [l,rows.length,rows.filter(r=>r.classList.contains(c)).length]})")
            ok('Section 49: every tip row is styled (Watch Out!, Memory tip, Survival tip, Nursing considerations; Dec 1 the norepinephrine Watch Out! row was plain)', all(r[1] == 48 and r[2] == 48 for r in tr), tr)
        pg.close()
    # ---------- C. app-wide at 390 px ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2})
    tot = 0; worst = (0, '')
    for n in range(1, 70):
        go(pg, '#/s%d' % n, 450)
        if not pg.locator('#content').count(): continue
        k = pg.evaluate(STICKY); tot += k
        if k > worst[0]: worst = (k, n)
    ok('app-wide at 390 px: sticky cells %d, well under the old 1956 (no chapter over 60)' % tot, tot < 300 and worst[0] <= 60, worst)
    pg.close()
    # ---------- D. wide tables still pin their first column in the Scroll choice ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2, 'tables': 'scroll', 'bbar': 'off'})
    go(pg, '#/s22')
    r = pg.evaluate("()=>{const t=[...document.querySelectorAll('#content .tw.twx table.stk')]; const c=t[0]&&t[0].rows[1].cells[0]; return [t.length, t.every(x=>!x.classList.contains('c2')), c?getComputedStyle(c).position:'']}")
    ok('Scroll choice: wide tables of 3 or more columns still scroll with a pinned first column', r[0] > 0 and r[1] and r[2] == 'sticky', r)
    pg.close()
    # ---------- E. the amiodarone monograph opens ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2})
    pg.click('#searchBtn'); pg.fill('#q', 'amiodarone'); pg.wait_for_timeout(700)
    pg.locator('#results button.res.mono').first.click(); pg.wait_for_timeout(1500)
    h = pg.evaluate("()=>{const e=document.getElementById('m-amiodarone'); const r=e.getBoundingClientRect(); return [location.hash, Math.round(r.top), r.top < innerHeight]}")
    ok('search: the amiodarone monograph opens in view', h[0].startswith('#/s32') and h[2], h)
    tw = pg.evaluate("()=>{const e=document.getElementById('m-amiodarone'); let n=e.nextElementSibling; while(n && !(n.classList&&n.classList.contains('tw'))) n=n.nextElementSibling; if(!n) return null; return [n.scrollWidth<=n.clientWidth+2, n.querySelector('table').classList.contains('c2')]}")
    ok('the amiodarone table fits the screen', tw and tw[0] and tw[1], tw)
    go(pg, '#/s32')
    idx = pg.evaluate("()=>{const s=[...document.querySelectorAll('#content .jump select')]; for(let i=0;i<s.length;i++){const o=[...s[i].options].find(o=>/amiodarone/i.test(o.text)); if(o) return [i,o.value]} return null}")
    pg.locator('#content .jump select').nth(idx[0]).select_option(idx[1]); pg.wait_for_timeout(1000)
    top = pg.evaluate("()=>Math.round(document.getElementById('m-amiodarone').getBoundingClientRect().top)")
    ok('jump menu: Amiodarone lands at the top of the screen', 0 <= top < 200, top)
    pg.close()
    # ---------- F. axe on Section 49 ----------
    for th in THEMES:
        pg = fresh(ctx, {'theme': th, 'uiv': 2}); go(pg, '#/s32')
        v = axe(pg); ok('axe clean on Section 49 (%s, 390 px)' % th, not v, str(v)); pg.close()
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2}, w=1280, h=800); go(pg, '#/s32')
    v = axe(pg); ok('axe clean on Section 49 (light, 1280 px)', not v, str(v))
    ok('1280 px: two-column tables still fit (no sideways scroll)', pg.evaluate(TWO)['wide'] == 0)
    pg.close(); b.close()

ok('no page errors', not errs, str(errs[:3]))
n = sum(1 for _, c in res if c)
print('%d of %d PASS' % (n, len(res)) if n == len(res) else '%d of %d PASS, %d FAILED' % (n, len(res), len(res) - n))
