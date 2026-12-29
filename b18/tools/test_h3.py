# H3: Section 50.3 and 50.4 checked against DailyMed labels, the Quick lookup Infusions tab, and the CIWA-Ar wording (390 px).
# Run in the cloud after cloud_build.py build: python3 test_h3.py
import re
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
HTML = open(APP + '/index.html', encoding='utf-8').read()
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
# static checks: book text
ok('52 label-checked rows in Section 50', HTML.count('class="lbl"') == 52, HTML.count('class="lbl"'))
i50 = HTML.index('<h3 id="x33-3">'); S50 = HTML[i50:HTML.index('<h3 id="x33-5">', i50)]
for old in ['~0.01&ndash;0.1+', 'Usually fixed 0.03 units/min', 'Works in acidosis.', 'q12h tubing changes', 'Headache is universal',
            '~5&ndash;15 mg/hr', 'the most forgiving beta blocker', 'Reduce\ndose in HF, shock']:
    ok('old wording gone: %s' % old[:30], old not in S50)
for new in ['Start 8 to 12 mcg/min; typical maintenance 2 to 4 mcg/min', 'Septic shock: 0.05 to 2 mcg/kg/min',
            'Septic shock: start 0.01 units/min', 'Infusion 10 mg/h (5 for some)', 'Load 150 mg over 10 min',
            'labeled only for term and near-term newborns']:
    ok('label wording present: %s' % new[:30], new in HTML)
setids = ['2c7dd2b0-cc10-4db6-bf56-6eb154ebeb10', 'b1147beb-743e-4c62-8927-91192447f8b8', '3b7a4364-668d-4eb2-a20c-04adc35aabe4',
          'bf7daa65-2a6c-4d59-a6f3-3af70edcc7e2', '9989b253-dcf5-7318-e053-2995a90a2890', '6b17b98b-e06d-42ed-925f-69aa2699dead',
          '8fd0f93a-6150-4020-b7ee-4b95b520f6ce', 'c265d69a-3efe-4107-9a9e-e6fd3d531c48', '86b2455a-0489-405e-bd0b-9f79d3c5350d',
          '5749599d-ff2a-42e4-aa72-cd25013feee8', 'f9290625-b723-4eda-bab8-a97bef6041f6', '457a026c-ebce-4701-9deb-2d7652759a99',
          '5acf0836-93ff-4064-b888-3f560e8a558d', '220a07b8-5c68-41a3-8705-fd91f14c50b4', 'd3579d45-a964-40fe-e3a2-a3a997c8b7b9',
          'bba03666-ff4f-4bf6-fa92-78e1ec2d9073', 'e9108958-b8d7-4fba-87c3-9a32990de551', 'f21512ea-c7c3-4766-b976-b2c0b5616bf0',
          '17e47845-daad-434c-a784-6d3875b0d704', '22ca78b4-f5a3-4144-cf89-5f633acf1e6d', '762b51be-1893-4cd1-9511-e645fc420d3a',
          'df502787-46ec-4dd1-a2c0-be90f6d95a5d']
ok('22 label set IDs in the Section 50 list', all(('setid=' + x) in HTML for x in setids))
ok('CIWA-Ar: serial additions prompt removed', 'Serial additions (add by 3s)' not in HTML and 'Serial additions (add by 3s)' not in JS)
ok('CIWA-Ar: form auditory prompt', HTML.count('Are you more aware of sounds around you?') >= 1 and 'Are you more aware of sounds around you?' in JS and 'harsher or louder' not in HTML + JS)
ok('CIWA-Ar: agitation 7 wording', 'paces back and forth during most of the interview' in HTML and 'paces back and forth during most of the interview' in JS)
ok('21.11 procainamide sentence cited and reworded', 'Procainamide is used in stable ventricular tachycardia and pre-excited AF' in HTML and 'Procainamide is used in stable wide-complex' not in HTML)
ok('22.35 amiodarone cell reworded', 'Reasonable for chemical cardioversion' in HTML and 'The usual ICU choice: safe with a weak ventricle' not in HTML)
ok('new sources listed (AF guideline in 50, StatPearls procainamide, Kido 2025)', 'NBK557788' in HTML and 'clc.70126' in HTML and HTML.count('Pritchard B, Thompson H') >= 3 and HTML.count('Kido K. Evaluating') >= 3)
ok('SSC 2026 entry with volume and DOI', 'Crit Care Med</em>. 2026;54(4):725-812' in HTML)
ok('23.25 cites the Sun epoprostenol label, no Flolan entry', 'db57e498-db20-45e8-8298-b0cf0811d270' in HTML and 'Flolan (epoprostenol sodium) for injection' not in HTML)
ok('23.25 INOmax entry names INO Therapeutics', 'Mallinckrodt; current label' not in HTML and 'INO Therapeutics LLC. <em>INOmax (nitric oxide)' in HTML)
ok('lidocaine in heart failure row text', 'starting at no more than 1 mg/min in heart failure' in HTML)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("d=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify(1))}", DISC)
    pg.reload(); pg.wait_for_timeout(700)
    # every cite marker in 50.3 and 50.4 points to a listed source
    pg.evaluate("location.hash='#/x33-3'"); pg.wait_for_timeout(600)
    info = pg.evaluate("""()=>{const ch=document.querySelector('section.chap'); const rows=[...ch.querySelectorAll('tr.lbl')];
      const ids=new Set([...ch.querySelectorAll('[id]')].map(e=>e.id));
      const refs=rows.flatMap(r=>[...r.querySelectorAll('sup.cite a')].map(a=>a.getAttribute('href').slice(1)));
      return {rows: rows.length, refs: refs.length, missing: refs.filter(x=>!ids.has(x)).length, uncited: rows.filter(r=>!r.querySelector('sup.cite')).length}}""")
    ok('rows rendered with citations', info['rows'] == 52 and info['refs'] >= 100 and info['uncited'] == 0, info)
    ok('every citation resolves', info['missing'] == 0, info)
    pg.evaluate("location.hash='#/lookup'"); pg.wait_for_timeout(400)
    pg.click('.lktabs button[data-tab="inf"]'); pg.wait_for_timeout(150)
    ok('Infusions tab pressed', pg.get_attribute('.lktabs button[data-tab="inf"]', 'aria-pressed') == 'true')
    ok('52 rows', pg.locator('#lklist a.lkrow').count() == 52)
    heads = pg.eval_on_selector_all('#lklist h3.lkh', 'h=>h.map(x=>x.textContent)')
    ok('grouped 50.3 to 50.7 (H4a adds 50.5, 50.6; H4b adds 50.7)', heads == ['50.3Vasopressors and Inotropes', '50.4Vasodilators and Antiarrhythmics', '50.5Analgesics and Sedatives', '50.6Paralytics (Neuromuscular Blocking Agents)', '50.7Other Common ICU Continuous Infusions'], heads)
    t = pg.inner_text('#lklist')
    ok('note says label doses', 'current US label on DailyMed' in t, t[:160])
    ok('field labels from the table', 'Label dosing' in t and 'Watch for' in t and 'Use and key nursing points' in t)
    ok('no citation numbers leak into rows', not re.search(r'mcg/min\[\d', t))
    pg.fill('#lkq', 'levo'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    rows = pg.eval_on_selector_all('#lklist a.lkrow b', 'b=>b.map(x=>x.textContent)')
    ok('nickname levo puts norepinephrine first', rows[:1] == ['Norepinephrine'], rows)
    pg.fill('#lkq', 'cyanide'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    rows = pg.eval_on_selector_all('#lklist a.lkrow b', 'b=>b.map(x=>x.textContent)')
    ok('filter by text finds nitroprusside', rows == ['Nitroprusside'], rows)
    pg.fill('#lkq', 'irrigation'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    ok('unchecked 50.7 non-drug rows are not in the tab', pg.locator('#lklist a.lkrow').count() == 0)
    pg.fill('#lkq', 'diltiazem'); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.click('#lklist a.lkrow'); pg.wait_for_timeout(700)
    ok('row opens the book row', pg.evaluate("location.hash").endswith('inf-diltiazem'), pg.evaluate('location.hash'))
    ok('book row exists and is visible', pg.locator('tr#inf-diltiazem').count() == 1 and pg.is_visible('tr#inf-diltiazem'))
    pg.go_back(); pg.wait_for_timeout(500)
    ok('back returns to Infusions', pg.evaluate('location.hash') == '#/lookup' and pg.get_attribute('.lktabs button[data-tab="inf"]', 'aria-pressed') == 'true')
    pg.fill('#lkq', ''); pg.dispatch_event('#lkq', 'input'); pg.wait_for_timeout(100)
    pg.screenshot(path='/home/claude/tests/h3_inf.png', full_page=False)
    # CIWA-Ar scorer wording
    pg.evaluate("location.hash='#/tools'"); pg.wait_for_timeout(500)
    ct = pg.inner_text('#ciwaItems')
    ok('scorer: form wording', 'Are you more aware of sounds around you?' in ct and 'during most of the interview' in ct and 'Serial additions (add' not in ct)
    ok('scorer still ten items', pg.locator('#ciwaItems .sstep').count() == 10)
    ok('no console errors', not errs, errs[:3])
    b.close()
print('%d/%d PASS' % (sum(r[1] for r in res), len(res)))
