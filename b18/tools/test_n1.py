# N1 (Nov 26, 2026): digits in Atkinson Hyperlegible everywhere (PERMANENT RULE, keep this check passing in every later build),
# Recommend this app, Print a section or subsection, Return to top on app pages, Back to calculators, Section 49 jump menus.
# Run in the cloud after cloud_build.py build: python3 test_n1.py
import re
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
HTML = open(APP + '/index.html', encoding='utf-8').read()
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
SHARE = 'https://app.vantageinfusions.com/'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)

def open_set(pg):   # build 9: on a phone reading screen, Reading settings is in the toolbar's More menu
    if pg.is_visible('#setBtn'): pg.click('#setBtn')
    else: pg.click('#rbMoreBtn'); pg.wait_for_timeout(250); pg.click('#rbMore [data-m="set"]')
# ---------- static checks on the built file: the digits rule ----------
faces = re.findall(r"@font-face\{font-family:'BR Digits';font-style:(\w+);font-weight:(\d+);[^}]*src:url\((atkinson-hyperlegible-latin-\d+-\w+\.woff2)\)[^}]*unicode-range:U\+0030-0039;\}", HTML)
ok('N1a: BR Digits faces: 4 styles on the Atkinson files, range U+0030-0039', sorted((a, b) for a, b, c in faces) == [('italic', '400'), ('italic', '700'), ('normal', '400'), ('normal', '700')], faces)
body = re.sub(r'@font-face\{[^}]*\}', '', HTML)
decl = re.findall(r'font-family\s*:\s*([^;}"]+)', body)
bad = [d for d in decl if not d.strip().startswith("'BR Digits'") and d.strip() != 'inherit']
ok('N1a: every font-family declaration starts with BR Digits (%d checked)' % len(decl), not bad, bad[:5])
attr = re.findall(r'font-family="([^"]+)"', body)
ok('N1a: every SVG font-family attribute starts with BR Digits (%d checked)' % len(attr), len(attr) > 500 and all(a.startswith("'BR Digits'") for a in attr), [a for a in attr if not a.startswith("'BR Digits'")][:3])
rf = re.findall(r'--rfont\s*:\s*([^;}]+)', body)
ok('N1a: all %d reading-font values start with BR Digits' % len(rf), len(rf) >= 9 and all(x.strip().startswith("'BR Digits'") for x in rf), rf[:2])
ok('N1a: form controls take font-family: inherit', 'button, input, select, textarea, output { font-family: inherit; }' in HTML)
ok('N1a: About credits the digits rule', 'Every digit, 0 to 9, is drawn in Atkinson Hyperlegible' in HTML and 'Atkinson Hyperlegible (Braille Institute)' in HTML)
ok('N1b: menu and About have Recommend this app', HTML.count('data-act="recommend"') == 2)
ok('N1e: 13 Back to calculators buttons (N5 added SOFA)', HTML.count('data-act="calcback"') == 18)

FONTS = ['default', 'nunito', 'serif', 'dyslexic', 'system', 'georgia', 'baskerville', 'palatino', 'slab']   # B8: Atkinson is the default; Nunito is a choice
THEMES = [('light', None, None), ('sepia', 'sepia', None), ('dark', 'dark', None), ('night', 'dark', 'night'), ('lowvision', 'lowvision', None)]
CHECK = r"""async (sels) => {
  await document.fonts.ready;
  const out = [];
  for (const [name, sel, isSvg] of sels) {
    const el = document.querySelector(sel);
    if (!el) { out.push(name + ': element not found'); continue; }
    const cs = getComputedStyle(el), fam = cs.fontFamily.replace(/['"]/g, '');
    if (!fam.startsWith('BR Digits')) { out.push(name + ': family is ' + fam.slice(0, 60)); continue; }
    if (isSvg) continue;
    await document.fonts.load(cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' "BR Digits"', '0123456789');
    const copy = 'position:absolute;left:-9999px;white-space:pre;font-size:' + cs.fontSize + ';font-weight:' + cs.fontWeight + ';font-style:' + cs.fontStyle + ';letter-spacing:' + cs.letterSpacing + ';font-variant-numeric:' + cs.fontVariantNumeric + ';font-feature-settings:' + cs.fontFeatureSettings;
    const sp = document.createElement('span'); sp.textContent = '0123456789'; sp.style.cssText = copy + ';font-family:' + cs.fontFamily; document.body.appendChild(sp);
    const pr = document.createElement('span'); pr.textContent = '0123456789'; pr.style.cssText = copy + ';font-family:"Atkinson Hyperlegible"'; document.body.appendChild(pr);
    const w1 = sp.getBoundingClientRect().width, w2 = pr.getBoundingClientRect().width;
    sp.remove(); pr.remove();
    if (w1 > 0 && Math.abs(w1 - w2) > 0.6) out.push(name + ': digits are ' + w1.toFixed(1) + 'px wide, Atkinson is ' + w2.toFixed(1));
  }
  return out;
}"""
CHAP_SELS = [['body', 'body'], ['top bar title', '#bartitle'], ['h2', '#content h2'], ['h3', '#content h3'], ['h4', '#content h4'], ['table header', '#content th'], ['table cell', '#content td'],
             ['paragraph', '#content p'], ['citation number', '#content sup.cite'], ['Caveat label', '#drawer .tocgrp span'], ['menu row number', '#toclist .tocrow .n'], ['SVG figure text', '#content svg text', True],
             ['pin button', '#content button.pinsec'], ['reading settings value', '#settings output']]
def fresh(b, w=390, h=844):
    pg = b.new_page(viewport={'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("d=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d))}", DISC)
    pg.reload(); pg.wait_for_timeout(700)
    return pg
def hashgo(pg, h, t=600): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
def setlook(pg, font, theme, tone):
    pg.evaluate("([f,t,n])=>{const r=document.documentElement; if(f==='default') r.removeAttribute('data-font'); else r.setAttribute('data-font',f); if(!t) r.removeAttribute('data-theme'); else r.setAttribute('data-theme',t); if(n) r.setAttribute('data-tone',n); else r.removeAttribute('data-tone');}", [font, theme, tone])

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = fresh(b)
    # ---------- N1a: the digits matrix: every font choice x every theme, on a chapter with a figure ----------
    hashgo(pg, '#/x21-0', 900)
    fails = []; combos = 0
    for f in FONTS:
        for (tn, th, tone) in THEMES:
            setlook(pg, f, th, tone); combos += 1
            r = pg.evaluate(CHECK, [[x[0], x[1], len(x) > 2] for x in CHAP_SELS])
            fails += ['%s/%s: %s' % (f, tn, x) for x in r]
    ok('N1a: digits in Atkinson Hyperlegible: %d font x theme combinations on a chapter page, %d elements each' % (combos, len(CHAP_SELS)), not fails, fails[:6])
    setlook(pg, 'default', None, None)
    # through the real Settings control: choose each font in the panel and read the stack
    open_set(pg); pg.wait_for_timeout(300)
    got = []
    for f in FONTS:
        pg.click('.fontpick button[data-v="%s"]' % f); pg.wait_for_timeout(120)
        got.append(pg.evaluate("()=>[document.documentElement.getAttribute('data-font'), getComputedStyle(document.querySelector('#page')).fontFamily.replace(/['\"]/g,'').slice(0,9)]"))
    ok('N1a: choosing each font in Settings keeps BR Digits first', all(g[1] == 'BR Digits' for g in got) and [g[0] for g in got][1:] == FONTS[1:], got)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('bref.settings')||'{}'); s.font='default'; localStorage.setItem('bref.settings', JSON.stringify(s));}")
    pg.reload(); pg.wait_for_timeout(700)
    st = pg.evaluate("()=>[...document.fonts].filter(f=>f.family.replace(/['\"]/g,'')==='BR Digits').map(f=>f.status)")
    ok('N1a: document.fonts lists 4 BR Digits faces and at least one loaded', len(st) == 4 and 'loaded' in st, st)
    # other pages, default font plus two more fonts, light and low vision
    PSELS = {'#/tools': [['tool input', '#cMapS'], ['tool result', '#oMap'], ['calculator h3', '#calc-map h3'], ['calculator note', '#calc-map .cnotes li']],
             '#/lookup': [['lookup search', '#lkq'], ['lookup row', '#content .lkrow, #content .chip, #content li']],
             '#/': [['home heading', '#content h3'], ['home text', '#content p']],
             '#/quiz': [['quiz page', '#content p']], '#/exam': [['exam page', '#content p']], '#/news': [['news date', '#content .newsd']]}
    pf = []
    for f, th, tone in [('default', None, None), ('serif', 'dark', None), ('dyslexic', 'lowvision', None), ('system', 'dark', 'night')]:
        for h, sels in PSELS.items():
            hashgo(pg, h, 500); setlook(pg, f, th, tone)
            r = pg.evaluate(CHECK, [[x[0], x[1], False] for x in sels])
            pf += ['%s %s %s: %s' % (f, th, h, x) for x in r if 'not found' not in x]
    ok('N1a: digits rule on Tools, Lookup, Home, Quiz, Exam and What\'s new in four looks', not pf, pf[:5])
    setlook(pg, 'default', None, None)
    # a toast (created by the app)
    hashgo(pg, '#/x21-0', 700)
    pg.evaluate("()=>{const t=document.querySelector('#toast'); t.textContent='Timer 10 minutes'; t.hidden=false}")
    r = pg.evaluate(CHECK, [['toast', '#toast', False]]); ok('N1a: toast text', not r, r)
    # print media
    pg.emulate_media(media='print')
    r = pg.evaluate(CHECK, [[x[0], x[1], len(x) > 2] for x in CHAP_SELS[:12]])
    ok('N1a: digits rule also holds in print media', not r, r[:4])
    pg.emulate_media(media='screen')

    # ---------- N1b: Recommend this app ----------
    hashgo(pg, '#/', 500)
    pg2 = fresh(b)
    pg2.evaluate("()=>{Object.defineProperty(Navigator.prototype,'share',{configurable:true,value:async function(d){window.__shared=d;}});}")
    pg2.evaluate("()=>document.querySelector('#menuBtn').click()"); pg2.wait_for_timeout(300)
    pg2.click('#drawer button[data-act="recommend"]'); pg2.wait_for_timeout(400)
    sh = pg2.evaluate("()=>window.__shared || null")
    ok('N1b: Recommend uses the share sheet with only the public General URL', sh and sh.get('url') == SHARE and 'hospital' not in (sh.get('text') or '').lower() and 'Reston' not in str(sh), sh)
    pg2.evaluate("()=>{Object.defineProperty(Navigator.prototype,'share',{configurable:true,value:undefined}); window.__copied=null; Object.defineProperty(Navigator.prototype,'clipboard',{configurable:true,get:()=>({writeText:async t=>{window.__copied=t;}})});}")
    hashgo(pg2, '#/about', 500)
    pg2.click('#content button[data-act="recommend"]'); pg2.wait_for_timeout(500)
    tx = pg2.evaluate("()=>document.querySelector('#toast').textContent")
    ok('N1b: with no share sheet the link is copied and the toast says so', pg2.evaluate("()=>window.__copied") == SHARE and SHARE in tx and 'copied' in tx.lower(), tx)
    pg2.evaluate("()=>{Object.defineProperty(Navigator.prototype,'clipboard',{configurable:true,get:()=>({writeText:async t=>{throw new Error('no');}})}); document.execCommand=()=>false;}")
    pg2.click('#content button[data-act="recommend"]'); pg2.wait_for_timeout(500)
    tx = pg2.evaluate("()=>document.querySelector('#toast').textContent")
    ok('N1b: if copying fails the toast shows the link to copy by hand', SHARE in tx and 'Copy this link' in tx, tx)
    ok('N1b: About shows the public link', pg2.evaluate("()=>!!document.querySelector('#content a[href=\"%s\"]')" % SHARE))
    pg2.close()

    # ---------- N1d: Return to top on every long app page ----------
    pg3 = fresh(b, 390, 700)
    longs = []; shorts = []
    for h in ['#/tools', '#/lookup', '#/faq', '#/about', '#/terms', '#/news', '#/', '#/unit', '#/review', '#/quiz', '#/exam', '#/scenarios']:
        hashgo(pg3, h, 700)
        H = pg3.evaluate("()=>document.documentElement.scrollHeight")
        if H < 1500: shorts.append(h); continue
        pg3.evaluate("()=>window.scrollTo(0, 1200)"); pg3.wait_for_timeout(500)
        vis = pg3.evaluate("()=>({fab: !document.querySelector('#fab').hidden, top: !!document.querySelector('#fabTop').offsetParent, out: !!document.querySelector('#fabOut').offsetParent, al: document.querySelector('#fabTop').getAttribute('aria-label')})")
        pg3.click('#fabTop'); pg3.wait_for_timeout(1200)
        y = pg3.evaluate("()=>window.scrollY")
        long_ok = vis['fab'] and vis['top'] and not vis['out'] and y < 40 and 'page' in vis['al']
        longs.append((h, long_ok))
        ok('N1d: %s shows the up-arrow after a screen and it returns to the top' % h, long_ok, (vis, y))
        pg3.evaluate("()=>window.scrollTo(0, 0)"); pg3.wait_for_timeout(300)
        ok('N1d: %s hides the up-arrow at the top' % h, pg3.evaluate("()=>document.querySelector('#fab').hidden"))
    ok('N1d: at least 5 long app pages were exercised (short pages: %s)' % ', '.join(shorts), len(longs) >= 5, [x[0] for x in longs])
    hashgo(pg3, '#/x21-0', 800); pg3.evaluate("()=>window.scrollTo(0, 2500)"); pg3.wait_for_timeout(500)
    ok('N1d: chapters still show both buttons (On this page and Top)', pg3.evaluate("()=>!!document.querySelector('#fabOut').offsetParent && !!document.querySelector('#fabTop').offsetParent"))
    pg3.close()

    # ---------- N1e: Back to calculators ----------
    pg4 = fresh(b, 390, 700); hashgo(pg4, '#/tools', 800)
    n = pg4.evaluate("()=>document.querySelectorAll('.calcback').length")
    adj = pg4.evaluate("()=>[...document.querySelectorAll('.calcback')].every(p=>p.previousElementSibling && p.previousElementSibling.classList.contains('cout'))")
    ok('N1e: 13 Back to calculators links, each right under a result', n == 18 and adj, (n, adj))
    pg4.evaluate("()=>document.querySelector('#calc-ciwa .calcback').scrollIntoView({block:'center'})"); pg4.wait_for_timeout(300)
    pg4.click('#calc-ciwa .calcback button'); pg4.wait_for_timeout(500)
    r = pg4.evaluate("()=>({top: document.querySelector('#calc-jump').getBoundingClientRect().top, act: document.activeElement.textContent})")
    ok('N1e: the link returns to the calculator list and puts focus on its first link', -5 < r['top'] < 200 and r['act'] == 'MAP', r)
    pg4.evaluate("()=>{document.querySelector('#cMapS').value='120'; document.querySelector('#cMapD').value='70'; document.querySelector('#cMapD').dispatchEvent(new Event('input',{bubbles:true}))}"); pg4.wait_for_timeout(200)
    ok('N1e: a result still renders and the link stays after it', 'MAP 87 mm Hg' in pg4.evaluate("()=>document.querySelector('#oMap').textContent") and pg4.evaluate("()=>!!document.querySelector('#oMap + .calcback')"))
    pg4.close()

    # ---------- N1f: jump menus in Section 49 and other subsections ----------
    pg5 = fresh(b, 390, 800); hashgo(pg5, '#/s32', 1200)
    menus = pg5.evaluate("()=>[...document.querySelectorAll('#content .jump')].map(j=>[j.previousElementSibling.textContent.replace(/\\s+/g,' ').slice(0,40), j.querySelectorAll('option').length-1, j.querySelector('label').textContent])")
    counts = [m[1] for m in menus]
    ok('N1f: 8 Jump to a drug menus with 10, 9, 11, 8, 2, 4, 4, 6 entries (53 drugs and the bolus table)', counts == [10, 9, 11, 8, 2, 4, 4, 6] and sum(counts) == 54 and all(m[2] == 'Jump to a drug' for m in menus), menus)
    ov = pg5.evaluate("()=>({chips: document.querySelectorAll('details.drugov .chip').length, groups: document.querySelectorAll('details.drugov .ovg').length, open: document.querySelector('details.drugov').open, sum: document.querySelector('details.drugov summary').textContent})")
    ok('N1f: the Section 49 overview lists all 53 in 8 groups (collapsed until opened)', ov['chips'] == 54 and ov['groups'] == 8 and not ov['open'] and '53' in ov['sum'], ov)
    ok('N1f: 53 Back to the drug list links, one after each monograph', pg5.evaluate("()=>document.querySelectorAll('#content .backlist').length") == 54)
    ok('N1f: every backlist link sits right before the next heading', pg5.evaluate("()=>[...document.querySelectorAll('#content .backlist')].every(p=>{const n=p.nextElementSibling; return n && /^H[34]$/.test(n.tagName);})"))
    ok('N1f: every menu has a visible label tied to its select', pg5.evaluate("()=>[...document.querySelectorAll('#content .jump')].every(j=>{const l=j.querySelector('label'), s=j.querySelector('select'); return l.htmlFor===s.id && l.textContent.length>5})"))
    # choose a drug
    pg5.select_option(pg5.evaluate("()=>'#'+document.querySelectorAll('#content .jump select')[2].id"), label='Verapamil (Calan), IV')
    pg5.wait_for_timeout(500)
    r = pg5.evaluate("()=>({act: document.activeElement.textContent, top: document.activeElement.getBoundingClientRect().top})")
    ok('N1f: choosing Verapamil scrolls to it, focuses the heading and resets the menu', r['act'].startswith('Verapamil') and 40 < r['top'] < 200, r)
    ok('N1f: the menu returns to Choose one', pg5.evaluate("()=>document.querySelectorAll('#content .jump select')[2].value") == '')
    # back to the drug list from the end of that monograph
    pg5.evaluate("()=>{const h=document.activeElement; h.nextElementSibling; const p=[...document.querySelectorAll('#content .backlist')].find(b=>b.nextElementSibling && b.nextElementSibling.textContent.startsWith('Adenosine')); p.scrollIntoView({block:'center'});}"); pg5.wait_for_timeout(300)
    pg5.evaluate("()=>[...document.querySelectorAll('#content .backlist')].find(b=>b.nextElementSibling && b.nextElementSibling.textContent.startsWith('Adenosine')).querySelector('button').click()"); pg5.wait_for_timeout(500)
    r = pg5.evaluate("()=>({tag: document.activeElement.tagName, id: document.activeElement.id, top: document.querySelector('#'+document.activeElement.id).getBoundingClientRect().top, lab: document.activeElement.closest('.jump').querySelector('label').textContent})")
    ok('N1f: Back to the drug list focuses the menu of that subsection (49.3)', r['tag'] == 'SELECT' and r['id'] == pg5.evaluate("()=>document.querySelectorAll('#content .jump select')[2].id") and r['top'] < 400, r)
    pg5.evaluate("()=>[...document.querySelectorAll('#content .backlist')][5].querySelectorAll('button')[1].click()"); pg5.wait_for_timeout(500)
    ok('N1f: All Section 49 drugs focuses the overview', pg5.evaluate("()=>document.activeElement.tagName+' '+document.activeElement.closest('details').className") == 'SUMMARY drugov ui')
    pg5.evaluate("()=>[...document.querySelectorAll('details.drugov .chip')].find(c=>c.textContent.startsWith('Sugammadex')).click()"); pg5.wait_for_timeout(500)
    ok('N1f: an overview chip jumps to its monograph', pg5.evaluate("()=>document.activeElement.textContent.startsWith('Sugammadex')"))
    # every chapter: menus where (and only where) a subsection has 4 or more h4 headings (outside Advanced blocks, as app.js addJumps;
    # D6's 40.3 and 40.4 were the first units with 3 topic headings plus an Advanced heading)
    mism = []; total = 0
    ids = pg5.evaluate("()=>[...document.querySelectorAll('#toclist .tocrow a[data-go]')].map(a=>a.dataset.go)")
    for cid in ids:
        hashgo(pg5, '#/' + cid, 120)
        r = pg5.evaluate("""()=>{const sec=document.querySelector('section.chap'); if(!sec) return [0,0]; let g=null, exp=0; const isDrug=sec.querySelector('h2')&&sec.querySelector('h2').id==='s32'; const gs=[];
          sec.querySelectorAll('h3,h4').forEach(h=>{ if(h.closest('div.adv')) return; if(h.tagName==='H3'){ g=h.classList.contains('secrefhead')?null:{n:0}; if(g) gs.push(g);} else if(g) g.n++; });
          exp=gs.filter(x=>x.n>=(isDrug?1:4)).length; return [exp, sec.querySelectorAll('.jump').length]; }""")
        total += r[1]
        if r[0] != r[1]: mism.append((cid, r))
    ok('N1f: jump menus match the rule (4 or more topic headings; every Section 49 subsection) in all %d chapters; %d menus in all' % (len(ids), total), not mism and total > 80, mism[:5])

    # ---------- N1c: print ----------
    hashgo(pg5, '#/s32', 1000)
    pg5.evaluate("()=>{window.__printed=0; window.print=()=>{window.__printed++}}")
    secs = pg5.evaluate("()=>document.querySelectorAll('#content section.chap > h2 ~ .pinrow .prbtn').length")
    subs = pg5.evaluate("()=>[document.querySelectorAll('#content .prsub:not(.tsbtn)').length, [...document.querySelectorAll('#content h3')].filter(h=>!h.classList.contains('secrefhead')).length]")
    ok('N1c: a Print button on the section and on every subsection heading', secs == 1 and subs[0] == subs[1] == 8, (secs, subs))
    ok('N1c: the print buttons are named', pg5.evaluate("()=>[...document.querySelectorAll('#content .prbtn:not(.tsbtn)')].every(b=>/^Print /.test(b.getAttribute('aria-label')))"))
    pg5.evaluate("()=>[...document.querySelectorAll('#content .prsub:not(.tsbtn)')][1].click()")
    pg5.wait_for_selector('#prPop:not([hidden])', timeout=3000)   # PR1: the subsection button opens the print choice; Full subsection is preselected
    pg5.evaluate("()=>document.getElementById('prGo').click()")
    pg5.wait_for_function("()=>window.__printed>0", timeout=5000)
    pg5.emulate_media(media='print')
    vis = pg5.evaluate("""()=>{const v=e=>e.checkVisibility({checkVisibilityCSS:true}); const sec=document.querySelector('section.chap');
      return {h2: v(sec.querySelector('h2')), h3: [...sec.querySelectorAll('h3')].filter(v).map(h=>h.textContent.replace(/\\s+/g,' ').trim()), h4: [...sec.querySelectorAll('h4')].filter(v).length,
              ui: [...sec.querySelectorAll('.ui')].filter(v).length, head: [...sec.querySelectorAll('.prhead')].filter(v).map(x=>x.textContent), foot: [...sec.querySelectorAll('.prfoot')].filter(v).length,
              title: document.title, bar: v(document.querySelector('#bar'))}}""")
    ok('N1c: printing 49.2 shows only that subsection (9 headings, no buttons or menus)', len(vis['h3']) == 2 and vis['h3'][0].startswith('49.2') and vis['h3'][1].startswith('Sources for') and vis['h4'] == 9 and vis['ui'] == 0 and not vis['bar'], vis)
    ok('N1c: print header names the subsection, footer is there, tab title set', len(vis['head']) == 1 and vis['head'][0].startswith('Bedside Ref: 49.2') and vis['foot'] == 1 and vis['title'].startswith('Bedside Ref 49.2'), vis['head'])
    src = pg5.evaluate("""()=>{const v=e=>e.checkVisibility({checkVisibilityCSS:true}); const sec=document.querySelector('section.chap'); const h=document.getElementById(sec.querySelectorAll('h3')[1].id);
      const lis=[...sec.querySelectorAll('ol.secreflist > li')].filter(v); const cited=new Set(); let node=h; const stop=[...sec.querySelectorAll('h3,h2')];
      const nxt=stop[stop.indexOf(h)+1]; const r=document.createRange(); r.setStartBefore(h); r.setEndBefore(nxt); const nums=new Set([...r.cloneContents().querySelectorAll('sup.cite a')].map(a=>a.textContent.trim()));
      return {shown: lis.map(l=>l.value+''), cited: [...nums].sort((a,b)=>a-b), allLis: sec.querySelectorAll('ol.secreflist > li').length, head: [...sec.querySelectorAll('h3.secrefhead')].filter(v).length}}""")
    ok('N1c: only the cited sources print, numbered as in the section', src['shown'] and sorted(src['shown'], key=int) == src['cited'] and src['allLis'] > len(src['shown']) and src['head'] == 1, src)
    bw = pg5.evaluate("""()=>{const s=document.querySelector('section.chap'); const c=(e)=>getComputedStyle(e); const th=s.querySelector('th'), td=s.querySelector('td'), a=s.querySelector('a');
      return [c(s.querySelector('h2')).color, c(s.querySelector('h2')).backgroundColor, c(th).backgroundColor, c(td).color, c(a).color, c(document.querySelector('#content')).backgroundColor]}""")
    ok('N1c: black and white: black text on white for the title, tables and links', all(x in ('rgb(0, 0, 0)', 'rgb(255, 255, 255)') for x in bw), bw)
    pg5.emulate_media(media='screen')
    pg5.evaluate("()=>window.dispatchEvent(new Event('afterprint'))"); pg5.wait_for_timeout(200)
    cl = pg5.evaluate("()=>({prt: document.body.classList.contains('prtmode'), prx: document.querySelectorAll('[data-prx]').length, head: document.querySelectorAll('.prhead,.prfoot').length, title: document.title})")
    ok('N1c: after printing everything is restored', not cl['prt'] and cl['prx'] == 0 and cl['head'] == 0 and 'Bedside Ref' in cl['title'] and not cl['title'].startswith('Bedside Ref 49.2'), cl)
    # whole section
    pg5.evaluate("()=>{window.__printed=0; document.querySelector('#content .prbtn:not(.prsub)').click()}")
    pg5.wait_for_function("()=>window.__printed>0", timeout=5000); pg5.emulate_media(media='print')
    vs = pg5.evaluate("""()=>{const v=e=>e.checkVisibility({checkVisibilityCSS:true}); const sec=document.querySelector('section.chap'); return {h3: [...sec.querySelectorAll('h3')].filter(v).length, h4: [...sec.querySelectorAll('h4')].filter(v).length, lis: [...sec.querySelectorAll('ol.secreflist > li')].filter(v).length, all: sec.querySelectorAll('ol.secreflist > li').length, jump: [...sec.querySelectorAll('.jump,details.drugov,.backlist')].filter(v).length}}""")
    ok('N1c: printing the section shows every subsection, drug and source, and no menus', vs['h3'] == 9 and vs['h4'] == 54 and vs['lis'] == vs['all'] and vs['jump'] == 0, vs)
    pg5.emulate_media(media='screen'); pg5.evaluate("()=>window.dispatchEvent(new Event('afterprint'))")
    # continuous scrolling: other loaded sections are hidden when printing one
    pg5.evaluate("()=>{const s=JSON.parse(localStorage.getItem('bref.settings')||'{}'); s.scroll='continuous'; localStorage.setItem('bref.settings', JSON.stringify(s));}")
    pg5.reload(); pg5.wait_for_timeout(800); hashgo(pg5, '#/s31', 1200)
    pg5.evaluate("()=>{window.__printed=0; window.print=()=>{window.__printed++}; window.scrollTo(0, document.body.scrollHeight)}"); pg5.wait_for_timeout(1500)
    nsec = pg5.evaluate("()=>document.querySelectorAll('section.chap').length")
    pg5.evaluate("()=>document.querySelector('section.chap .prbtn:not(.prsub)').click()"); pg5.wait_for_function("()=>window.__printed>0", timeout=5000); pg5.emulate_media(media='print')
    shown = pg5.evaluate("()=>[...document.querySelectorAll('section.chap')].filter(s=>s.checkVisibility({checkVisibilityCSS:true})).length")
    ok('N1c: with continuous scrolling only the chosen section prints (%d loaded)' % nsec, shown == 1, shown)
    pg5.emulate_media(media='screen'); pg5.evaluate("()=>window.dispatchEvent(new Event('afterprint'))")
    pg5.close()

    # ---------- accessibility of the new controls (axe), Section 49 and Tools in five looks ----------
    import os, subprocess
    AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
    if not os.path.exists(AXEJS):
        os.makedirs('/root/axe', exist_ok=True); subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
    AXE = open(AXEJS).read()
    RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' | '))}"
    pa = fresh(b, 390, 844); av = {}
    for (tn, th, tone) in THEMES:
        for h in ['#/s32', '#/tools', '#/x21-15']:
            hashgo(pa, h, 700); setlook(pa, 'default', th, tone); pa.wait_for_timeout(200)
            if not pa.evaluate("typeof axe !== 'undefined'"): pa.add_script_tag(content=AXE)
            r = pa.evaluate(RUN)
            if r: av['%s %s' % (tn, h)] = r
    ok('N1: axe finds no violations on Section 49, the calculators and a drug deep dive in five themes', not av, av)
    pa.close()
    ok('no console or page errors', not errs, errs[:3])
    b.close()
bad = [n for n, c in res if not c]
print('\n%d checks, %d failed' % (len(res), len(bad)))
if bad: print('FAILED:', bad); raise SystemExit(1)
