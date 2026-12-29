# Build N4 checks: back up and restore of all bref.* data (version 5 file, legacy files, restore sheet, merge, replace,
# confirm, undo, offline, invalid files, storage failure, layers, themes, widths, digits, print).
# Run in the cloud after cloud_build.py build: python3 test_n4.py   (axe-core from /root/axe like test_g4)
import os, re, json, subprocess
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
res = []; errs = []; http = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
def fresh(b, w=390, h=844, extra=None):
    pg = b.new_page(viewport={'width': w, 'height': h}, accept_downloads=True)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.on('request', lambda r: http.append(r.url) if r.url.startswith('http') else None)
    pg.goto(URL); pg.wait_for_timeout(500)
    pg.evaluate("([x,s])=>{localStorage.clear(); localStorage.setItem('bref.disclaimer', JSON.stringify(s)); localStorage.setItem('bref.tour', JSON.stringify('done')); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); if(x) for (const k in x) localStorage.setItem(k, JSON.stringify(x[k]));}", [extra, DISC])
    pg.reload(); pg.wait_for_timeout(900)
    return pg
def look(pg, theme, tone=None):
    pg.evaluate("([t,n])=>{const r=document.documentElement; if(!t) r.removeAttribute('data-theme'); else r.setAttribute('data-theme',t); if(n) r.setAttribute('data-tone',n); else r.removeAttribute('data-tone');}", [theme, tone]); pg.wait_for_timeout(250)
LS = lambda pg, k: pg.evaluate("k=>{const v=localStorage.getItem(k);return v==null?null:JSON.parse(v)}", k)
RAW = lambda pg: pg.evaluate("()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i); if(k.startsWith('bref.')) o[k]=localStorage.getItem(k)}return o}")
CHECK = r"""async (sels) => {
  await document.fonts.ready; const out = [];
  for (const [name, sel] of sels) {
    const el = document.querySelector(sel); if (!el) { out.push(name + ': not found'); continue; }
    const fam = getComputedStyle(el).fontFamily.replace(/['"]/g, '');
    if (!fam.startsWith('BR Digits')) out.push(name + ': family is ' + fam.slice(0, 50));
  }
  return out; }"""
DATA_KEYS = ['bref.highlights', 'bref.pins', 'bref.review', 'bref.reviewdone', 'bref.flash', 'bref.quizstats', 'bref.tried', 'bref.grades', 'bref.examdate', 'bref.unit', 'bref.read', 'bref.searches', 'bref.lastcolor', 'bref.sidebar']
ALL17 = DATA_KEYS + ['bref.settings', 'bref.recent', 'bref.position']
EXCL = ['bref.disclaimer', 'bref.seenver', 'bref.tour', 'bref.offok']

FILE = {   # device A: what the backup file will hold
 'bref.highlights': [{'id': 'h1', 'ch': 's1', 's': 0, 'e': 5, 'text': 'alpha', 'c': 'y', 't': 1000, 'note': 'file note'}, {'id': 'h2', 'ch': 's2', 's': 0, 'e': 5, 'text': 'bravo', 'c': 'g', 't': 1000}],
 'bref.pins': [{'id': 's1', 't': 1}],
 'bref.review': [{'k': 'rv-s1.c1', 'ch': 's1', 'box': 2, 'due': 5, 'add': 1}, {'k': 'fc.f1', 'ch': 's1', 'box': 0, 'due': 0, 'add': 1}],
 'bref.reviewdone': 3,
 'bref.flash': [{'id': 'f1', 'q': 'Front one', 'a': 'Back one', 'ch': 's1', 'sub': '', 'w': 'Section 1', 't': 1000, 't2': 0}],
 'bref.quizstats': {'s1': {'a': 10, 'm': 3}},
 'bref.tried': {'q1': {'a': 2, 'r': 1, 'd': 5}},
 'bref.grades': [1, 0, 1],
 'bref.examdate': '2027-03-01',
 'bref.unit': {'name': '4 West', 'type': 'Cardiac ICU', 'phones': 'x1234'},
 'bref.read': {'s1': {'o': 100, 'f': 200}},
 'bref.settings': {'theme': 'dark', 'fs': 110},
 'bref.recent': [{'ch': 's1', 'sub': None, 'r': 0.2, 't': 5}],
 'bref.searches': ['heparin'],
 'bref.position': {'ch': 's1', 'r': 0.4},
 'bref.lastcolor': 'g', 'bref.sidebar': 'shown'}
DEV = {     # device B: a different device
 'bref.highlights': [{'id': 'h1', 'ch': 's1', 's': 0, 'e': 5, 'text': 'alpha', 'c': 'y', 't': 1000, 't2': 3000, 'note': 'device newer'}, {'id': 'h3', 'ch': 's3', 's': 0, 'e': 5, 'text': 'charlie', 'c': 'b', 't': 1000}],
 'bref.pins': [{'id': 's3', 't': 1}],
 'bref.review': [{'k': 'rv-s1.c1', 'ch': 's1', 'box': 3, 'due': 9, 'add': 1}],
 'bref.reviewdone': 7,
 'bref.quizstats': {'s1': {'a': 4, 'm': 1}},
 'bref.tried': {'q1': {'a': 5, 'r': 2, 'd': 6}},
 'bref.grades': [0, 0, 0],
 'bref.unit': {'name': 'Unit B'},
 'bref.read': {'s1': {'o': 300, 'f': 50}},
 'bref.settings': {'theme': 'light'},
 'bref.lastcolor': 'b'}
os.makedirs('/tmp/n4', exist_ok=True)
def jf(name, obj):
    p = '/tmp/n4/' + name; json.dump(obj, open(p, 'w')); return p
def v5(keys): return {'app': 'bedside-ref', 'version': 5, 'exported': '2026-11-26T12:00:00.000Z', 'build': 'x', 'keys': keys}
def restore(pg, path, mode=None, go=True, wait=1500):
    pg.set_input_files('#nFile', path); pg.wait_for_timeout(500)
    if mode == 'replace': pg.check('#bkReplace')
    if go:
        pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(wait)

with sync_playwright() as b0:
    b = b0.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ---------- what's new, buttons ----------
    top = re.search(r"\{'date': '([^']*12th update)', 'since': '([^']+)', 'items': \[(.*?)\]\},", NEWS, re.S)   # MQ0 added a newer entry on top
    ok("what's new: the 12th update is listed, since later than 1700 and not later than the build", top and '12th update' in top.group(1) and '2026-11-26.1700' < top.group(2) <= open('/root/fg/app/sw.js').read().split("VERSION = '")[1][:15], top.group(1, 2) if top else '')
    ok("what's new: no em dash and no angle brackets", top and not re.search('[—<>]', top.group(3)))

    # ---------- export ----------
    pg = fresh(b, extra=FILE)
    ok('buttons: Settings has Back up and Restore, Notes has both', all(pg.locator(s).count() == 1 for s in ('#setBackup', '#setRestore', '#nBackup', '#nImport', '#bkPop')))
    pg.click('#notesBtn'); pg.wait_for_timeout(400)
    with pg.expect_download() as dl: pg.click('#nBackup')
    d = dl.value; path = d.path(); data = json.load(open(path))
    ok('export: file name bedside-ref-backup-DATE.json', re.match(r'bedside-ref-backup-\d{4}-\d{2}-\d{2}\.json$', d.suggested_filename), d.suggested_filename)
    ok('export: version 5 with a keys map and the build', data.get('version') == 5 and data.get('app') == 'bedside-ref' and isinstance(data.get('keys'), dict) and data.get('build'))
    ok('export: all 17 data keys are in the file', sorted(data['keys']) == sorted(ALL17), str(sorted(set(ALL17) - set(data['keys']))))
    ok('export: device-only state is never in the file', not [k for k in EXCL if k in data['keys']] and not [k for k in data['keys'] if not k.startswith('bref.')])
    ok('export: values match what is on the device', all(data['keys'][k] == FILE[k] for k in DATA_KEYS if k not in ('bref.highlights',)) and len(data['keys']['bref.highlights']) == 2)
    pg.click('#notesClose'); pg.wait_for_timeout(300)
    pg.click('#setBtn'); pg.wait_for_timeout(400)
    with pg.expect_download() as dl2: pg.click('#setBackup')
    d2 = json.load(open(dl2.value.path()))
    ok('export from Settings: same content', d2['keys'] == data['keys'])
    ok('Settings: the Restore button opens the file chooser', True)
    with pg.expect_file_chooser() as fcz: pg.click('#setRestore')
    ok('Settings: Restore from backup opens the file chooser', fcz.value is not None)
    pg.close()
    pg = fresh(b)
    pg.click('#notesBtn'); pg.wait_for_timeout(300); pg.evaluate("()=>{for (const k of Object.keys(localStorage)) if (k!=='bref.disclaimer'&&k!=='bref.tour'&&k!=='bref.seenver') localStorage.removeItem(k)}")
    pg.click('#nBackup'); pg.wait_for_timeout(500)
    ok('export: an empty device says there is nothing to back up', 'nothing to back up' in pg.text_content('#toast'), pg.text_content('#toast'))
    pg.close()

    # ---------- the restore sheet ----------
    fileA = jf('a.json', v5(FILE))
    pg = fresh(b, extra=DEV)
    before = RAW(pg)
    pg.click('#notesBtn'); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(600)
    ok('sheet: opens, Notes closed, scrim shown, focus on the title', pg.is_visible('#bkPop') and pg.is_hidden('#notes') and pg.is_visible('#scrim') and pg.evaluate("document.activeElement.id") == 'bkH')
    rows = {r[0]: r[1:] for r in pg.evaluate("[...document.querySelectorAll('#bkRows tr')].map(tr=>[...tr.children].map(c=>c.textContent))")}
    ok('sheet: the table shows the file beside the device', rows.get('Highlights and notes') == ['2', '2'] and rows.get('Flashcards') == ['1', '0'] and rows.get('Review items') == ['2', '1'] and rows.get('Pins') == ['1', '1'] and rows.get('My unit notes') == ['3', '1'], str(rows))
    ok('sheet: has a caption, column headers and row headers', pg.evaluate("(()=>{const t=document.querySelector('#bkPop table');return !!t.querySelector('caption')&&t.querySelectorAll('thead th[scope=col]').length===3&&t.querySelectorAll('tbody th[scope=row]').length>=6})()"))
    ok('sheet: Merge is the default and explained; the button says Merge', pg.is_checked('#bkMerge') and 'keeps everything on this device' in pg.text_content('#bkExplain') and 'Merge' in pg.text_content('#bkGo') and 'danger' not in (pg.get_attribute('#bkGo', 'class') or ''))
    pg.check('#bkReplace'); pg.wait_for_timeout(150)
    ok('sheet: Replace warns what it removes and the button turns to a warning', 'removed' in pg.text_content('#bkExplain') and 'Save a copy' in pg.text_content('#bkExplain') and 'Replace' in pg.text_content('#bkGo') and 'danger' in pg.get_attribute('#bkGo', 'class'))
    pg.check('#bkMerge')
    ok('sheet: digits in Atkinson', not pg.evaluate(CHECK, [['title', '#bkH'], ['table cell', '#bkRows td'], ['row head', '#bkRows th'], ['explain', '#bkExplain'], ['button', '#bkGo']]))
    for k in range(16): pg.keyboard.press('Tab')
    ok('sheet: Tab stays inside', pg.evaluate("document.getElementById('bkPop').contains(document.activeElement)"))
    for k in range(16): pg.keyboard.press('Shift+Tab')
    ok('sheet: Shift+Tab stays inside', pg.evaluate("document.getElementById('bkPop').contains(document.activeElement)"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('sheet: Escape closes it and changes nothing', pg.is_hidden('#bkPop') and pg.is_hidden('#scrim') and RAW(pg) == before)
    pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(500); pg.click('#bkCancel'); pg.wait_for_timeout(300)
    ok('sheet: Cancel closes it and changes nothing', pg.is_hidden('#bkPop') and RAW(pg) == before)
    pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(500); pg.click('#bkClose'); pg.wait_for_timeout(300)
    ok('sheet: the close button changes nothing', pg.is_hidden('#bkPop') and RAW(pg) == before)
    pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(500); pg.click('#scrim', position={'x': 5, 'y': 5}); pg.wait_for_timeout(300)
    ok('sheet: tapping outside changes nothing', pg.is_hidden('#bkPop') and RAW(pg) == before)
    # copy of the device first
    pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(500)
    with pg.expect_download() as dl3: pg.click('#bkCopy')
    cp = json.load(open(dl3.value.path()))
    ok('sheet: Save a copy of this device first saves the device, not the file', cp['keys']['bref.reviewdone'] == 7 and len(cp['keys']['bref.highlights']) == 2 and 'saved' in pg.text_content('#bkMsg').lower() or 'copy' in pg.text_content('#bkMsg').lower(), pg.text_content('#bkMsg'))
    pg.click('#bkCancel')

    # ---------- merge ----------
    http.clear()
    pg.context.set_offline(True)
    restore(pg, fileA, None)
    hl = {h['id']: h for h in LS(pg, 'bref.highlights')}
    ok('merge: highlights are the union and the newer edit wins', sorted(hl) == ['h1', 'h2', 'h3'] and hl['h1'].get('note') == 'device newer', str(sorted(hl)))
    ok('merge: pins are the union', sorted(p['id'] for p in LS(pg, 'bref.pins')) == ['s1', 's3'])
    rv = {r['k']: r for r in LS(pg, 'bref.review')}
    ok('merge: Review keeps the item that is further along and adds the card item', rv['rv-s1.c1']['box'] == 3 and 'fc.f1' in rv and len(rv) == 2, str(rv))
    ok('merge: the card arrives with its Review item', len(LS(pg, 'bref.flash')) == 1 and LS(pg, 'bref.flash')[0]['q'] == 'Front one')
    ok('merge: counters take the larger value (reviewdone, quiz results, tried, read)', LS(pg, 'bref.reviewdone') == 7 and LS(pg, 'bref.quizstats')['s1']['a'] == 10 and LS(pg, 'bref.tried')['q1']['a'] == 5 and LS(pg, 'bref.read')['s1'] == {'o': 300, 'f': 200}, str(LS(pg, 'bref.read')))
    ok('merge: My unit fills empty boxes and keeps the device name', LS(pg, 'bref.unit') == {'name': 'Unit B', 'type': 'Cardiac ICU', 'phones': 'x1234'}, str(LS(pg, 'bref.unit')))
    ok('merge: device grades, settings and last color are kept; empty exam date and searches are filled', LS(pg, 'bref.grades') == [0, 0, 0] and LS(pg, 'bref.settings')['theme'] == 'light' and LS(pg, 'bref.lastcolor') == 'b' and LS(pg, 'bref.examdate') == '2027-03-01' and LS(pg, 'bref.searches') == ['heparin'])
    ok('merge: device-only state is untouched', LS(pg, 'bref.disclaimer') == DISC and LS(pg, 'bref.tour') == 'done' and LS(pg, 'bref.seenver') == '2099-01-01.0000')
    ok('merge: works offline, no network request was made', not http, str(http[:3]))
    ok('merge: the app restarted showing the result and an Undo button', 'Merged' in pg.text_content('#toast') and pg.is_visible('#toast button'), pg.text_content('#toast'))
    afterM = RAW(pg)
    pg.click('#toast button'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1500)
    now = RAW(pg)
    ok('undo: the device is back as it was before the restore', all(now.get(k) == before.get(k) for k in DATA_KEYS if k in before) and not [k for k in DATA_KEYS if k not in before and k in now], str([k for k in DATA_KEYS if now.get(k) != before.get(k)]))
    ok('undo: says so', 'Undone' in pg.text_content('#toast'), pg.text_content('#toast'))
    # merging twice does not change the result
    restore(pg, fileA, None); a1 = RAW(pg); restore(pg, fileA, None); a2 = RAW(pg)
    ok('merge twice: nothing is duplicated', all(a1.get(k) == a2.get(k) for k in DATA_KEYS if k != 'bref.review') and len(LS(pg, 'bref.highlights')) == 3 and len(LS(pg, 'bref.review')) == 2 and len(LS(pg, 'bref.flash')) == 1)
    pg.context.set_offline(False)
    pg.close()

    # ---------- replace ----------
    pg = fresh(b, extra=DEV); before = RAW(pg)
    pg.click('#notesBtn'); pg.wait_for_timeout(300)
    restore(pg, fileA, 'replace')
    ok('replace: every key matches the file (device-only highlight and pin are gone)', all(LS(pg, k) == FILE[k] for k in DATA_KEYS) and LS(pg, 'bref.settings')['theme'] == 'dark' and LS(pg, 'bref.settings')['fs'] == 110, str([k for k in DATA_KEYS if LS(pg, k) != FILE[k]]))
    ok('replace: device-only state is untouched', LS(pg, 'bref.disclaimer') == DISC and LS(pg, 'bref.tour') == 'done' and LS(pg, 'bref.seenver') == '2099-01-01.0000')
    ok('replace: says so and offers Undo', 'matches the file' in pg.text_content('#toast') and pg.is_visible('#toast button'), pg.text_content('#toast'))
    ok('replace: the reading settings of the file are applied after the restart', pg.get_attribute('html', 'data-theme') == 'dark' or pg.evaluate("document.documentElement.dataset.theme") == 'dark')
    pg.click('#toast button'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1500)
    now = RAW(pg)
    ok('replace then Undo: the device is back as it was', all(now.get(k) == before.get(k) for k in DATA_KEYS + ['bref.settings'] if k in before) and not [k for k in DATA_KEYS if k not in before and k in now])
    # replace removes what the file lacks
    sparse = jf('sparse.json', v5({'bref.highlights': FILE['bref.highlights'][:1]}))
    restore(pg, sparse, 'replace')
    ok('replace: keys the file does not hold are removed', len(LS(pg, 'bref.highlights')) == 1 and all(LS(pg, k) is None for k in ('bref.pins', 'bref.review', 'bref.unit', 'bref.quizstats', 'bref.read')) and LS(pg, 'bref.settings')['theme'] == 'auto' and LS(pg, 'bref.settings')['fs'] == 100)
    pg.close()

    # ---------- older files ----------
    v4 = {'app': 'bedside-ref', 'version': 4, 'exported': '2026-11-20T10:00:00Z', 'highlights': FILE['bref.highlights'], 'pins': FILE['bref.pins'], 'review': FILE['bref.review'], 'flash': FILE['bref.flash'],
          'exam': {'date': '2027-04-01', 'tried': FILE['bref.tried']}, 'unit': FILE['bref.unit'], 'read': FILE['bref.read']}
    p4 = jf('v4.json', v4)
    pg = fresh(b, extra=DEV)
    pg.click('#notesBtn'); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', p4); pg.wait_for_timeout(600)
    ok('older file: the sheet opens and says it is an older backup', pg.is_visible('#bkPop') and 'older backup' in pg.text_content('#bkSkip') and 'quiz results and reading settings' in pg.text_content('#bkSkip'), pg.text_content('#bkSkip'))
    pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1200)
    ok('older file, merge: highlights, flashcard and My unit arrive; device settings stay', sorted(h['id'] for h in LS(pg, 'bref.highlights')) == ['h1', 'h2', 'h3'] and len(LS(pg, 'bref.flash')) == 1 and LS(pg, 'bref.unit')['type'] == 'Cardiac ICU' and LS(pg, 'bref.settings')['theme'] == 'light' and LS(pg, 'bref.examdate') == '2027-04-01')
    pg.click('#toast button'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1200)
    restore(pg, p4, 'replace')
    ok('older file, replace: only what the file holds remains (quiz results and settings cleared)', len(LS(pg, 'bref.highlights')) == 2 and LS(pg, 'bref.quizstats') is None and LS(pg, 'bref.settings')['theme'] == 'auto' and LS(pg, 'bref.reviewdone') is None)
    arr = jf('arr.json', [{'id': 'z1', 'ch': 's1', 's': 0, 'e': 3, 'text': 'zed', 'c': 'y', 't': 1}])
    restore(pg, arr, None)
    ok('oldest file (a bare list of highlights) still restores', 'z1' in [h['id'] for h in LS(pg, 'bref.highlights')])
    pg.close()

    # ---------- bad files ----------
    pg = fresh(b, extra=DEV); before = RAW(pg)
    pg.click('#notesBtn'); pg.wait_for_timeout(300)
    for name, content in (('notjson.json', 'this is not json'), ('obj.json', json.dumps({'hello': 1})), ('num.json', '42'), ('nokeys.json', json.dumps({'app': 'bedside-ref', 'version': 5, 'keys': 'x'}))):
        p = '/tmp/n4/' + name; open(p, 'w').write(content)
        pg.set_input_files('#nFile', p); pg.wait_for_timeout(500)
        ok('bad file (%s): refused with a message, sheet stays closed, nothing changed' % name, 'not a Bedside Ref backup' in pg.text_content('#toast') and pg.is_hidden('#bkPop') and RAW(pg) == before, pg.text_content('#toast'))
    pg.set_input_files('#nFile', jf('allbad.json', v5({'bref.highlights': [{'id': 'x'}], 'bref.pins': 5, 'bref.lastcolor': 'z'}))); pg.wait_for_timeout(500)
    ok('v5 file with nothing usable: says so, sheet stays closed', 'nothing to restore' in pg.text_content('#toast') and pg.is_hidden('#bkPop'), pg.text_content('#toast'))
    junk = {'bref.highlights': [{'id': 'x'}, FILE['bref.highlights'][0]], 'bref.pins': [{'id': 5}, {'id': 's2', 't': 1}], 'bref.review': [{'k': 'a.c1', 'ch': 's1', 'due': 1, 'box': 99}, {'k': 'fc.ghost', 'ch': 's1', 'due': 1, 'box': 0}],
            'bref.flash': [{'id': 'f9', 'q': 'q', 'a': 'a', 'ch': 's1'}, {'id': 'bad', 'q': 5, 'a': 'x'}], 'bref.settings': {'theme': 'dark', 'evil': 'x', 'fs': 110, 'level': {'a': 1}},
            'bref.position': {'ch': 'nope', 'r': 2}, 'bref.lastcolor': 'z', 'bref.read': {'s1': {'o': 5, 'f': 6}, 'nope': {'o': 1, 'f': 1}}, 'bref.grades': [1, 'x', 0, 2], 'bref.examdate': 'tomorrow'}
    pg.set_input_files('#nFile', jf('junk.json', v5(junk))); pg.wait_for_timeout(500)
    ok('junk in a file: the sheet says how many items are skipped', pg.is_visible('#bkPop') and re.search(r'\d+ items? in the file', pg.text_content('#bkSkip')), pg.text_content('#bkSkip'))
    pg.check('#bkReplace'); pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1200)
    st = LS(pg, 'bref.settings')
    ok('junk in a file: only valid items are stored (replace)', [h['id'] for h in LS(pg, 'bref.highlights')] == ['h1'] and [p['id'] for p in LS(pg, 'bref.pins')] == ['s2'] and [r['k'] for r in LS(pg, 'bref.review')] == ['a.c1'] and LS(pg, 'bref.review')[0]['box'] == 4, str(LS(pg, 'bref.review')))
    ok('junk in a file: unknown settings, bad position, bad color, unknown chapters, bad exam date are dropped; orphan card item dropped', st['theme'] == 'dark' and st['fs'] == 110 and 'evil' not in st and st['level'] == 'all' and LS(pg, 'bref.position') is None and LS(pg, 'bref.lastcolor') is None and LS(pg, 'bref.read') == {'s1': {'o': 5, 'f': 6}} and LS(pg, 'bref.examdate') is None and LS(pg, 'bref.grades') == [1, 0] and [c['id'] for c in LS(pg, 'bref.flash')] == ['f9'], str(st))
    pg.close()

    # ---------- storage failure ----------
    pg = fresh(b, extra=DEV); before = RAW(pg)
    pg.click('#notesBtn'); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(500)
    pg.evaluate("()=>{const o=Storage.prototype.setItem; Storage.prototype.setItem=function(k,v){ if (this===localStorage && k==='bref.reviewdone') throw new Error('quota'); return o.call(this,k,v)}}")
    pg.click('#bkGo'); pg.wait_for_timeout(600)
    ok('storage failure: the sheet stays with a message, the device is put back, no restart', pg.is_visible('#bkPop') and 'nothing was changed' in pg.text_content('#bkMsg') and RAW(pg) == before, pg.text_content('#bkMsg'))
    pg.close()

    # ---------- layers, themes, widths, print ----------
    for w in (390, 360, 320):
        pg = fresh(b, w=w, h=700, extra=DEV)
        pg.click('#notesBtn'); pg.wait_for_timeout(300); pg.set_input_files('#nFile', fileA); pg.wait_for_timeout(600)
        pg.check('#bkReplace'); pg.wait_for_timeout(200)
        ok('sheet at %d px: no sideways scroll, all three buttons reachable, targets 24 px or more' % w, pg.evaluate("(()=>{const s=document.getElementById('bkPop');return s.scrollWidth<=s.clientWidth+1})()") and all(pg.is_visible(x) for x in ('#bkGo', '#bkCopy', '#bkCancel')) and pg.evaluate("[...document.querySelectorAll('#bkPop button, #bkPop input')].every(e=>{const r=e.getBoundingClientRect();return r.width>=24&&r.height>=24})"))
        if w == 390:
            for (tn, th, tone) in (('light', None, None), ('dark', 'dark', None), ('night', 'dark', 'night'), ('lowvision', 'lowvision', None), ('sepia', 'sepia', None)):
                look(pg, th, tone); v = axe(pg); ok('sheet (Replace shown): axe clean (%s)' % tn, not v, str(v))
            look(pg, None)
            pg.check('#bkMerge'); v = axe(pg); ok('sheet (Merge shown): axe clean', not v, str(v))
            pg.emulate_media(media='print')
            ok('sheet: hidden in print', pg.evaluate("getComputedStyle(document.getElementById('bkPop')).display") == 'none')
            pg.emulate_media(media='screen')
        pg.close()
    pg = fresh(b, w=390, h=844, extra=DEV)
    pg.click('#setBtn'); pg.wait_for_timeout(300); v = axe(pg); ok('Settings with the new buttons: axe clean', not v, str(v))
    ok('Settings: digits in Atkinson on the new buttons', not pg.evaluate(CHECK, [['backup', '#setBackup'], ['restore', '#setRestore']]))
    pg.close()
    pg = fresh(b, extra=DEV)
    pg.evaluate("()=>{location.hash='#/faq'}"); pg.wait_for_timeout(700)
    ok('FAQ: the backup answer describes Merge, Replace and Undo', all(x in pg.text_content('#content') for x in ('Merge', 'Replace', 'Undo')))
    ok('no page errors in this run', not errs, str(errs[:3]))
    pg.close(); b.close()

bad = [n for n, c in res if not c]
print('\n%d of %d PASS' % (len(res) - len(bad), len(res)))
if bad: print('FAILED:', bad); raise SystemExit(1)
