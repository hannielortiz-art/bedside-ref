# G3 calculators and G2 GCS change (Playwright, 390 px). Run in the cloud after cloud_build.py build: python3 test_g3.py
# Expected answers are the book's own worked examples (18 dose math, 39.11 burn arithmetic, 26.35 check-yourself) and
# hand arithmetic on the formulas shown on the page.
import re, sys
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
HTML = open(APP + '/index.html', encoding='utf-8').read()
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
ok('four new calculators on the page', all('id="calc-%s"' % k in HTML for k in ('ca', 'drip', 'cpp', 'burn')))
ok('jump links for them', all('href="#calc-%s"' % k in HTML for k in ('ca', 'drip', 'cpp', 'burn')))
ok('sources 13 to 18 listed', all('id="tref-%d"' % n in HTML for n in range(13, 19)))
ok('every tref cited on the page exists', set(re.findall(r'href="#tref-(\d+)"', HTML)) <= set(re.findall(r'id="tref-(\d+)"', HTML)))
ok('book: 26.3 uses NT, old "1T" wording gone', 'Record NT, not a 1.' in HTML and '1T)' not in HTML)
ok('book: no "~8-12" anion gap normal left', not re.search(r'~8&ndash;12</td>|normal ~8&ndash;12', HTML))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("d=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000'))}", DISC)
    pg.reload(); pg.wait_for_timeout(700)
    pg.evaluate("location.hash='#/tools'"); pg.wait_for_timeout(600)
    def fill(i, val):
        pg.fill('#' + i, str(val)); pg.dispatch_event('#' + i, 'input'); pg.wait_for_timeout(40)
    out = lambda i: pg.inner_text('#' + i)
    def clear(*ids):
        for i in ids: fill(i, '')
    # corrected calcium
    ok('calcium: prompt first', 'Enter the total calcium' in out('oCa'))
    fill('cCaT', 8.0); fill('cCaA', 2.5)
    ok('calcium: 8.0 + 0.8 x (4 - 2.5) = 9.2', 'Corrected calcium 9.2 mg/dL' in out('oCa') and 'ionized' in out('oCa'), out('oCa'))
    fill('cCaA', 4.2); ok('calcium: albumin 4 or more, no correction', 'Corrected calcium 8 mg/dL' in out('oCa') and 'no correction' in out('oCa'), out('oCa'))
    fill('cCaT', 2.1); ok('calcium: mmol/L value is flagged', 'mmol/L' in out('oCa'))
    fill('cCaT', 8.0); fill('cCaA', 25); ok('calcium: g/L albumin is flagged', 'g/L' in out('oCa'))
    # drip rate: 18 worked examples
    def unit(u): pg.click('#cDrUnit button[data-v="%s"]' % u); pg.wait_for_timeout(60)
    def find(f): pg.click('#cDrFind button[data-v="%s"]' % f); pg.wait_for_timeout(60)
    unit('mkm'); fill('cDrAmt', 4); fill('cDrVol', 250); fill('cDrWt', 80); fill('cDrIn', 0.1)
    ok('drip: norepinephrine 4 mg/250 mL, 0.1 mcg/kg/min, 80 kg = 30 mL/hr', 'Rate 30 mL/h' in out('oDr') and '16 mcg/mL' in out('oDr'), out('oDr'))
    fill('cDrAmt', 250); fill('cDrVol', 250); fill('cDrWt', 90); fill('cDrIn', 5)
    ok('drip: dobutamine 250 mg/250 mL, 5 mcg/kg/min, 90 kg = 27 mL/hr', 'Rate 27 mL/h' in out('oDr'), out('oDr'))
    find('dose'); fill('cDrAmt', 1000); fill('cDrVol', 100); fill('cDrWt', 70); fill('cDrIn', 21)
    ok('drip: propofol 10 mg/mL at 21 mL/hr, 70 kg = 50 mcg/kg/min', 'Dose 50 mcg/kg/min' in out('oDr'), out('oDr'))
    unit('mgh'); fill('cDrAmt', 25); fill('cDrVol', 250); fill('cDrIn', 50)
    ok('drip: nicardipine 25 mg/250 mL at 50 mL/hr = 5 mg/hr', 'Dose 5 mg/h' in out('oDr'), out('oDr'))
    ok('  weight field hidden for mg/hr', pg.is_hidden('#cDrWtL'))
    find('rate'); unit('uh'); fill('cDrAmt', 25000); fill('cDrVol', 250); fill('cDrIn', 1260)
    ok('drip: heparin 25,000 units/250 mL, 1,260 units/hr = 12.6 mL/hr', 'Rate 12.6 mL/h' in out('oDr') and 'units/mL' in out('oDr'), out('oDr'))
    fill('cDrAmt', 100); fill('cDrVol', 100); fill('cDrIn', 6)
    ok('drip: insulin 100 units/100 mL, 6 units/hr = 6 mL/hr', 'Rate 6 mL/h' in out('oDr'), out('oDr'))
    unit('mm'); fill('cDrAmt', 4); fill('cDrVol', 250); fill('cDrIn', 8)
    ok('drip: 8 mcg/min of 16 mcg/mL = 30 mL/hr', 'Rate 30 mL/h' in out('oDr'), out('oDr'))
    ok('drip: says to check against the pump library', 'pump' in out('oDr'))
    fill('cDrVol', 0); ok('drip: bad volume flagged', 'Check the bag' in out('oDr'))
    # CPP
    fill('cCppM', 75); fill('cCppI', 18)
    ok('CPP: 75 - 18 = 57, below 60', 'CPP 57 mm Hg' in out('oCpp') and 'Below 60' in out('oCpp'), out('oCpp'))
    fill('cCppM', 90); fill('cCppI', 25)
    ok('CPP: 65 in range, ICP 25 flagged at 22', 'CPP 65 mm Hg' in out('oCpp') and '60 to 70' in out('oCpp') and '22' in out('oCpp'), out('oCpp'))
    fill('cCppM', 110); fill('cCppI', 10)
    ok('CPP: 100 flags SIBICC not-to-use', 'SIBICC' in out('oCpp'), out('oCpp'))
    # burns: 39.11 worked examples
    fill('cBuW', 80); fill('cBuT', 30)
    ok('burn: 80 kg 30% = 300 mL/hr, 4,800 mL, rule of 10 = 300', 'Starting rate 300 mL/h' in out('oBu') and '4,800 mL' in out('oBu') and '= 300 mL/h' in out('oBu'), out('oBu'))
    fill('cBuW', 100); fill('cBuT', 40)
    ok('burn: 100 kg 40% = 500 mL/hr; rule of 10 = 600', 'Starting rate 500 mL/h' in out('oBu') and '= 600 mL/h' in out('oBu'), out('oBu'))
    fill('cBuW', 70); fill('cBuT', 15)
    ok('burn: under 20% flagged', 'Under 20%' in out('oBu'))
    fill('cBuW', 35); ok('burn: rule of 10 not for under 40 kg', '40 kg or more' in out('oBu'))
    # GCS NT
    for k, v in (('E', '1'), ('V', 'T'), ('M', '1')):
        pg.click('.sgrp[data-gcs="%s"] button[data-v="%s"]' % (k, v)); pg.wait_for_timeout(40)
    ok('GCS: intubated shows VNT and no total', 'E1 VNT M1' in out('oGcs') and 'no total' in out('oGcs'), out('oGcs'))
    ok('GCS: button reads NT Not testable', 'NT Not testable' in pg.inner_text('.sgrp[data-gcs="V"]'))
    ok('page fits 390 px', pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
    pg.evaluate("location.hash='#/lookup'"); pg.wait_for_timeout(500); pg.click('.lktabs button[data-tab="labs"]'); pg.wait_for_timeout(300)
    ok('Quick lookup: anion gap shows the lab-specific range', ('3–11' in pg.inner_text('#content') or '3 to 11' in pg.inner_text('#content')) and '~8–12' not in pg.inner_text('#content'))
    b.close()
ok('no page errors', not errs, str(errs[:4]))
n = sum(1 for _, c in res if c)
print('\n%d of %d PASS' % (n, len(res)))
sys.exit(0 if n == len(res) else 1)
