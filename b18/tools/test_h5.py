# H4b (+ L5a, L5b and L5c checks): Section 50.7 checked against DailyMed labels and added to the Quick lookup Infusions tab (390 px).
# ED0 (Dec 14, 2026): expected ranges now read "N to M" (house style).
# Run in the cloud after cloud_build.py build: python3 test_h5.py
import re
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
HTML = open(APP + '/index.html', encoding='utf-8').read()
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
i7 = HTML.index('<h3 id="x33-7">'); S7 = HTML[i7:HTML.index('<h3 id="x33-8">', i7)]
ok('17 label-checked rows in 50.7', S7.count('class="lbl"') == 17, S7.count('class="lbl"'))
ok('two tables in 50.7 (label rows, then non-drug rows)', S7.count('<table') == 2 and S7.index('Label use and dosing') < S7.index('Infusions that are not single drugs have no drug label'))
second = S7[S7.index('Infusions that are not single drugs have no drug label'):]
ok('non-drug rows kept, not label-checked', all(x in second for x in ['TPN / lipids', 'Tube feeding', 'Continuous bladder irrigation']) and 'class="lbl"' not in second)
names = [re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<tr[^>]*class="lbl"[^>]*><td><strong>(.*?)</strong>', S7)]
T7 = re.sub(r'<sup class="cite">.*?</sup>', '', S7); T7 = re.sub(r'<(?!/?(?:table|tr|td|th|sub|sup)\b)[^>]+>', '', T7)
ok('one drug per row', names == ['Insulin (regular, IV)', 'Heparin', 'Argatroban', 'Bivalirudin', 'Sodium bicarbonate', 'Potassium chloride',
                                 'Magnesium sulfate', 'Potassium phosphates', 'Calcium chloride', 'Calcium gluconate', 'Octreotide',
                                 'Esomeprazole (IV PPI)', 'Levetiracetam', 'Fosphenytoin', 'Valproate', 'Nimodipine', 'Desmopressin (DDAVP)'], names)
for old in ['VTE ~80 units/kg', 'Insulin waits until', 'divide the\ndose rather than skipping', 'Rarely indicated\nroutinely',
            'Splanchnic vasoconstriction.', 'Potassium is NEVER IV push', 'Antiepileptics</strong> (levetiracetam']:
    ok('old wording gone: %s' % old[:30].replace('\n', ' '), old not in S7 and old not in T7)
for new in ['then 20,000 to 40,000 units every 24 hours', 'adjust to an aPTT 1.5 to 3 times baseline', '1 mg/kg/h when creatinine clearance is below 30',
            'Usually no faster than 10 mEq/h', 'Check the patellar reflex', 'Maximum rate (age 12 and older) 6.8 mmol phosphorus/h', 'no faster than 1 mL/min',
            'decreases splanchnic blood flow', 'then 8 mg/h for a total of 72 hours', 'never faster than 150 mg PE/min',
            'Never IV or by any other parenteral route', 'labeled only for vasodilatory shock', 'Section 18 (Insulin infusion) and 27.16']:
    ok('label wording present: %s' % new[:30], new in T7)
setids = ['afca6e80-a802-49fb-a978-5fe28a173001', '92a6f533-1a3d-4734-b413-d245592454e3', 'dfa5d325-f609-4c9a-aaae-1a17df47da1e',
          '50975be1-6d1f-497c-b989-1825a0fae1a7', '3737e5e5-2296-4a3d-b8f1-dfea1eff1927', '092ddee4-572d-4771-8d95-880cea01097e',
          'e175d329-315f-4f3b-bb4c-06ad4e042967', '475f5cd7-45bd-412a-b419-9962585d6cda', '90b8936e-61f2-5318-e053-2995a90aac44',
          '0deed071-d89d-420e-b4b4-797dce0ad8f0', '4e2c9856-1836-49f0-9472-4dbeeb408f39', '45a15ba2-2aae-4edc-beaa-4a2357d87f32',
          'c6d5784d-abf9-45fe-ac5a-d5c53bd50f7e', 'de5a6711-4abb-4c3d-a18b-266b094ace11', 'c572ece7-03d3-4c2a-aeb5-61f2023b28ea',
          'e660fa26-b5c4-4d6d-8887-9e22b6666a10', 'a323ebd8-ef1b-439b-93d1-ba73a5b0127d', '651f6fee-a2c7-431b-8d5d-58b156c72244']
ok('18 label set IDs in the Section 50 list', all(('setid=' + x) in HTML for x in setids), [x for x in setids if ('setid=' + x) not in HTML])
# L5a (Nov 26, 2026): the non-drug rows are cited; 27.8 octreotide and antibiotics cited
rows2 = re.findall(r'<tr><td><strong>(?:TPN / lipids|Tube feeding|Continuous bladder irrigation)</strong>.*?</tr>', second, re.S)
ok('L5a: three non-drug rows, each cited', len(rows2) == 3 and all(x.count('<sup class="cite"') >= 3 for x in rows2), [x.count('<sup class="cite"') for x in rows2])
ok('L5a: "not yet checked" and "never stop abruptly" gone', 'not yet checked' not in S7 and 'never stop abruptly' not in S7)
for new in ['makes no recommendation either way on a designated lumen', 'Stopping PN abruptly is usually tolerated in adults',
            'True urine output = total drained minus irrigant instilled', 'turn off the irrigation and check the catheter']:
    ok('L5a wording present: %s' % new[:30], new in T7)
i8 = HTML.index('<h3 id="x27-8">'); S8 = HTML[i8:HTML.index('<h3', i8 + 10)]
T8 = re.sub(r'<sup class="cite">.*?</sup>', '', S8); T8 = re.sub(r'<[^>]+>', '', T8)
ok('L5a: 27.8 octreotide wording', '(splanchnic vasoconstriction)' not in S8 and 'Octreotide decreases splanchnic blood flow.' in T8 and 'often forgotten' not in T8)
ok('L5a: 27.8 new sentences cited', S8.count('<sup class="cite"') >= 5, S8.count('<sup class="cite"'))
ok('L5a: new sources listed', all(x in HTML for x in ['Gralnek IM', 'Chavez-Tapia NC', 'Stout SM, Cober MP', 'Hartl WH', 'Klompas M, Branson R', 'Chan LN', 'Agency for Clinical Innovation']))
# L5b (Nov 26, 2026): 28.9 PN aligned with 50.7; 22.35 AF after cardiac surgery and 21.11 class Ib cited
def sub(hid):
    a = HTML.index('<h3 id="%s">' % hid); s = HTML[a:HTML.index('<h3', a + 10)]
    return s, re.sub(r'<[^>]+>', '', re.sub(r'<sup class="cite">.*?</sup>', '', s))
S289, T289 = sub('x28-9')
ok('L5b: 28.9 old PN wording gone', 'Never abruptly discontinue' not in S289 and 'dedicated line or lumen' not in S289 and 'have D10 available' not in S289)
for new in ['makes no recommendation either way on a designated PN lumen', 'Stopping PN abruptly is usually tolerated in adults',
            'Rebound hypoglycemia is rare but can happen', 'hepatic complications may occur in 15', 'within 24 hours of starting the infusion']:
    ok('L5b 28.9 wording present: %s' % new[:30], new in T289)
ok('L5b: 28.9 child taper line removed (AF2, adult only)', 'matters more in children' not in T289)
ok('L5b: 28.9 PN cited (hub line kept + 8 new)', S289[S289.index('Parenteral Nutrition (PN)'):].count('<sup class="cite"') >= 9, S289[S289.index('Parenteral Nutrition (PN)'):].count('<sup class="cite"'))
S2235, T2235 = sub('x22-35')
ok('L5b: 22.35 POAF wording', 'usually starts with rate control' not in T2235 and 'rate control and rhythm control are both acceptable first steps' in T2235 and 'for 60 days after surgery unless complications develop' in T2235)
box = S2235[S2235.index('rate control and rhythm control are both acceptable'):]; box = box[:box.index('</div>')]
ok('L5b: 22.35 POAF box cited', box.count('<sup class="cite"') >= 5, box.count('<sup class="cite"'))
S2111, T2111 = sub('x21-10')
ok('L5b: 21.11 Ib cell', 'Hepatically cleared' not in T2111 and 'Its clearance follows liver blood flow' in T2111)
ib = S2111[S2111.index('Metabolized mainly in the liver'):]; ib = ib[:ib.index('</td>')]
ok('L5b: 21.11 Ib cell cited twice', ib.count('<sup class="cite"') == 2, ib.count('<sup class="cite"'))
# L5c (Nov 26, 2026): Section 25 H4a flags rewritten to the labels and cited
S259, T259 = sub('x25-9'); S2521, T2521 = sub('x25-21'); S2523, T2523 = sub('x25-23'); S2529, T2529 = sub('x25-29')
ok('L5c: 25.9 old succinylcholine wording gone', all(x not in T259 for x in ['Raises serum potassium in everyone', 'When in doubt in an ICU patient',
   '~1.5 mg/kg IV', 'crush injury or rhabdomyolysis', 'should be available']))
ok('L5c: 25.9 label wording', 'Label: average 0.6 mg/kg IV for intubation' in T259 and 'usually peaks 7' in T259 and 'Label RSI dose 0.6' in T259)
sux = S259[S259.index('Label: average 0.6'):]; sux = sux[:sux.index('<strong>Vecuronium / cisatracurium')]
ok('L5c: 25.9 succinylcholine and rocuronium rows cited (9)', sux.count('<sup class="cite"') == 9, sux.count('<sup class="cite"'))
ok('L5c: 25.21 fentanyl and morphine', 'hemodynamically friendly' not in T2521 and 'neurotoxicity' not in T2521 and 'terminal half-life 219 minutes' in T2521 and 'M3G and M6G' in T2521)
fm = S2521[S2521.index('Boluses and infusion per your protocol'):]; fm = fm[:fm.index('Remifentanil')]
_h = fm.find('Hydromorphone'); fm = fm[:fm.rfind('<tr', 0, _h)] + fm[fm.index('</tr>', _h):]   # L5f cited the hydromorphone row between them
ok('L5c: 25.21 fentanyl and morphine rows cited (8)', fm.count('<sup class="cite"') == 8, fm.count('<sup class="cite"'))
ok('L5c: 25.23 old wording gone', all(x not in T2523 for x in ['No analgesia.', 'Mild analgesic effect only', 'Rarely used in the ICU', 'supportive care and time', 'Should be available whenever']))
ok('L5c: 25.23 new wording', all(x in T2523 for x in ['Treat pain separately (25.21):', 'Use with caution in the ICU:', 'for up to 120 minutes', 'cisatracurium is a benzylisoquinolinium.', 'for those 7 days']))
ok('L5c: 25.23 sugammadex availability tagged', 'unit policy. Institutional variation' in re.sub(r'\s+', ' ', T2523))
fs = S2523[S2523.index('Use with caution in the ICU'):]; fs = fs[:fs.index('<strong>Neostigmine')]
ok('L5c: 25.23 flumazenil and sugammadex cited (10)', fs.count('<sup class="cite"') == 10, fs.count('<sup class="cite"'))
ok('L5c: 25.29 vecuronium and succinylcholine', 'accumulates significantly' not in T2529 and 'never an infusion' not in T2529 and 'Recovery is prolonged in cirrhosis or cholestasis.' in T2529 and 'phase II block' in T2529)
ok('L5c: 25.29 SCCM cites (2) and table cites (6)', S2529.count('<sup class="cite"') >= 8, S2529.count('<sup class="cite"'))
i25 = HTML.index('id="s25"'); L25 = HTML[i25:HTML.index('<h2', i25 + 10)]
ok('L5c: 10 sources in the Section 25 list', all(x in L25 for x in ['fb08161e-7711-406d-e7b3-ea4515c07983', 'd3a172a5-01ab-47d8-92ac-a8539b1d4dc4', 'dceeec01-2910-4489-8d70-9c0c711d17ab',
   '5171d883-fe8f-482c-97ab-40b00975b64a', 'ce5db1c2-feb1-4ad2-847a-d02e865bd47e', 'be420e8b-bcb0-49b5-bb4d-1df8b9959809', '5cec3b97-5183-4a9d-accd-21e76c99d3dd',
   'a72d9fc1-121c-455d-93a9-002378c9968f', 'Murray MJ, DeBlock H', 'Renew JR, Ratzlaff R']))
ok('L5c: Murray entry no longer marked abstract-only', 'read in the published abstract' not in L25 and 'Murray MJ, DeBlock H' in L25)
S278, T278 = sub('x27-8')
th = re.search(r'restrictive threshold \((?:~Hgb 7|hemoglobin about 7 g/dL)\)</strong> in most patients(<sup class="cite"><a href="#(r-s27-\d+)">)', S278)
ok('L5c: 27.8 threshold clause cited (Carson 2021)', th and 'CD002042.pub5' in HTML[HTML.index('id="%s"' % th.group(2)):][:600])
i27 = HTML.index('id="s27"'); L27 = HTML[i27:HTML.index('<h2', i27 + 10)]
ok('L5c: Carson 2021 Cochrane in the Section 27 list', 'CD002042.pub5' in L27)
hb = S7[S7.index('Head of bed 30'):]; hb = hb[:hb.index('for ventilated adults')]
ok('L5c: 50.7 head of bed clause cited (AACN)', '<sup class="cite"' in hb, hb[-120:])
ok('L5c: AACN 2016 in the Section 50 list', 'aacn.org/newsroom/aspiration-prevention' in HTML[HTML.index('id="s33"'):])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("d=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify(1))}", DISC)
    pg.reload(); pg.wait_for_timeout(700)
    pg.evaluate("location.hash='#/x33-7'"); pg.wait_for_timeout(600)
    info = pg.evaluate("""()=>{const ch=document.querySelector('section.chap'); const a=document.getElementById('x33-7'), z=document.getElementById('x33-8');
      const rows=[...ch.querySelectorAll('tr.lbl')].filter(r=>(a.compareDocumentPosition(r)&4)&&(r.compareDocumentPosition(z)&4));
      const ids=new Set([...ch.querySelectorAll('[id]')].map(e=>e.id));
      const refs=rows.flatMap(r=>[...r.querySelectorAll('sup.cite a')].map(a=>a.getAttribute('href').slice(1)));
      return {rows: rows.length, refs: refs.length, missing: refs.filter(x=>!ids.has(x)).length, uncited: rows.filter(r=>!r.querySelector('sup.cite')).length}}""")
    ok('50.7 rows rendered with citations', info['rows'] == 17 and info['refs'] >= 90 and info['uncited'] == 0, info)
    ok('every citation resolves', info['missing'] == 0, info)
    pg.evaluate("location.hash='#/lookup'"); pg.wait_for_timeout(400)
    pg.click('.lktabs button[data-tab="inf"]'); pg.wait_for_timeout(150)
    t = pg.inner_text('#lklist')
    ok('50.7 field label in the tab', 'Key nursing points' in t)
    pg.fill('#lkq', 'heparin'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    rows = pg.eval_on_selector_all('#lklist a.lkrow b', 'b=>b.map(x=>x.textContent)')
    ok('heparin first when named', rows[:1] == ['Heparin'], rows)
    pg.fill('#lkq', 'hypophosphatemia'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    rows = pg.eval_on_selector_all('#lklist a.lkrow b', 'b=>b.map(x=>x.textContent)')
    ok('filter by text finds potassium phosphates', 'Potassium phosphates' in rows, rows)
    pg.fill('#lkq', 'tube feeding'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    ok('non-drug rows are not in the tab', pg.locator('#lklist a.lkrow').count() == 0)
    pg.fill('#lkq', 'nimodipine'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.click('#lklist a.lkrow'); pg.wait_for_timeout(700)
    ok('row opens the book row', pg.evaluate("location.hash").endswith('inf-nimodipine'), pg.evaluate('location.hash'))
    ok('book row visible', pg.locator('tr#inf-nimodipine').count() == 1 and pg.is_visible('tr#inf-nimodipine'))
    pg.screenshot(path='/home/claude/tests/h5_row.png', full_page=False)
    pg.go_back(); pg.wait_for_timeout(500)
    pg.fill('#lkq', 'potassium'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.screenshot(path='/home/claude/tests/h5_inf.png', full_page=False)
    ok('no console errors', not errs, errs[:3])
    b.close()
print('%d/%d PASS' % (sum(r[1] for r in res), len(res)))
