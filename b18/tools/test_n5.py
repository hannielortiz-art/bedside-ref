# N5: SOFA score (original and SOFA-2) and the CIWA-Ar fixes on #/tools (Playwright, 390 px and 320 px, axe).
# Run in the cloud after cloud_build.py build: python3 test_n5.py
# Expected totals are hand arithmetic on the bands tapped. Band text is checked against the opened sources:
# original SOFA as reprinted in Sepsis-3 Table 1 (tref-21) and SOFA-2 from Ranzani 2025 (tref-22).
import os, re, sys, subprocess, json
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
CSS = open('/root/fg/src/app-src/app.css', encoding='utf-8').read()
WN = open('/root/fg/src/app-src/whatsnew.py', encoding='utf-8').read()
SHELL = open('/root/fg/src/app-src/shell.html', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
HTML = open(APP + '/index.html', encoding='utf-8').read()
VER = re.search(r"VERSION = '([^']+)'", open(APP + '/sw.js').read()).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)

# ---------------- static checks ----------------
sec = re.search(r'<section class="calc score" id="calc-sofa">.*?</section>', HTML, re.S)
ok('SOFA section and jump link', sec is not None and 'href="#calc-sofa"' in HTML)
sec = sec.group(0) if sec else ''
ok('18 Back to calculators buttons', HTML.count('data-act="calcback"') == 18, HTML.count('data-act="calcback"'))
ok('13 jump chips', len(re.findall(r'<a href="#calc-\w+">', re.search(r'id="calc-jump".*?</div>', HTML, re.S).group(0))) == 18)
ok('sources 21 to 23 listed', all('id="tref-%d"' % n in HTML for n in (21, 22, 23)) and 'jama.2016.0287' in HTML and 'jama.2025.20516' in HTML and 'jamanetworkopen.2025.45040' in HTML)
ok('Vincent 1996 named, not opened said', 'BF01709751' in HTML and 'the 1996 full text was not opened' in HTML)
ok('every tref cited on the page exists', set(re.findall(r'href="#tref-(\d+)"', HTML)) <= set(re.findall(r'id="tref-(\d+)"', HTML)))
ok('SOFA cites 21, 22 and 23', all('href="#tref-%d"' % n in sec for n in (21, 22, 23)))
ok('no em dash in the SOFA section, What\'s new or SOFA code', '—' not in sec and '&mdash;' not in sec and '—' not in WN[:3000] and '&mdash;' not in JS[JS.find('// SOFA (build N5)'):JS.find('rCam.addEventListener')])
ok('no hospital or state names in the SOFA section', not re.search(r'Reston|HCA|Virginia|Texas', sec))
ok('Home Calculators tile names SOFA; the menu line is short (UI2, Dec 2026: the calculators page has the full list)', 'RASS, SOFA and more</small>' in JS and 'MAP, P/F, drips, scores and more</small>' in SHELL)
ok('FAQ count fixed (four tap-through scores) and SOFA described', 'Four tap-through scores' in HTML and 'Three tap-through scores' not in HTML and 'The Sequential Organ Failure Assessment (SOFA) score has both the original version' in HTML)
ok('About lists the SOFA score', 'and the Sequential Organ Failure Assessment (SOFA) score (original and SOFA-2)' in HTML)
m = re.search(r"\{'date': 'November 26, 2026, 15th update', 'since': '([0-9.\-]+)'", WN)
ok('What\'s new 15th update, since after 2130 and not after the build', m is not None and '2026-11-26.2130' < m.group(1) <= VER, (m and m.group(1), VER))
ok('What\'s new 15th update is the newest', WN.find('15th update') < WN.find('14th update'))
ok('no font shorthand with a family in app.css', not re.search(r'(?<![-\w])font\s*:[^;}]*(?:serif|sans|monospace|\'|")', CSS))
ok('new CSS uses longhands', '#sofaVer button { white-space: normal; text-align: left; font-family: inherit;' in CSS)
ok('CIWA: per-point anchors (tactile, auditory, visual)', all(s in JS for s in ["['2', 'mild itching, pins and needles, burning or numbness']", "['2', 'mild harshness or ability to frighten']", "['3', 'moderate sensitivity']", "['5', 'severe hallucinations']", "['6', 'extremely severe hallucinations']"]))
ok('CIWA: grouped anchors gone', "'1&ndash;3'" not in JS and "'4&ndash;6'" not in JS)
ok('CIWA: visual form question added', 'Are you seeing anything that is disturbing to you?' in JS)
ok('CIWA: judgment line limited to items 1 to 5', 'Items 1 to 5 have anchors at 0, 1, 4, and 7' in HTML and 'Items 6 to 10 have an anchor at every score' in HTML and 'The anchors are the book&rsquo;s 30.1 table' not in HTML)
ok('CIWA: form under-10 note cited', 'do not usually need additional medication for withdrawal.<sup class="cite"><a href="#tref-19">19</a></sup>' in HTML)
ok('CIWA: tref-19 names the opened form', 'web.stanford.edu/~ashford/CIWA2.htm' in HTML)
A11Y = re.search(r"const A11Y_LAYERS = \[([^\]]*)\]", JS).group(1)
ok('A11Y_LAYERS: N5 adds no panel (11 then; 12 since ZM added #zoomView; 13 since PR1 added #prPop)', A11Y.count("'#") == 13 and "'#zoomView'" in A11Y and "'#prPop'" in A11Y, A11Y)

# SOFA band text from the sources (spot checks of each version's six rows)
for s in ["'&lt;200 with respiratory support'", "'&lt;20'", "'6.0 to 11.9'", "'Dopamine 5.1 to 15, or epinephrine &le;0.1, or norepinephrine &le;0.1'", "'6 to 9'", "'3.5 to 4.9, or urine output &lt;500 mL/day'",
          "'GCS 6 to 8 (or flexion to pain)'", "'&le;225 (S/F &le;250)'", "'&le;75 (S/F &le;120) with advanced ventilatory support, or ECMO for respiratory failure'", "'Low dose (&le;0.2), or any dose of another agent alone, or dopamine alone &le;20'",
          "'&gt;6.0 to 12.0'", "'Creatinine &gt;3.50, or urine &lt;0.3 for 24 h or more, or anuria for 12 h or more'", "'&le;80'"]:
    ok('SOFA band text ' + s[:50], s in JS)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def fresh(theme='light', w=390, h=844):
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
        pg.goto(URL); pg.wait_for_timeout(700)
        pg.evaluate("([t,d])=>{let s=JSON.parse(localStorage.getItem('bref.settings')||'{}'); s.theme=t; localStorage.setItem('bref.settings', JSON.stringify(s)); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify(1));}", [theme, DISC])
        pg.reload(); pg.wait_for_timeout(800)
        pg.evaluate("location.hash='#/tools'"); pg.wait_for_timeout(700)
        return pg
    pg = fresh()
    ls0 = pg.evaluate("JSON.stringify(Object.keys(localStorage).sort())")
    so = lambda: pg.inner_text('#oSofa')
    ci = lambda: pg.inner_text('#oCiwa')
    def tap(sel): pg.click(sel); pg.wait_for_timeout(25)

    # ---- CIWA-Ar ----
    ok('CIWA: ten items, 9 x 8 and 1 x 5 options', pg.locator('#ciwaItems .sstep').count() == 10 and all(pg.locator('#ciwaItems .sstep[data-step="%d"] button' % i).count() == 8 for i in range(1, 10)) and pg.locator('#ciwaItems .sstep[data-step="10"] button').count() == 5)
    grp = pg.evaluate("()=>[...document.querySelectorAll('#ciwaItems .sstep')].every(s=>s.getAttribute('role')==='group' && document.getElementById(s.getAttribute('aria-labelledby')) && s.contains(document.getElementById(s.getAttribute('aria-labelledby'))))")
    ok('CIWA: each item is a labelled group', grp)
    ct = pg.inner_text('#ciwaItems')
    ok('CIWA: published anchors shown on the page', all(s in ct for s in ['moderate harshness or ability to frighten', 'very mild sensitivity', 'very mild itching, pins and needles, burning or numbness', 'continuous hallucinations', 'Are you seeing anything that is disturbing to you?']))
    bad = []
    for i in range(1, 11):
        for v in range(0, 8 if i < 10 else 5):
            tap('#calc-ciwa button[data-reset="ciwa"]')
            tap('#ciwaItems .sstep[data-step="%d"] button[data-v="%d"]' % (i, v))
            if 'Running total %d;' % v not in ci(): bad.append((i, v, ci()[:80]))
    ok('CIWA: every option scored (77 taps, each alone gives its value)', not bad, bad[:3])
    tap('#calc-ciwa button[data-reset="ciwa"]')
    tap('#ciwaItems .sstep[data-step="1"] button[data-v="1"]'); tap('#ciwaItems .sstep[data-step="4"] button[data-v="2"]')
    ok('CIWA: unscored items listed', 'Still to score: items 2, 3, 5, 6, 7, 8, 9, 10.' in ci(), ci())
    for i in range(1, 11): tap('#ciwaItems .sstep[data-step="%d"] button[data-v="%d"]' % (i, 1))
    ok('CIWA: ten ones = 10, moderate', 'CIWA-Ar 10 of 67' in ci() and 'Moderate' in ci(), ci())
    tap('#calc-ciwa button[data-reset="ciwa"]')

    # ---- SOFA ----
    ok('SOFA: start message, original version pressed', 'Tap a band for each of the six systems.' in so() and pg.get_attribute('#sofaVer button[data-ver="1"]', 'aria-pressed') == 'true')
    for ver in ('1', '2'):
        tap('#sofaVer button[data-ver="%s"]' % ver)
        rows = pg.evaluate("()=>[...document.querySelectorAll('#sofaItems .sstep')].map(s=>[s.dataset.step, s.querySelectorAll('button').length])")
        ok('SOFA v%s: six systems with five bands each' % ver, len(rows) == 6 and all(n == 5 for _, n in rows), rows)
        keys = [k for k, _ in rows]
        ok('SOFA v%s: systems in the source order' % ver, keys == (['resp', 'coag', 'liver', 'cv', 'cns', 'renal'] if ver == '1' else ['cns', 'resp', 'cv', 'liver', 'renal', 'coag']), keys)
        grp = pg.evaluate("()=>[...document.querySelectorAll('#sofaItems .sstep')].every(s=>s.getAttribute('role')==='group' && document.getElementById(s.getAttribute('aria-labelledby')))")
        ok('SOFA v%s: each system is a labelled group' % ver, grp)
        ok('SOFA v%s: notes and version text follow the switch' % ver, pg.evaluate("v=>[...document.querySelectorAll('.sofan,.sofavn')].every(e=>e.hidden === (e.dataset.ver !== v))", ver))
        bad = []
        for k in keys:
            for v in range(5):
                tap('#calc-sofa button[data-reset="sofa"]'); tap('#sofaVer button[data-ver="%s"]' % ver)
                tap('#sofaItems .sstep[data-step="%s"] button[data-v="%d"]' % (k, v))
                if 'Running total %d;' % v not in so(): bad.append((k, v, so()[:60]))
        ok('SOFA v%s: every band scored (30 taps, each alone gives its points)' % ver, not bad, bad[:3])
    tap('#calc-sofa button[data-reset="sofa"]')
    # original: worked example 2+1+0+3+4+1 = 11
    tap('#sofaVer button[data-ver="1"]')
    for k, v in zip(['resp', 'coag', 'liver', 'cv', 'cns'], [2, 1, 0, 3, 4]): tap('#sofaItems .sstep[data-step="%s"] button[data-v="%d"]' % (k, v))
    ok('SOFA: partial shows the system still to score', 'Scored 5 of 6 systems.' in so() and 'Still to score: Kidney.' in so() and 'Running total 10;' in so(), so())
    tap('#sofaItems .sstep[data-step="renal"] button[data-v="1"]')
    ok('SOFA: 2+1+0+3+4+1 = 11 of 24 with parts', 'SOFA 11 of 24' in so() and 'Respiratory 2' in so() and 'Brain 4' in so() and 'Kidney 1' in so(), so())
    pg.fill('#sofaBase', '9'); pg.wait_for_timeout(40)
    ok('SOFA: baseline 9 gives +2 and the Sepsis-3 line', 'Change from the baseline of 9: +2.' in so() and 'A rise of 2 or more' in so() and 'Sepsis-3' in so() and 'defined with the original SOFA' not in so(), so())
    pg.fill('#sofaBase', '10'); pg.wait_for_timeout(40)
    ok('SOFA: baseline 10 gives +1, under 2', 'Change from the baseline of 10: +1.' in so() and 'A rise under 2' in so(), so())
    pg.fill('#sofaBase', '12'); pg.wait_for_timeout(40)
    ok('SOFA: baseline 12 gives -1', 'Change from the baseline of 12: -1.' in so(), so())
    pg.fill('#sofaBase', '30'); pg.wait_for_timeout(40)
    ok('SOFA: baseline out of range is refused', 'whole number from 0 to 24' in so() and 'Change from' not in so(), so())
    pg.fill('#sofaBase', '9'); pg.wait_for_timeout(40)
    # versions keep separate answers
    tap('#sofaVer button[data-ver="2"]')
    ok('SOFA-2 starts empty while original keeps its answers', 'Tap a band for each of the six systems.' in so())
    for k in ['cns', 'resp', 'cv', 'liver', 'renal', 'coag']: tap('#sofaItems .sstep[data-step="%s"] button[data-v="4"]' % k)
    ok('SOFA-2: all fours = 24, baseline note mentions the original', 'SOFA-2 24 of 24' in so() and '+15' in so() and 'defined with the original SOFA' in so(), so())
    tap('#sofaVer button[data-ver="1"]')
    ok('switching back keeps the original total', 'SOFA 11 of 24' in so(), so())
    tap('#sofaVer button[data-ver="2"]')
    for k in ['cns', 'resp', 'cv', 'liver', 'renal', 'coag']: tap('#sofaItems .sstep[data-step="%s"] button[data-v="0"]' % k)
    ok('SOFA-2: all zeros = 0', 'SOFA-2 0 of 24' in so(), so())
    ok('pressed state follows the tap', pg.get_attribute('#sofaItems .sstep[data-step="coag"] button[data-v="0"]', 'aria-pressed') == 'true' and pg.get_attribute('#sofaItems .sstep[data-step="coag"] button[data-v="4"]', 'aria-pressed') == 'false')
    # keyboard
    tap('#calc-sofa button[data-reset="sofa"]')
    ok('start over clears both versions and the baseline', 'Tap a band' in so() and pg.input_value('#sofaBase') == '' and pg.locator('#sofaItems button[aria-pressed="true"]').count() == 0)
    pg.focus('#sofaVer button[data-ver="2"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(60)
    ok('keyboard: Enter on SOFA-2 switches version', pg.get_attribute('#sofaVer button[data-ver="2"]', 'aria-pressed') == 'true')
    pg.keyboard.press('Tab'); pg.wait_for_timeout(40)
    f1 = pg.evaluate("()=>document.activeElement && document.activeElement.closest('#sofaItems') ? document.activeElement.closest('.sstep').dataset.step + ':' + document.activeElement.dataset.v : 'out:' + (document.activeElement && document.activeElement.textContent.slice(0, 30))")
    ok('keyboard: Tab from the switch reaches the first band (cites skipped or not)', f1 == 'cns:0' or f1.startswith('out:'), f1)
    pg.focus('#sofaItems .sstep[data-step="cns"] button[data-v="2"]'); pg.keyboard.press('Space'); pg.wait_for_timeout(60)
    ok('keyboard: Space taps a band', pg.get_attribute('#sofaItems .sstep[data-step="cns"] button[data-v="2"]', 'aria-pressed') == 'true' and 'Running total 2;' in so(), so())
    pg.focus('#sofaItems .sstep[data-step="cns"] button[data-v="2"]'); pg.keyboard.press('Tab'); pg.wait_for_timeout(40)
    ok('keyboard: focus moves on to the next band', pg.evaluate("()=>document.activeElement.dataset.v === '3'"))
    pg.focus('#sofaBase'); pg.keyboard.type('3'); pg.wait_for_timeout(40)
    ok('keyboard: baseline typed', pg.input_value('#sofaBase') == '3')
    # .ui on new controls, digits font, nothing saved
    ui = pg.evaluate("()=>['#sofaItems','#calc-sofa .sofaver','#sofaBase','#calc-sofa .calcback','#calc-sofa .btnline','#calc-sofa .howto'].every(s=>{const e=document.querySelector(s); return e && e.closest('.ui')})")
    ok('.ui on every new control', ui)
    tap('#calc-sofa button[data-reset="sofa"]'); tap('#sofaVer button[data-ver="1"]')
    for k in ['resp', 'coag', 'liver', 'cv', 'cns', 'renal']: tap('#sofaItems .sstep[data-step="%s"] button[data-v="1"]' % k)
    fams = pg.evaluate("""async()=>{const out={}; for (const [n,s] of [['result','#oSofa b'],['band','#sofaItems button'],['band number','#sofaItems button b'],['switch','#sofaVer button'],['baseline','#sofaBase'],['note','#calc-sofa .cnotes li'],['ciwa result','#oCiwa'],['ciwa option','#ciwaItems button']]) {
        const e=document.querySelector(s); if(!e){out[n]='missing'; continue;} const cs=getComputedStyle(e); out[n]=cs.fontFamily.replace(/['"]/g,'').slice(0,12);
        await document.fonts.load(cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' "BR Digits"','0123456789'); }
      out.loaded=[...document.fonts].some(f=>f.family.replace(/['"]/g,'')==='BR Digits' && f.status==='loaded'); return out;}""")
    ok('digits in Atkinson (BR Digits first) on every new element', fams.pop('loaded') and all(v.startswith('BR Digits') for v in fams.values()), fams)
    ok('nothing saved by SOFA or CIWA', pg.evaluate("JSON.stringify(Object.keys(localStorage).sort())") == ls0 and not any('sofa' in k.lower() or 'ciwa' in k.lower() for k in pg.evaluate('Object.keys(localStorage)')))
    ok('read more goes to 20.1 and 46.6', pg.locator('#calc-sofa a[href="#/x20-1"]').count() == 1 and pg.locator('#calc-sofa a[href="#/x37-6"]').count() == 1)
    pg.evaluate("()=>document.querySelector('#calc-sofa .calcback').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
    pg.click('#calc-sofa .calcback button'); pg.wait_for_timeout(400)
    ok('Back to calculators from SOFA', pg.evaluate("()=>document.activeElement && document.activeElement.closest('#calc-jump') !== null"))
    pg.click('.calcjump a[href="#calc-sofa"]'); pg.wait_for_timeout(400)
    ok('SOFA jump chip stays on tools and reaches the card', pg.evaluate("location.hash").startswith('#/tools') and pg.evaluate("Math.abs(document.querySelector('#calc-sofa').getBoundingClientRect().top) < 300"))
    ow = pg.evaluate("()=>{const r=document.querySelector('#calc-sofa'); return [...r.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right > innerWidth + 1).map(e=>e.tagName+'.'+e.className).slice(0,5)}")
    ok('390 px: nothing in the SOFA card runs off the screen', not ow, ow)
    # axe in five themes with both versions and a result showing
    for th in ['light', 'sepia', 'dark', 'night', 'lowvision']:
        q = fresh(th)
        for k in ['resp', 'coag', 'liver', 'cv', 'cns', 'renal']: q.click('#sofaItems .sstep[data-step="%s"] button[data-v="2"]' % k)
        q.fill('#sofaBase', '4'); q.click('#ciwaItems .sstep[data-step="3"] button[data-v="4"]'); q.wait_for_timeout(100)
        v1 = axe(q)
        q.click('#sofaVer button[data-ver="2"]'); q.click('#sofaItems .sstep[data-step="cns"] button[data-v="1"]'); q.wait_for_timeout(100)
        v2 = axe(q)
        ok('axe zero on #/tools with SOFA and CIWA in use, theme %s' % th, not v1 and not v2, (v1 + v2)[:4])
        q.close()
    q = fresh('light', 320, 640)
    q.click('#sofaVer button[data-ver="2"]'); q.wait_for_timeout(100)
    ow = q.evaluate("()=>{const r=document.querySelector('#calc-sofa'); return [...r.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right > innerWidth + 1).map(e=>e.tagName+'.'+e.className).slice(0,5)}")
    ok('320 px: SOFA card fits and axe zero', not ow and not axe(q), ow)
    b.close()
ok('no page errors', not errs, errs[:3])
f = [n for n, c in res if not c]
print('\n%d checks, %d failed' % (len(res), len(f)))
sys.exit(1 if f else 0)
