# H4a: Section 50.5 and 50.6 checked against DailyMed labels and added to the Quick lookup Infusions tab (390 px).
# ED0 (Dec 14, 2026): expected ranges now read "N to M" (house style).
# Run in the cloud after cloud_build.py build: python3 test_h4.py
import re
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
HTML = open(APP + '/index.html', encoding='utf-8').read()
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
i5 = HTML.index('<h3 id="x33-5">'); S56 = HTML[i5:HTML.index('<h3 id="x33-7">', i5)]
ok('14 label-checked rows in 50.5 and 50.6', S56.count('class="lbl"') == 14, S56.count('class="lbl"'))
ok('both tables have the label column', S56.count('Label use and dosing') == 2)
for old in ['The workhorse. Fast on/off', 'hemodynamically friendly', 'prolonged sedation\nand neurotoxicity', 'Intubation only, never',
            'Fastest onset (~30', 'Raises potassium in everyone', 'Accumulates significantly in organ dysfunction', 'q12h tubing',
            'Minimal analgesia', 'Rarely used in the']:
    ok('old wording gone: %s' % old[:30].replace('\n', ' '), old not in S56)
for new in ['start 5 mcg/kg/min, raise by 5 to 10 mcg/kg/min', 'then 0.2 to 0.7 mcg/kg/h', 'usually 3 mcg/kg/min (range 0.5 to 10.2)',
            'risk usually peaks 7 to 10 days out', 'Terminal half-life 219 minutes', 'M3G and M6G may accumulate',
            'Clear the IV tubing after stopping', 'monitor for resedation for up to 120 minutes', 'reverses rocuronium and vecuronium; 16 mg/kg']:
    ok('label wording present: %s' % new[:30], new in S56)
setids = ['ce5db1c2-feb1-4ad2-847a-d02e865bd47e', '9eebd88a-5632-460f-b7b6-26c8a180540d', 'be420e8b-bcb0-49b5-bb4d-1df8b9959809',
          '8b4c8696-e23e-4c51-a4d2-babab5bd945a', '5cec3b97-5183-4a9d-accd-21e76c99d3dd', '548a88c0-afda-427e-75ac-5af0cfa2224c',
          'c8f51630-e776-4bc6-ba4d-b714e8c3b8f2', '5fc0e987-61c9-40c4-b0d5-fcea07c8733e', '14e8f864-8b8a-4e7e-8439-e510d3107063',
          'e6467385-6990-498c-8a0e-f4a40ef33cb7', 'a72d9fc1-121c-455d-93a9-002378c9968f', 'fb08161e-7711-406d-e7b3-ea4515c07983',
          'd3a172a5-01ab-47d8-92ac-a8539b1d4dc4', '67908e20-044d-454d-9c51-bf106e817bd0', 'dceeec01-2910-4489-8d70-9c0c711d17ab',
          '5171d883-fe8f-482c-97ab-40b00975b64a']
ok('16 label set IDs in the Section 50 list', all(('setid=' + x) in HTML for x in setids), [x for x in setids if ('setid=' + x) not in HTML])
ok('PADIS and Devlin still cited in 50.5', 'suggests it over propofol in ventilated adults' in S56 and 'propofol or dexmedetomidine over benzodiazepines' in S56)
ok('four rules box unchanged', 'The 4 rules of paralysis' in S56 and 'Train-of-four (TOF) measures paralysis, not consciousness.' in S56)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("d=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify(1))}", DISC)
    pg.reload(); pg.wait_for_timeout(700)
    pg.evaluate("location.hash='#/x33-5'"); pg.wait_for_timeout(600)
    info = pg.evaluate("""()=>{const ch=document.querySelector('section.chap'); const a=document.getElementById('x33-5'), z=document.getElementById('x33-7');
      const rows=[...ch.querySelectorAll('tr.lbl')].filter(r=>(a.compareDocumentPosition(r)&4)&&(r.compareDocumentPosition(z)&4));
      const ids=new Set([...ch.querySelectorAll('[id]')].map(e=>e.id));
      const refs=rows.flatMap(r=>[...r.querySelectorAll('sup.cite a')].map(a=>a.getAttribute('href').slice(1)));
      return {rows: rows.length, refs: refs.length, missing: refs.filter(x=>!ids.has(x)).length, uncited: rows.filter(r=>!r.querySelector('sup.cite')).length}}""")
    ok('50.5 and 50.6 rows rendered with citations', info['rows'] == 14 and info['refs'] >= 90 and info['uncited'] == 0, info)
    ok('every citation resolves', info['missing'] == 0, info)
    pg.evaluate("location.hash='#/lookup'"); pg.wait_for_timeout(400)
    pg.click('.lktabs button[data-tab="inf"]'); pg.wait_for_timeout(150)
    t = pg.inner_text('#lklist')
    ok('new field labels', 'Label use and dosing' in t and 'Profile and cautions' in t and 'Type / clearance' in t)
    pg.fill('#lkq', 'propofol'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    rows = pg.eval_on_selector_all('#lklist a.lkrow b', 'b=>b.map(x=>x.textContent)')
    ok('propofol first when named', rows[:1] == ['Propofol'], rows)
    pg.fill('#lkq', 'sugammadex'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    rows = pg.eval_on_selector_all('#lklist a.lkrow b', 'b=>b.map(x=>x.textContent)')
    ok('filter by text finds rocuronium', 'Rocuronium' in rows, rows)
    pg.fill('#lkq', 'cisatracurium'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.click('#lklist a.lkrow'); pg.wait_for_timeout(700)
    ok('row opens the book row', pg.evaluate("location.hash").endswith('inf-cisatracurium'), pg.evaluate('location.hash'))
    ok('book row visible', pg.locator('tr#inf-cisatracurium').count() == 1 and pg.is_visible('tr#inf-cisatracurium'))
    pg.go_back(); pg.wait_for_timeout(500)
    pg.fill('#lkq', 'midazolam'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.screenshot(path='/home/claude/tests/h4_inf.png', full_page=False)
    ok('no console errors', not errs, errs[:3])
    b.close()
print('%d/%d PASS' % (sum(r[1] for r in res), len(res)))
