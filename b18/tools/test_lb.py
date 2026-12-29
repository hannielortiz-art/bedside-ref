# LB1, LB2a, LB2b and LB2c: Section 51 lab tables (10 groups, 83 rows after LB2c, specialty tags), 29.5 TEG/ROTEM ranges, and the Quick
# lookup Labs tab specialty filter and search.
# Playwright at 390 px and 320 px, three themes, axe. Run in the cloud after cloud_build.py build: python3 test_lb.py
import os, re, sys, subprocess, json
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
SRC = '/root/fg/src'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
WN = open(SRC + '/app-src/whatsnew.py', encoding='utf-8').read()
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
TAGS = ['Core', 'Sepsis', 'Cardiac', 'Neuro', 'Renal', 'Trauma and burns', 'GI and liver', 'Heme and oncology', 'Endocrine',
        'OB', 'Transplant', 'Toxicology']
GROUPS = ['Electrolytes, Kidney, and Acid-Base', 'Perfusion and Sepsis', 'Cardiac', 'Blood Count and Coagulation',
          'Liver and GI', 'Glucose and Metabolic', 'Neuro', 'Drug Levels', 'Toxicology', 'Trauma and OB']
NROWS = 83
OLD_IDS = ['lab-sodium', 'lab-potassium', 'lab-magnesium', 'lab-calcium-ionized', 'lab-phosphorus', 'lab-glucose',
           'lab-lactate', 'lab-hemoglobin', 'lab-platelets', 'lab-wbc', 'lab-inr', 'lab-troponin', 'lab-anion-gap']

# ---------------- sources (both editions) ----------------
for ed, fn in [('General', '3_general_source.html'), ('Reston', '2_current_source.html')]:
    T = open(SRC + '/' + fn, encoding='utf-8').read()
    a = T.index('<h2 id="s34">'); z = T.index('<h2', a + 10); sec = T[a:z]
    tabs = re.findall(r'<table[^>]*class="labt"[^>]*>.*?</table>', sec, re.S)
    ok('%s: 10 labt tables' % ed, len(tabs) == 10, len(tabs))
    rows = [r for t in tabs for r in re.findall(r'<tr>(.*?)</tr>', t, re.S) if '<th' not in r]
    ok('%s: 83 lab rows, 6 cells each' % ed, len(rows) == NROWS and all(len(re.findall(r'<td>', r)) == 6 for r in rows), len(rows))
    tagcells = [re.sub(r'<[^>]+>', '', re.findall(r'<td>(.*?)</td>', r, re.S)[-1]) for r in rows]
    ok('%s: every Specialties cell uses known tags' % ed, all(t and all(x.strip() in TAGS for x in t.split(',')) for t in tagcells))
    h4 = [re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<h4[^>]*>(.*?)</h4>', sec[:sec.index('51.A Order')], re.S)]
    ok('%s: group headings in order' % ed, h4 == GROUPS, h4)
    new = sec[sec.index('Reference Ranges and Action Thresholds'):sec.index('Blood gas limits: 25.2.')]
    ok('%s: no em dash in the new tables, intro and box' % ed, '&mdash;' not in new and '—' not in new)
    ok('%s: new text names no hospital or state' % ed, not re.search(r'Reston|HCA|Virginia|Expanse', new))
    refs = sec[sec.index('Sources for Section 51'):]
    for k in ('ABIM laboratory test reference ranges', 'Spasovski G', 'Alfonzo A', 'KDIGO clinical practice guideline for acute kidney',
              'Gotfried J', 'da Silva JSV', 'Umpierrez GE', 'Prescott HC', 'Singer M, Deutschman', 'Rossaint R',
              'Natriuretic peptide B type test', 'ENTRESTO', 'Malkina A', 'Metcalf RA', 'Interpretation of blood clotting',
              'Glycemic goals, hypoglycemia', 'Carson JL', 'Thygesen K', 'Sadjadi SA',
              'Pfizer Laboratories Div Pfizer Inc (Hospira). Heparin', 'Levy JH, Staudinger', 'Charbit B', 'Taylor FB Jr',
              'Volod O', 'Zheng XL, Vesely SK', 'Zini G', 'pocket guide for the clinician (2018 ASH', 'Freifeld AG', 'Kwo PY',
              'Tenner S', 'Vilstrup H', 'acute (fulminant) liver failure', 'KDIGO 2024 clinical practice guideline',
              'Mayo Clinic Laboratories. Cystatin C',
              'Diagnosis and classification of diabetes', 'Annane D, Pastores SM', 'Boucai L', 'DIPRIVAN (propofol)', 'Howard SC',
              'The Management of Traumatic Brain Injury', 'Cook AM, Morgan Jones', 'Hoh BL', 'CEREBYX', 'Valproate sodium injection',
              'Klein RS', 'PROGRAF', 'Argatroban injection', 'Tomaselli GF', 'Rybak MJ', 'Aminoglycosides. Merck', 'Lanoxin (digoxin)',
              'Diabetes care in the hospital', 'Dart RC, Mullins ME', 'Acetaminophen poisoning. Merck', 'Aspirin and other salicylate',
              'Chary M', 'Extracorporeal treatment for ethylene glycol', 'Lynd LD', 'Carbon monoxide poisoning. Merck', 'PROVAYBLUE',
              'Chen RJ, Nappe TM', 'Lithium carbonate capsules', 'Decker BS', 'Milone MC', 'Magnesium sulfate in water for injection',
              'Dulay AT'):
        ok('%s: Section 51 lists %s' % (ed, k), k in refs)
    ok('%s: no Additional sources left in 51' % ed, 'Additional sources' not in refs)
    ok('%s: 51 citations at least 140' % ed, sec.count('<sup class="cite">') >= 140, sec.count('<sup class="cite">'))
    for gone in ('Commonly cited critical', 'pick up the phone', 'closing the gap', 'INR &gt;5'):
        ok('%s: old 51 wording gone: %s' % (ed, gone), gone not in sec)
    a7 = T.index('<h3 id="x27-7">'); z7 = T.index('<h3', a7 + 10); s7 = T[a7:z7]
    ok('%s: 27.7 ABIM normals' % ed, all(x in s7 for x in ('136 to 145<br>mEq/L', 'Total 8.6 to 10.2 mg/dL', 'Ionized 1.16 to 1.31',
                                                         '1.6 to 2.6<br>mg/dL', '3.0 to 4.5<br>mg/dL', '98 to 106<br>mEq/L')))
    a6 = T.index('<h3 id="x27-6">'); z6 = T.index('<h3', a6 + 10); s6 = T[a6:z6]
    ok('%s: 27.6 ranges, FENa over 3%%, FEUrea over 50%%' % ed, 'Women 0.50 to 1.10' in s6 and '8 to 20 mg/dL' in s6 and 'over 3% an intrinsic' in s6 and 'over 50%' in s6 and 'CK &lt;200' not in s6)
    ok('%s: FENa over 2%% gone everywhere' % ed, '&gt;2% intrinsic' not in T and 'FENa &gt;2%' not in T)
    a5 = T.index('<h3 id="x29-5">'); z5 = T.index('<h3', a5 + 10); s5 = T[a5:z5]
    ok('%s: 29.5 old approximate normals gone, analyzer range x5' % ed, '~4&ndash;8 min' not in s5 and '~55&ndash;73' not in s5 and s5.count('Your analyzer’s printed range') == 5)
    ok('%s: 29.5 ROTEM names and cited paragraph' % ed, 'ROTEM: CT' in s5 and 'ROTEM: MCF' in s5 and 'not interchangeable between devices' in s5 and s5.count('<sup class="cite">') >= 3)
    a9 = T.index('<h2 id="s29">'); z9 = T.index('<h2', a9 + 10)
    ok('%s: Section 29 lists Volod 2022' % ed, 'Volod O' in T[a9:z9][T[a9:z9].index('Sources for Section 29'):])
    ok('%s: Liver and GI rows in order' % ed, [re.sub(r'<[^>]+>', '', re.findall(r'<td>(.*?)</td>', r, re.S)[0]) for r in re.findall(r'<tr>(.*?)</tr>', tabs[4], re.S) if '<th' not in r] == ['AST', 'ALT', 'Alkaline phosphatase', 'Bilirubin (total and direct)', 'Albumin', 'Ammonia', 'Lipase'])
    names = lambda t: [re.sub(r'<[^>]+>', '', re.findall(r'<td>(.*?)</td>', r, re.S)[0]) for r in re.findall(r'<tr>(.*?)</tr>', t, re.S) if '<th' not in r]
    ok('%s: Glucose and metabolic rows in order (LB2b)' % ed, names(tabs[5]) == ['Glucose', 'Beta-hydroxybutyrate', 'HbA1c', 'Cortisol', 'TSH and free T4', 'Triglycerides', 'Uric acid'], names(tabs[5]))
    ok('%s: Neuro rows in order' % ed, names(tabs[6]) == ['Sodium in SAH and TBI', 'Serum osmolality and osmolar gap (mannitol)', 'Phenytoin (total and free)', 'Valproate', 'CSF basics'], names(tabs[6]))
    ok('%s: Drug levels rows in order' % ed, names(tabs[7]) == ['Vancomycin (AUC and trough)', 'Aminoglycosides (gentamicin, tobramycin, amikacin)', 'Digoxin', 'Tacrolimus (transplant levels)', 'Argatroban (heparin: see aPTT and Anti-Xa)', 'DOAC levels (apixaban, rivaroxaban, edoxaban, dabigatran)'], names(tabs[7]))
    ok('%s: Transplant tag used' % ed, any('Transplant' in t for t in tagcells))
    ok('%s: every Drug levels row points to 51.B or its timing' % ed, all('51.B' in r for r in re.findall(r'<tr>(.*?)</tr>', tabs[7], re.S)[1:4]))
    ok('%s: Toxicology rows in order (LB2c)' % ed, names(tabs[8]) == ['Acetaminophen', 'Salicylate', 'Ethanol', 'Osmolar gap (toxic alcohols)', 'Carboxyhemoglobin', 'Methemoglobin', 'Lithium', 'Urine drug screen (limits)'], names(tabs[8]))
    ok('%s: Trauma and OB rows in order (LB2c)' % ed, names(tabs[9]) == ['Base deficit', 'Myoglobin', 'Magnesium on an infusion (preeclampsia)', 'HELLP laboratory tests (platelets, LDH, AST, and ALT)'], names(tabs[9]))
    ok('%s: LB2c rows each cited' % ed, all('<sup class="cite">' in r for t in tabs[8:10] for r in re.findall(r'<tr>(.*?)</tr>', t, re.S) if '<th' not in r))
    ok('%s: LB2c pointer lines' % ed, 'Digoxin levels and toxicity: the Digoxin row in Drug levels' in sec and 'the tumor lysis panel is in the Uric acid row' in sec)
    a4 = T.index('<h3 id="x30-4">'); z4 = T.index('<h3', a4 + 10); s4 = T[a4:z4]
    ok('%s: 30.4 lithium row cited (LB2c)' % ed, '0.6&ndash;1.2 mEq/L' not in s4 and 'Label targets: 0.8 to 1.2 mEq/L' in s4 and s4.count('<sup class="cite">') >= 6, s4.count('<sup class="cite">'))
    ok('%s: new rows cited (Glucose 6, Neuro 5, Drugs 6 rows each with a citation)' % ed, all('<sup class="cite">' in r for t in tabs[5:8] for r in re.findall(r'<tr>(.*?)</tr>', t, re.S) if '<th' not in r and 'Glucose</td>' not in r))

# ---------------- app ----------------
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(900)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400)
    if pg.is_visible('#tourSkip'): pg.click('#tourSkip'); pg.wait_for_timeout(300)
    LK = pg.evaluate("JSON.parse(document.getElementById('meta').textContent).lookup")
    labs = LK['labs']
    ok('META: 83 lab values', len(labs) == NROWS, len(labs))
    ok('META: groups in order', LK['labgroups'] == GROUPS, LK['labgroups'])
    ok('META: every row has range, threshold, why, report and tags', all(x['n'] and x['c'] and x['y'] and x['r'] and x['s'] for x in labs))
    ok('META: tags known and in filter order', all(t in TAGS for x in labs for t in x['s']) and LK['labtags'] == [t for t in TAGS if any(t in x['s'] for x in labs)], LK['labtags'])
    ids = [x['id'] for x in labs]
    ok('META: row ids unique', len(ids) == len(set(ids)))
    ok('META: old row ids kept', all(i in ids for i in OLD_IDS), [i for i in OLD_IDS if i not in ids])
    ok('META: 6 tubes and 13 draw times', len(LK['tubes']) == 6 and len(LK['timing']) == 13)
    ok("What's new November 27 entry", "'date': 'November 27, 2026'" in WN and 'Specialty filter' in WN)
    ok("What's new November 27 second update (LB2a)", "'date': 'November 27, 2026, second update'" in WN and '54 lab values' in WN)
    ok("What's new November 27 third update (LB2b)", "'date': 'November 27, 2026, third update'" in WN and '71 lab values' in WN and 'Transplant' in WN)
    ok("What's new November 28 entry (LB2c)", "'date': 'November 28, 2026'" in WN and '83 lab values' in WN and 'Toxicology' in WN)
    ok('META: Transplant chip tag present', 'Transplant' in LK['labtags'] and len(LK['labtags']) == 12, LK['labtags'])
    pg.evaluate("location.hash='#/lookup'"); pg.wait_for_timeout(400)
    ok('chips hidden on Drugs', pg.is_hidden('.lkspec'))
    pg.click('.lktabs button[data-tab="labs"]'); pg.wait_for_timeout(200)
    ok('chips shown on Labs', pg.is_visible('.lkspec'))
    chips = pg.eval_on_selector_all('.lkspec button', 'b=>b.map(x=>x.textContent)')
    ok('chips: All plus the tags', chips == ['All'] + LK['labtags'], chips)
    ok('chip group labelled', pg.get_attribute('.lkspec', 'role') == 'group' and pg.get_attribute('.lkspec', 'aria-label') == 'Specialty')
    ok('All pressed by default', pg.get_attribute('.lkspec button[data-spec="all"]', 'aria-pressed') == 'true')
    ok('107 lab rows (83 + 5 + 6 + 13)', pg.locator('#lklist a.lkrow').count() == 107, pg.locator('#lklist a.lkrow').count())
    heads = pg.eval_on_selector_all('#lklist h3.lkh', 'b=>b.map(x=>x.textContent)')
    ok('13 group heads', heads[:10] == GROUPS and len(heads) == 13 and heads[10].startswith('25.2') and heads[11].startswith('51.A') and heads[12].startswith('51.B'), heads)
    t = pg.inner_text('#lklist')
    ok('row shows range, threshold and report', 'Usual adult range' in t and 'Action threshold' in t and 'Report' in t)
    for tag in LK['labtags']:
        pg.click('.lkspec button[data-spec="%s"]' % tag); pg.wait_for_timeout(120)
        want = [x['id'] for x in labs if tag in x['s']]
        got = pg.eval_on_selector_all('#lklist a.lkrow', 'b=>b.map(x=>x.getAttribute("href").slice(1))')
        ok('filter %s shows exactly its %d rows' % (tag, len(want)), got == want, (len(got), len(want)))
    ok('filter note shown', 'are under All' in pg.inner_text('#lklist'))
    ok('pressed state follows', pg.get_attribute('.lkspec button[data-spec="%s"]' % LK['labtags'][-1], 'aria-pressed') == 'true')
    pg.click('.lkspec button[data-spec="Cardiac"]'); pg.wait_for_timeout(120)
    badge = pg.inner_text('.lktabs button[data-tab="labs"] .lkn')
    ok('tab badge follows the filter', badge == str(len([x for x in labs if 'Cardiac' in x['s']])), badge)
    pg.fill('#lkq', 'zzzq'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    ok('empty state offers all specialties', pg.locator('.lkempty button[data-spec="all"]').count() == 1)
    pg.click('.lkempty button[data-spec="all"]'); pg.wait_for_timeout(100)
    ok('Show all specialties resets the filter', pg.get_attribute('.lkspec button[data-spec="all"]', 'aria-pressed') == 'true')
    for q, want in [('ScvO2', 'lab-scvo2-and-svo2'), ('NT-proBNP', 'lab-nt-probnp'), ('refeeding', 'lab-phosphorus'), ('KDIGO', 'lab-creatinine'), ('Toxicology', 'lab-anion-gap'),
                    ('ADAMTS13', 'lab-adamts13-activity'), ('lipase', 'lab-lipase'), ('cystatin', 'lab-cystatin-c'), ('4Ts', 'lab-hit-antibody-pf4-and-sra'),
                    ('tacrolimus', 'lab-tacrolimus-transplant-levels'), ('osmolar gap', 'lab-serum-osmolality-and-osmolar-gap-mannito'), ('valproate', 'lab-valproate'),
                    ('Rybak', 'lab-vancomycin-auc-and-trough'), ('euthyroid', 'lab-tsh-and-free-t4'), ('PRES', 'lab-tacrolimus-transplant-levels'),
                    ('Rumack', 'lab-acetaminophen'), ('methylene blue', 'lab-methemoglobin'), ('fentanyl', 'lab-urine-drug-screen-limits'),
                    ('HELLP', 'lab-hellp-labs-platelets-ldh-ast-and-alt'), ('EXTRIP', 'lab-lithium'), ('base deficit', 'lab-base-deficit')]:
        pg.fill('#lkq', q); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
        got = pg.eval_on_selector_all('#lklist a.lkrow', 'b=>b.map(x=>x.getAttribute("href").slice(1))')
        ok('search %s finds %s' % (q, want), want in got, got[:6])
    pg.fill('#lkq', ''); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.click('.lkspec button[data-spec="Renal"]'); pg.wait_for_timeout(100)
    pg.click('a.lkrow[href="#lab-fena"]'); pg.wait_for_timeout(800)
    h = pg.evaluate('location.hash'); ok('FENa row opens Section 51', h.endswith('/lab-fena'), h)
    ok('row is a 6-cell chapter row', pg.evaluate("document.getElementById('lab-fena').querySelectorAll('td').length") == 6)
    ok('10 labt tables rendered', pg.evaluate("document.querySelectorAll('#content table.labt').length") == 10)
    pg.click('#backchip'); pg.wait_for_timeout(600)
    ok('back keeps Labs and the Renal filter', pg.get_attribute('.lktabs button[data-tab="labs"]', 'aria-pressed') == 'true' and pg.get_attribute('.lkspec button[data-spec="Renal"]', 'aria-pressed') == 'true')
    ff = pg.evaluate("getComputedStyle(document.querySelector('.lkspec button')).fontFamily")
    ok('chip digits font first', ff.replace('"', "'").startswith("'BR Digits'"), ff)
    ff = pg.evaluate("getComputedStyle(document.querySelector('#lklist .lkkv')).fontFamily")
    ok('row digits font first', ff.replace('"', "'").startswith("'BR Digits'"), ff)
    for w in (390, 320):
        pg.set_viewport_size({'width': w, 'height': 800}); pg.wait_for_timeout(200)
        ok('no page overflow at %d px' % w, not pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"))
    pg.set_viewport_size({'width': 390, 'height': 844})
    for th, js in [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
                   ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
                   ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]:
        pg.evaluate(js); pg.wait_for_timeout(150)
        v = axe(pg); ok('axe zero, Labs with a filter, %s' % th, not v, v)
        if th == 'light': pg.screenshot(path='/home/claude/tests/lb_labs_renal.png', full_page=False)
        pg.click('.lkspec button[data-spec="all"]'); pg.wait_for_timeout(100)
        v = axe(pg); ok('axe zero, Labs all, %s' % th, not v, v)
        pg.click('.lkspec button[data-spec="Renal"]'); pg.wait_for_timeout(100)
    pg.evaluate("document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')")
    pg.evaluate("location.hash='#/lab-sodium'"); pg.wait_for_timeout(900)
    v = axe(pg); ok('axe zero, Section 51 chapter', not v, v)
    pg.screenshot(path='/home/claude/tests/lb_s51.png')
    ok('no console errors', not errs, errs[:3])
    b.close()
print('%d/%d PASS' % (sum(r[1] for r in res), len(res)))
