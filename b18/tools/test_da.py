# Build DA checks: Advanced blocks (<div class="adv"><h4 class="advh">Advanced...</h4>...</div>) and the setting
# "Show Advanced sections open". The book has real blocks since HF1 (four in 22.46; HF2 added three in 22.62, AF1 three in 22.35, AF2 four in 22.63, fourteen in all, every one in Section 22); the app is also tested
# on a copy of the built app with three test blocks put into its chapter templates (neutral fixture text, no clinical
# content). Also checks the build-time markup check (app-src/advcheck.py), that the shipped app has exactly the blocks
# the book source has, and that the citation engine (edits_e21.py) numbers a citation inside a block with its section.
# Run in the cloud after cloud_build.py build: python3 test_da.py   (axe-core from /root/axe like test_g4)
import os, re, io, json, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
SRC = '/root/fg/src'; APP = '/root/fg/app'
sys.path.insert(0, SRC + '/app-src')
import advcheck
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
JS = open(SRC + '/app-src/app.js', encoding='utf-8').read()
CSS = open(SRC + '/app-src/app.css', encoding='utf-8').read()
SHELL = open(SRC + '/app-src/shell.html', encoding='utf-8').read()
NEWS = open(SRC + '/app-src/whatsnew.py', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info if not cond else '')
def open_set(pg):   # build 9: on a phone reading screen, Reading settings is in the toolbar's More menu
    if pg.is_visible('#setBtn'): pg.click('#setBtn')
    else: pg.click('#rbMoreBtn'); pg.wait_for_timeout(250); pg.click('#rbMore [data-m="set"]')
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
CHECK = r"""async (sels) => {
  await document.fonts.ready; const out = [];
  for (const [name, sel] of sels) {
    const el = document.querySelector(sel); if (!el) { out.push(name + ': not found'); continue; }
    const fam = getComputedStyle(el).fontFamily.replace(/['"]/g, '');
    if (!fam.startsWith('BR Digits')) out.push(name + ': family is ' + fam.slice(0, 50));
  }
  return out; }"""

# ---------- 1. static checks ----------
top = re.search(r"\{'date': '([^']*14th update)', 'since': '([^']+)', 'items': \[(.*?)\]\},", NEWS, re.S)   # N5 added a newer entry on top
ok('whatsnew: the 14th update is listed', top and top.group(1) == 'November 26, 2026, 14th update', top.group(1) if top else '')
ok('whatsnew: since later than 2026-11-26.1800', top and top.group(2) > '2026-11-26.1800', top.group(2) if top else '')
ok('whatsnew: mentions Advanced and the setting', top and 'Advanced' in top.group(3) and 'Show Advanced sections open' in top.group(3))
ok('whatsnew: no em dash', top and '—' not in top.group(3) and '&mdash;' not in top.group(3))
ok('setting: advopen in DEFAULTS with default auto', re.search(r"const DEFAULTS = \{[^}]*advopen: 'auto'", JS))
ok('backup: bref.settings cleaning keeps every DEFAULTS key (so advopen is backed up)', "'bref.settings': (v) => { if (!isObj(v)) return undefined; const o = {}; Object.keys(DEFAULTS)" in JS)
ok('no new storage key (the setting lives in bref.settings)', not re.search(r"'bref\.adv", JS))
lay = re.search(r"const A11Y_LAYERS = \[([^\]]*)\]", JS).group(1)
ok('A11Y_LAYERS: no new panel needed; #settings (which holds the new row) is listed', "'#settings'" in lay)
ok('new UI: the Advanced button carries the .ui class', "b.className = 'advbtn ui'" in JS)
ok('settings row: Show Advanced sections open (Follow my level, On, Off) with a status note', re.search(r'<span>Show Advanced sections open</span><span class="seg" data-key="advopen"><button data-v="auto">Follow my level</button><button data-v="on">On</button><button data-v="off">Off</button></span>', SHELL) and 'id="advNote" role="status"' in SHELL)
ok('FAQ: What are the Advanced sections?', 'What are the Advanced sections?' in SHELL)
ok('CSS: collapsed hides the body, Quick hides the block, print hides closed blocks and the button',
   ':not(.advopen) > .advbody { display: none; }' in CSS and ':root[data-depth="quick"] #content div.adv:not(.advq) { display: none; }' in CSS and '#content div.adv:not(.advopen) { display: none !important; }' in CSS and '#content div.adv > .advbtn { display: none !important; }' in CSS)
ok('permanent digits rule: no font shorthand with a family in app.css (build_app only rewrites font-family)', not re.search(r'(?<![-\w])font:\s*[^;}]*(Nunito|Fredoka|Caveat|serif|sans|system-ui)', CSS), re.findall(r'(?<![-\w])font:\s*[^;}]*', CSS)[:3])
ok('no em dashes in the new app text', not any(x in s for s in (SHELL[SHELL.find('What are the Advanced'):SHELL.find('What are the Advanced') + 1400],) for x in ('—', '&mdash;')))

# ---------- 2. markup check (advcheck.py) ----------
good = '<template id="c0"><h3>x</h3><div class="adv"><h4 class="advh">Advanced</h4><p>a</p><div class="box"><p>b</p></div></div><div class="adv"><h4 class="advh">Advanced: a topic</h4><h5>c</h5><p>d</p></div></template>'
ok('advcheck: counts well-formed blocks (2)', advcheck.check([good]) == 2)
bad = {
    'no heading': '<div class="adv"><p>a</p></div>',
    'heading not starting with Advanced': '<div class="adv"><h4 class="advh">More</h4><p>a</p></div>',
    'extra class': '<div class="adv box"><h4 class="advh">Advanced</h4></div>',
    'h3 inside': '<div class="adv"><h4 class="advh">Advanced</h4><h3>x</h3></div>',
    'nested': '<div class="adv"><h4 class="advh">Advanced</h4><div class="adv"><h4 class="advh">Advanced</h4></div></div>',
    'inside a table': '<table><tr><td><div class="adv"><h4 class="advh">Advanced</h4></div></td></tr></table>',
    'unbalanced': '<div class="adv"><h4 class="advh">Advanced</h4><div><p>a</p>',
}
for name, h in bad.items():
    try: advcheck.check([h]); raised = False
    except AssertionError: raised = True
    ok('advcheck: rejects ' + name, raised)
ok('advcheck: class names like "advice" are not blocks', advcheck.check(['<div class="advice"><p>a</p></div>']) == 0)

# ---------- 3. shipped app has exactly the blocks the book source has ----------
idx = open(APP + '/index.html', encoding='utf-8').read()
tpls = re.findall(r'<template id="c\d+">.*?</template>', idx, re.S)
fin = open(SRC + '/_final_gen_color.html', encoding='utf-8').read()
n_src = len([m for m in advcheck.OPEN.finditer(fin) if m.group(1) == 'adv']); n_app = advcheck.check(tpls)
ok('shipped app: Advanced block count equals the General source (%d)' % n_src, n_app == n_src, (n_app, n_src))
ok('book source: Reston and General sources pass the markup check', all(isinstance(advcheck.check([open(SRC + '/' + f, encoding='utf-8').read()]), int) for f in ('2_current_source.html', '3_general_source.html')))

# ---------- 4. citation engine (edits_e21.py) treats a block as part of its section ----------
tmp = tempfile.mkdtemp(prefix='da_cite_')
shutil.copy(SRC + '/edits_e21.py', tmp)
open(tmp + '/cites_spec.py', 'w').write("SPEC = {'s1': {'cites': [('Fixture sentence inside the block.', ['Source Alpha']), ('Main text sentence.', ['Source Beta']), ('Twice here.', ['Source Beta'])]}}\n")
open(tmp + '/in.html', 'w').write('<h2 id="s1">One</h2><h3 id="x1-1">1.1 Sub</h3><p>Main text sentence. Twice here.</p><div class="adv"><h4 class="advh">Advanced</h4><p>Fixture sentence inside the block. Twice here.</p></div>'
                                  '<h3 class="secrefhead">Sources</h3><ul class="secreflist"><li>Source Alpha 2020.</li><li>Source Beta 2021.</li></ul><h2 id="s2">Two</h2>')
r = subprocess.run([sys.executable, 'edits_e21.py', 'in.html', 'out.html', 'test'], cwd=tmp, capture_output=True, text=True)
out = open(tmp + '/out.html').read() if os.path.exists(tmp + '/out.html') else ''
blk = re.search(r'<div class="adv">.*?</div>', out, re.S)
ok('citation engine: a citation inside an Advanced block is placed inside the block', blk and '<sup class="cite"><a href="#r-s1-2">2</a></sup>' in blk.group(0), (r.stdout + r.stderr)[-300:])
ok('citation engine: it is numbered in the section list in order of first use (main text 1, block 2)', '<li id="r-s1-1">Source Beta 2021.</li>' in out and '<li id="r-s1-2">Source Alpha 2020.</li>' in out)
ok('citation engine: uniqueness is checked across the main text and the block together (a repeated fragment is reported, not placed)', 'Twice here' in r.stdout and out.count('Twice here.<sup') == 0)
ok('citation engine: the cited output still passes the markup check', advcheck.check([out]) == 1)

# ---------- 5. fixture app: three test blocks in two chapters ----------
FIX = '/tmp/da_fix'
if os.path.exists(FIX): shutil.rmtree(FIX)
shutil.copytree(APP, FIX)
h = open(FIX + '/index.html', encoding='utf-8').read()
meta = json.loads(re.search(r'<script id="meta"[^>]*>(.*?)</script>', h, re.S).group(1))
CH = meta['chapters']
ci = next(i for i, c in enumerate(CH) if any(x['id'] == 'x22-35' for x in (c.get('subs') or [])))
cid = CH[ci]['id']; subs = [x['id'] for x in CH[ci]['subs']]
tm = re.search(r'<template id="c%d">(.*?)</template>' % ci, h, re.S); T = tm.group(1)
N_CI = advcheck.check([T])   # real Advanced blocks already in this chapter (HF1: 4 in 22.46; HF2: 3 in 22.62; AF1: 3 in 22.35; AF2: 4 in 22.63; D1 added 2 and D2 added 2 in Section 39, D3 added 1 in 26.31 and 3 in Section 36, D4 added 1 in 24.3 and 2 in Section 33, D5 added 4 in Section 25, D6 added 4 in Section 40, D7 added 5 in Section 25, D8 added 6 in Section 26, D9 added 6 in Section 34, D10 added 6 in Sections 18, 19 and 31.2, D11 added 3 in Section 13, D12 added 4 in Section 13, D13 added 3 in Section 30, D14 added 6 in Section 26, D15 added 6 in Section 26, D16 added 6 in Section 27, D17 added 6 in Sections 42 and 43, D18 added 5 in Section 25, D19 added 5 in Sections 11 and 12, D20 added 4 in Sections 31 and 38, D21 added 5 in Sections 28 and 29, D22 added 5 in Section 25, D23 added 2 in Sections 40 and 41, D24 added 3 in Sections 46 and 48, D25 added 4 in Section 16, D26 added 4 in Sections 16, 17, 20 and 22, D27 added 3 in Sections 22 and 23, D28 added 1 in Section 27, D29 added 1 in Section 25 (132 in all), not here; since D26 a real block in 22.11 comes before 22.35, so the fixture blocks are picked by id, not by order)
a35 = T.index('id="x22-35"'); a36 = T.index('id="x22-36"'); a37 = T.index('<h3', a36 + 5)
cited35 = set(re.findall(r'href="#(r-%s-\d+)"' % cid, T[a35:a36]))
listed = re.findall(r'<li id="(r-%s-\d+)"' % cid, T)
rid = next(x for x in reversed(listed) if x not in cited35)       # a source this subsection does not cite elsewhere
ADV_A = ('<div class="adv"><h4 class="advh">Advanced</h4><p id="zqadvalpha">Fixture paragraph for the Advanced layer test, marker zqadvalpha, with 2026 and 135 in it.'
         '<sup class="cite"><a href="#%s">%s</a></sup></p><div class="tw"><table><tr><th>Fixture</th><th>Value</th></tr><tr><td>Row one</td><td>42</td></tr></table></div></div>') % (rid, rid.rsplit('-', 1)[1])
ADV_B = '<div class="adv"><h4 class="advh">Advanced: fixture topic</h4><h5>Fixture subheading</h5><p id="zqadvanchor">Second fixture block, marker zqadvbeta.</p></div>'
ADV_C = '<div class="adv"><h4 class="advh">Advanced</h4><p>Third fixture block in another chapter, marker zqadvgamma.</p></div>'
p35 = T.index('</p>', a35) + 4; p36 = T.index('</p>', a36) + 4
T2 = T[:p35] + ADV_A + T[p35:p36] + ADV_B + T[p36:]
ci2 = next(i for i, c in enumerate(CH) if c.get('kind') == 'sec' and i != ci and c.get('subs'))
tm2 = re.search(r'<template id="c%d">(.*?)</template>' % ci2, h, re.S); U = tm2.group(1); q = U.index('</h3>', U.index('<h3')) + 5
U2 = U[:q] + ADV_C + U[q:]
h = h[:tm.start(1)] + T2 + h[tm.end(1):]
tm2 = re.search(r'<template id="c%d">(.*?)</template>' % ci2, h, re.S); h = h[:tm2.start(1)] + U2 + h[tm2.end(1):]
open(FIX + '/index.html', 'w', encoding='utf-8').write(h)
ok('fixture: markup check counts the 3 test blocks plus the %d real ones' % n_app, advcheck.check(re.findall(r'<template id="c\d+">.*?</template>', h, re.S)) == 3 + n_app)
URL = 'file://' + FIX + '/index.html'

def fresh(b, w=390, hgt=844, sett=None, hash=''):
    pg = b.new_page(viewport={'width': w, 'height': hgt}, accept_downloads=True)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(400)
    pg.evaluate("([d,s])=>{localStorage.clear(); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.tour', JSON.stringify('done')); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); if(s) localStorage.setItem('bref.settings', JSON.stringify(s));}", [DISC, sett])
    pg.goto(URL + hash); pg.reload(); pg.wait_for_timeout(900)
    return pg
def hashgo(pg, hh, t=800): pg.evaluate("h=>{location.hash=h}", hh); pg.wait_for_timeout(t)
def look(pg, theme, tone=None):
    pg.evaluate("([t,n])=>{const r=document.documentElement; if(!t) r.removeAttribute('data-theme'); else r.setAttribute('data-theme',t); if(n) r.setAttribute('data-tone',n); else r.removeAttribute('data-tone');}", [theme, tone]); pg.wait_for_timeout(150)
STATE = """()=>[...document.querySelectorAll('#content div.adv')].sort((x,y)=>(y.querySelector('#zqadvalpha')?2:y.querySelector('#zqadvanchor')?1:0)-(x.querySelector('#zqadvalpha')?2:x.querySelector('#zqadvanchor')?1:0)).map(b=>{const bd=b.querySelector(':scope > .advbody'), bt=b.querySelector(':scope > .advbtn');
  return {open:b.classList.contains('advopen'), shown:getComputedStyle(b).display!=='none', body:!!bd&&getComputedStyle(bd).display!=='none', exp:bt&&bt.getAttribute('aria-expanded'), lbl:bt&&bt.textContent.trim(), ctl:bt&&bt.getAttribute('aria-controls')===bd.id, ui:bt&&bt.classList.contains('ui')}})"""
def setting(pg, key, v):
    open_set(pg); pg.wait_for_timeout(250); pg.click('#settings .seg[data-key="%s"] button[data-v="%s"]' % (key, v)); pg.wait_for_timeout(200)
    note = pg.text_content('#advNote'); pg.click('#setClose'); pg.wait_for_timeout(250); return note
LS = lambda pg, k: pg.evaluate("k=>{const v=localStorage.getItem(k);return v==null?null:JSON.parse(v)}", k)

with sync_playwright() as b0:
    b = b0.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = fresh(b, hash='#/' + cid + '/x22-35')
    st = pg.evaluate(STATE)
    ok('render: 2 test Advanced blocks plus the %d real ones in the section (the third test block is in another chapter)' % N_CI, len(st) == 2 + N_CI, len(st))
    ok('default (My level All, Follow my level): every block collapsed, heading shown, body hidden', st and all(s['shown'] and not s['open'] and not s['body'] for s in st), st)
    ok('button: Show Advanced, aria-expanded false, aria-controls the body, class ui', st and all(s['exp'] == 'false' and s['lbl'].endswith('Show Advanced') and s['ctl'] and s['ui'] for s in st), st)
    same = pg.evaluate("""(i)=>{const walk=(root)=>{const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){const p=n.parentNode;if(!p)return 2;if(p.closest&&p.closest('svg,style,script,.ui'))return 2;return 1}});let s='',n;while((n=w.nextNode()))s+=n.data;return s};
       return walk(document.querySelector('section.chap'))===walk(document.getElementById('c'+i).content)}""", ci)
    ok('text model unchanged: the rendered section reads exactly like the book template (search and highlight offsets safe)', same)
    jm = pg.evaluate("()=>[...document.querySelectorAll('#content .jump option')].map(o=>o.textContent).filter(t=>/^Advanced/.test(t))")
    ok('jump menus: Advanced headings are not listed as topics', not jm, jm)
    dg = pg.evaluate(CHECK, [['heading', '#content div.adv .advh'], ['button', '#content .advbtn'], ['cell', '#content div.adv td'], ['text', '#content div.adv .advbody p']])
    ok('digits in Atkinson inside a block (heading, button, table cell, text)', not dg, dg)
    pg.click('#content div.adv:has(#zqadvalpha) .advbtn'); pg.wait_for_timeout(200); st = pg.evaluate(STATE)
    ok('toggle: the button opens the block (body shown, aria-expanded true, Hide Advanced)', st[0]['open'] and st[0]['body'] and st[0]['exp'] == 'true' and st[0]['lbl'].endswith('Hide Advanced') and not st[1]['open'], st)
    ok('open block: digits in Atkinson in the table', not pg.evaluate(CHECK, [['cell', '#content div.adv.advopen td'], ['text', '#content div.adv.advopen .advbody p']]))
    v = axe(pg); ok('axe clean: one block open, one closed (light)', not v, str(v))
    pg.click('#content div.adv:has(#zqadvalpha) .advh'); pg.wait_for_timeout(200)
    ok('toggle: tapping the heading closes it again', not pg.evaluate(STATE)[0]['open'])
    pg.focus('#content div.adv:has(#zqadvanchor) .advbtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    k1 = pg.evaluate(STATE)[1]['open']; pg.keyboard.press('Space'); pg.wait_for_timeout(150); k2 = pg.evaluate(STATE)[1]['open']
    ok('keyboard: Enter opens and Space closes (native button)', k1 and not k2, (k1, k2))
    pg.click('#content div.adv:has(#zqadvalpha) .advbtn'); pg.wait_for_timeout(150)
    open_set(pg); pg.wait_for_timeout(200); pg.click('#settings .seg[data-key="theme"] button[data-v="light"]'); pg.wait_for_timeout(200); pg.click('#setClose'); pg.wait_for_timeout(200)
    ok('a block the reader opened stays open when other settings are applied', pg.evaluate(STATE)[0]['open'])
    for th, tone in ((None, None), ('light', None), ('sepia', None), ('dark', None), ('dark', 'night'), ('lowvision', None)):
        look(pg, th, tone); v = axe(pg); ok('axe clean with a block open (%s)' % (tone or th or 'auto'), not v, str(v))
    look(pg, None)
    pg.set_viewport_size({'width': 320, 'height': 740}); pg.wait_for_timeout(300)
    ov = pg.evaluate("()=>{const b=document.querySelector('#content div.adv.advopen');const r=b.getBoundingClientRect();return [document.scrollingElement.scrollWidth<=innerWidth+1, r.right<=innerWidth+1, b.querySelector('.advbtn').getBoundingClientRect().height>=44]}")
    ok('320 px: no sideways scroll, block fits, button at least 44 px tall', all(ov), ov)
    v = axe(pg); ok('axe clean at 320 px', not v, str(v))
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(200)
    # citations: the block's citation points into its own section's numbered list
    cl = pg.evaluate("(r)=>{const a=document.querySelector('#content div.adv a[href=\"#'+r+'\"]');const li=document.getElementById(r);return [!!a, !!li, !!li&&a.closest('section.chap')===li.closest('section.chap')]}", rid)
    ok('citation in a block links to a source in the same section list', all(cl), cl)
    # print: whole-subsection print with the block open, then closed
    def prn(open_):
        pg.evaluate("(o)=>{const b=document.querySelector('#content div.adv:has(#zqadvalpha)');if(b.classList.contains('advopen')!==o)b.querySelector('.advbtn').click()}", open_); pg.wait_for_timeout(150)
        pg.evaluate("([i,s])=>window.__brPrintPrep(i,s)", [ci, 'x22-35']); pg.emulate_media(media='print')
        shown = pg.evaluate("(r)=>{const b=document.querySelector('#content div.adv:has(#zqadvalpha)');const li=document.getElementById(r);return [getComputedStyle(b).display!=='none', getComputedStyle(li).display!=='none', getComputedStyle(b.querySelector('.advbtn')).display, [...document.querySelectorAll('[data-prx]')].filter(e=>getComputedStyle(e).display!=='none').length]}", rid)
        txt = ' '.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(pg.pdf(format='Letter'))).pages)
        pg.emulate_media(media='screen'); pg.evaluate("()=>{document.body.classList.remove('prtmode','tsmode');document.querySelectorAll('[data-prx],[data-prb]').forEach(x=>{x.removeAttribute('data-prx');x.removeAttribute('data-prb')});document.querySelectorAll('.prhead,.prfoot').forEach(x=>x.remove())}")
        return shown, 'zqadvalpha' in txt.replace('\n', '').replace(' ', ''), 'ShowAdvanced' in txt.replace(' ', '') or 'HideAdvanced' in txt.replace(' ', '')
    s1, t1, b1 = prn(True); s2, t2, b2 = prn(False)
    ok('print subsection, block open: the block prints, its source is listed, the button does not print', s1[0] and s1[1] and s1[2] == 'none' and t1 and not b1 and s1[3] == 0, (s1, t1, b1))
    ok('print subsection, block closed: the block is left out and so is the source only it cites', not s2[0] and not s2[1] and not t2 and s2[3] == 0, (s2, t2))
    pg.emulate_media(media='print')
    pp = pg.evaluate("()=>[...document.querySelectorAll('#content div.adv')].map(b=>[b.classList.contains('advopen'), getComputedStyle(b).display!=='none'])"); pg.emulate_media(media='screen')
    ok('browser print without the Print button: only open blocks print', all(o == s for o, s in pp), pp)
    # build 7: Quick mode is gone; a search hit inside a closed block opens the block
    ok('no Quick | Deep switch on the page (build 7)', pg.locator('#content .depthseg').count() == 0 and pg.locator('#content .qbtn').count() == 0)
    pg.evaluate("()=>document.querySelectorAll('#content div.adv.advopen').forEach(b=>b.querySelector('.advbtn').click())"); pg.wait_for_timeout(150)
    pg.click('#searchBtn'); pg.fill('#q', 'zqadvbeta'); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(700)
    nres = pg.locator('#results .res[data-s]').count()
    ok('search indexes text inside a block (1 result for the fixture marker)', nres == 1, nres)
    if nres: pg.locator('#results .res[data-s]').first.click(); pg.wait_for_timeout(900)
    hv = pg.evaluate("()=>{const m=document.querySelector('mark.hit');if(!m)return null;const r=m.getBoundingClientRect();const b=m.closest('div.adv');return [r.height>0, 0<r.top&&r.top<innerHeight, !!b&&b.classList.contains('advopen')]}")
    ok('opening the search hit shows and opens its block', hv and all(hv), hv)
    v = axe(pg); ok('axe clean: a block opened by search', not v, str(v))
    # a link to an id inside a closed block opens it
    pg.evaluate("()=>document.querySelectorAll('#content div.adv.advopen').forEach(b=>b.querySelector('.advbtn').click())"); pg.wait_for_timeout(150)
    hashgo(pg, '#/' + cid + '/zqadvanchor', 900)
    lk = pg.evaluate("()=>{const p=document.getElementById('zqadvanchor');return !!p&&p.closest('div.adv').classList.contains('advopen')&&p.getBoundingClientRect().height>0}")
    ok('a link to text inside a closed block opens the block', lk)
    pg.close()

    # ---------- the setting and My level ----------
    pg = fresh(b, hash='#/' + cid + '/x22-35')
    note = setting(pg, 'level', 'experienced'); st = pg.evaluate(STATE)
    ok('Follow my level: Experienced opens every block on the page', all(s['open'] for s in st), st)
    ok('status note says expanded and names My level', 'expanded' in note and 'Experienced' in note, note)
    setting(pg, 'level', 'newgrad'); st = pg.evaluate(STATE)
    ok('Follow my level: New grad collapses them', not any(s['open'] for s in st), st)
    setting(pg, 'level', 'ccrn'); st = pg.evaluate(STATE)
    ok('Follow my level: CCRN prep opens them', all(s['open'] for s in st), st)
    note = setting(pg, 'advopen', 'off'); st = pg.evaluate(STATE)
    ok('Off: collapsed even for CCRN prep; note says collapsed', not any(s['open'] for s in st) and 'collapsed' in note and 'My level' not in note, (st, note))
    setting(pg, 'level', 'all'); note = setting(pg, 'advopen', 'on'); st = pg.evaluate(STATE)
    ok('On: open even for My level All', all(s['open'] for s in st), st)
    ok('the setting is saved in bref.settings', (LS(pg, 'bref.settings') or {}).get('advopen') == 'on')
    pg.reload(); pg.wait_for_timeout(900)
    ok('after a reload, blocks open by the saved setting', all(s['open'] for s in pg.evaluate(STATE)))
    hashgo(pg, '#/' + CH[ci2]['id'], 900)
    st = pg.evaluate(STATE)
    ok('another chapter renders its block with the same default', len(st) == 1 and st[0]['open'], st)
    open_set(pg); pg.wait_for_timeout(300)
    v = axe(pg); ok('axe clean: Settings panel with the new row', not v, str(v))
    ok('Settings: digits in Atkinson on the new row and note', not pg.evaluate(CHECK, [['row', '#settings .seg[data-key="advopen"] button'], ['note', '#advNote']]))
    with pg.expect_download() as dl: pg.click('#setBackup')
    bk = json.loads(open(dl.value.path(), encoding='utf-8').read())
    ok('backup file carries the setting (keys bref.settings.advopen = on)', bk.get('keys', {}).get('bref.settings', {}).get('advopen') == 'on', str(bk.get('keys', {}).get('bref.settings'))[:120])
    pg.click('#setReset'); pg.wait_for_timeout(250)
    ok('Reset to defaults sets Follow my level', (LS(pg, 'bref.settings') or {}).get('advopen') == 'auto' and pg.get_attribute('#settings .seg[data-key="advopen"] button[data-v="auto"]', 'aria-pressed') == 'true')
    pg.click('#setClose'); pg.wait_for_timeout(200)
    ok('after Reset: blocks collapsed again (My level All)', not any(s['open'] for s in pg.evaluate(STATE)))
    pg.close()

    # ---------- the shipped app (real blocks: 4 in 22.46 since HF1, 3 in 22.62 since HF2) ----------
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + APP + '/index.html'); pg.wait_for_timeout(300)
    pg.evaluate("(d)=>{localStorage.clear(); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.tour', JSON.stringify('done')); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000'));}", DISC)
    pg.goto('file://' + APP + '/index.html#/' + cid); pg.reload(); pg.wait_for_timeout(900)
    ok('shipped app: renders Section 22 with its %d Advanced blocks and no errors' % N_CI, pg.locator('section.chap').count() >= 1 and pg.locator('#content div.adv').count() == N_CI)   # N_CI, not n_app: since D1 real blocks also sit in Section 39 (4 after D2)
    open_set(pg); pg.wait_for_timeout(300)
    ok('shipped app: the setting row and note are there', pg.locator('#settings .seg[data-key="advopen"] button').count() == 3 and 'collapsed' in pg.text_content('#advNote'))
    v = axe(pg); ok('shipped app: axe clean with Settings open', not v, str(v))
    pg.close(); b.close()

ok('no page errors or console errors', not errs, str(errs[:3]))
n = sum(1 for _, c in res if c)
print('%d of %d PASS' % (n, len(res)) if n == len(res) else '%d of %d PASS, %d FAILED' % (n, len(res), len(res) - n))
sys.exit(0 if n == len(res) else 1)
