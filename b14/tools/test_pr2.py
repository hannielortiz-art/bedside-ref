# PR2 (Nov 30, 2026, Hanniel, built with D6): the look, second pass, and the per-section revision note removed.
# a. Contents menu: white background, a firmer neutral gray 2 px divider; Part headings solid bands again (navy for Front and
#    Back matter, deep red for Home and the Parts, white capitals, gold Part number; the open Part a darker shade).
# b. Top bar solid deep red (the theme's chrome color), white icons and title.  c. Section badge white with a red number
#    (night: tan badge, dark number).  d. Bottom toolbar solid deep red, white icons and labels; the selected button a pale
#    blue-gray block with a red icon and label (dark and night: a muted lighter shade).  e. Chapter banner number: white
#    circle, navy number (night: tan).  f. Numbered list circles, Sources lists included: navy with white (light, sepia), pale
#    blue with navy (dark), tan with dark brown (night); step lists keep red.  g. Light-theme pink tints become a pale
#    blue-gray (red warning boxes and the pink highlighter stay); dark table borders neutral gray; sepia and night unchanged;
#    low vision unchanged everywhere.  h. Tables: plain cells, no striping, darker lines, a soft shadow.  i. Home cards
#    unchanged.  5. The revision line on every section is gone; the Revision History section stays.
# Contrast is checked in every theme (light, sepia, dark, night, low vision, and Auto with a dark device), axe at zero.
# Build 5 (Dec 16, 2026, Hanniel: "The after is great."): the new look replaces a to d and i outside low vision. Top and bottom
#    bars take the page color (a see-through material) with dark title and labels and wine (dark: pink) icons; the marked
#    toolbar item is the accent color, heavier, on the bar itself. The section badge takes the body system's color. Contents
#    rows are plain cards with sentence-case names (Night keeps its warm bands). Home has the wine Continue card and colored
#    tile icons. e to h and 5 are unchanged, and low vision is unchanged everywhere.
# Run in the cloud after cloud_build.py build: python3 test_pr2.py
import os, re, json, subprocess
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
IX = open(APP + '/index.html', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info)
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
CONTRAST = """([a,b])=>{const p=(c)=>{const x=document.createElement('i');x.style.color=c;document.body.appendChild(x);const m=getComputedStyle(x).color.match(/[\\d.]+/g).map(Number);x.remove();return m;};
 const L=(c)=>{const v=p(c).slice(0,3).map(n=>{n/=255;return n<=0.03928?n/12.92:Math.pow((n+0.055)/1.055,2.4)});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]};
 const l1=L(a),l2=L(b);return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);}"""
def rgb(h):
    h = h.lstrip('#'); return 'rgb(%d, %d, %d)' % tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
THEMES = ['light', 'sepia', 'dark', 'night', 'lowvision']
CHROME = {'light': '#eceef2', 'sepia': '#f3ead9', 'dark': '#1b1e21', 'night': '#130d0a', 'lowvision': '#000000'}   # build 5: the page color
MAT = {'light': 'rgba(236, 238, 242, 0.92)', 'sepia': 'rgba(243, 234, 217, 0.92)', 'dark': 'rgba(27, 30, 33, 0.9)', 'night': 'rgba(19, 13, 10, 0.92)', 'lowvision': 'rgb(0, 0, 0)'}
INK = {'light': 'rgb(31, 36, 39)', 'sepia': 'rgb(31, 36, 39)', 'dark': 'rgb(233, 229, 224)', 'night': 'rgb(236, 208, 162)'}       # bar title
ACC = {'light': 'rgb(140, 47, 63)', 'sepia': 'rgb(140, 47, 63)', 'dark': 'rgb(243, 174, 187)', 'night': 'rgb(240, 169, 118)'}     # bar icons, marked item
TAB = {'light': 'rgb(90, 97, 102)', 'sepia': 'rgb(90, 97, 102)', 'dark': 'rgb(154, 165, 171)', 'night': 'rgb(220, 192, 143)'}     # toolbar labels
SYS27 = {'light': ('rgb(16, 116, 104)', 'rgb(255, 255, 255)'), 'sepia': ('rgb(16, 116, 104)', 'rgb(255, 255, 255)'), 'dark': ('rgb(95, 211, 195)', 'rgb(20, 22, 24)'), 'night': ('rgb(95, 211, 195)', 'rgb(20, 22, 24)')}   # Section 27: kidney, gut, hormones


def fresh(ctx, settings, w=390, h=844):
    pg = ctx.new_page(); pg.set_viewport_size({'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("([s,d])=>{localStorage.clear(); localStorage.setItem('bref.settings', JSON.stringify(s)); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify('done'));}", [settings, DISC])
    pg.reload(); pg.wait_for_timeout(900)
    return pg
def go(pg, h, t=1000): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
cs = lambda pg, sel, prop, pseudo=None: pg.evaluate("([s,p,ps])=>{const e=document.querySelector(s);return e?getComputedStyle(e,ps).getPropertyValue(p):null}", [sel, prop, pseudo])
cvar = lambda pg, v: pg.evaluate("v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim()", v)
# Remove the PR2 block from the CSSOM (it is the last block of app.css) and read computed styles again: used to prove that
# low vision and the Home cards are unchanged.
DROP_PR2 = """()=>{let n=0;for(const sh of document.styleSheets){let r;try{r=sh.cssRules}catch(e){continue}
 let i=[...r].findIndex(x=>x.cssText&&x.cssText.indexOf('--box: #e9eef3')>=0); if(i<0) continue; while(sh.cssRules.length>i){sh.deleteRule(sh.cssRules.length-1);n++}} return n}"""
SNAP = """(sels)=>sels.map(([s,ps])=>{const e=document.querySelector(s);if(!e)return null;const c=getComputedStyle(e,ps||null);
 return ['color','background-color','background-image','border-top-color','border-bottom-color','border-bottom-style','border-right-color','box-shadow','text-transform','font-weight'].map(p=>c.getPropertyValue(p)).join('|')})"""
LV_SELS = [['#bar'], ['#bartitle'], ['#bartitle .n'], ['#searchBtn'], ['#bbar'], ['#bbar button.on'], ['#bbar button:not(.on)'],
           ['#drawer'], ['#drawer .dhead'], ['#drawer .tocgrp'], ['#drawer .tocgrp.tg[style*="navy"]'], ['#drawer .tocgrp.tg[aria-expanded="true"]'],
           ['#drawer .tocrow.cur > a'], ['#content h2'], ['#content h2 .h2num'], ['#content h3'], ['#content ol.secreflist > li', '::before'],
           ['#content td'], ['#content tr:nth-child(even) td'], ['#content th'], ['#content .tw'], ['#content .box'], ['#content .warn'], ['#content .btn'],
           ['#content .lastread .rdbtn'], ['#content table.cardok tr > :first-child']]
HOME_SELS = [['.home'], ['.home .tile'], ['.home .tile .tico'], ['.home .hero'], ['.home .hhead b'], ['.home input'], ['.home .btn'], ['.home .shelf']]

# ---------- A. source ----------
ok('app.css has the PR2 block, last in the file', CSS.rfind('PR2 (Nov 30, 2026)') > CSS.rfind('PR1 (Nov 29, 2026)') > 0)
blk = CSS[CSS.rfind('PR2 (Nov 30, 2026)'):]
if '/* HIG1 text scaling' in blk: blk = blk[:blk.index('/* HIG1 text scaling')]   # Dec 15, 2026: the text scaling, Quick lookup and HIG blocks now follow PR2
ok('PR2 CSS uses font longhands only (no font shorthand)', not re.search(r'[{;\s]font:\s', blk))
ok('PR2 CSS is not pink: none of the old light tints are set in it except to keep Home and sepia unchanged',
   all(l.count('#f7ecee') == 0 or '.home' in l for l in blk.splitlines()) and all('#e4c0c7' not in l or 'sepia' in l or '.home' in l for l in blk.splitlines()))
ok('every PR2 color rule skips low vision (no rule names low vision)', 'data-theme="lowvision"]' not in blk.replace(':not([data-theme="lowvision"])', ''))
ok('the per-section revision line is gone from app.js (no revLine, no .lastrev)', 'revLine' not in JS and 'lastrev' not in JS and 'since the first printing' not in JS and 'Book last revised' not in JS)
ok('and from app.css', 'lastrev' not in CSS)
ok('theme-color follows the lighter top bar (build 5; build 14 cool gray page)', "night ? '#130d0a' : dark ? '#1b1e21' : th === 'sepia' ? '#f3ead9' : '#eceef2'" in JS and '<meta name="theme-color" content="#eceef2">' in IX)
ok("What's new describes the new look and the removed note (dated November 30, 2026)", "'November 30, 2026'" in WN and 'deep red' in WN and 'pale blue-gray' in WN and 'revision note' in WN)
ok('no em dashes in the new What\'s new entry', '—' not in WN.split("'November 30, 2026'")[1].split("{'date'")[0])

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(has_touch=True)
    META = None
    # ---------- B. the revision note is gone from every section; the Revision History stays ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2})
    CH = pg.evaluate("JSON.parse(document.getElementById('meta').textContent).chapters.map(c=>({id:c.id,kind:c.kind,num:c.num,title:c.title}))")
    secs = [c for c in CH if c['kind'] == 'sec']
    bad = []
    for c in secs:
        go(pg, '#/' + c['id'], 220)
        t = pg.evaluate("()=>{const c=document.getElementById('content');return [document.querySelectorAll('#content .lastrev').length, /since the first printing|Book last revised|No changes recorded in the/.test(c.innerText), !!document.querySelector('#content .lastread')]}")
        if t[0] or t[1] or not t[2]: bad.append((c['num'], t))
    ok('no revision note on any of the %d sections (the Last opened line stays)' % len(secs), not bad and len(secs) > 40, bad[:4])
    rc = [c for c in CH if re.search('revision history', c['title'] or '', re.I)]
    ok('the Revision History section is still there', len(rc) == 1)
    go(pg, '#/' + rc[0]['id'], 900)
    rv = pg.evaluate("()=>document.getElementById('content').innerText")
    ok('Revision History lists the D6 rows (40.2, 40.3, 40.4, 40.5, 25.30)', all(re.search(r'\b%s\b' % re.escape(s), rv) for s in ('40.2', '40.3', '40.4', '40.5', '25.30')) and 'Depth batch D6' in rv)
    pg.close()

    # ---------- C. each theme at 390 px: bar, badge, toolbar, menu, banner, number circles, tables, contrast ----------
    for th in THEMES:
        pg = fresh(ctx, {'theme': th, 'uiv': 2})
        go(pg, '#/s27')
        lv = th == 'lowvision'; night = th == 'night'
        bar = cs(pg, '#bar', 'background-color')
        ok('%s: top bar is the page color %s (%s)' % (th, CHROME[th], MAT[th]), bar == MAT[th] and cs(pg, '#bar', 'background-image') == 'none', bar)
        tc = cs(pg, '#bartitle', 'color'); ic = cs(pg, '#searchBtn', 'color')
        c1 = pg.evaluate(CONTRAST, [tc, bar]); c2 = pg.evaluate(CONTRAST, [ic, bar])
        ok('%s: top bar title %.1f and icons %.1f contrast (4.5)' % (th, c1, c2), c1 >= 4.5 and c2 >= 4.5, (tc, ic, bar))
        # build 9: on a phone reading screen the round search button carries the glass search color (darker orange on light bars)
        RBS = {'light': 'rgb(166, 83, 0)', 'sepia': 'rgb(166, 83, 0)', 'dark': 'rgb(232, 150, 60)', 'night': 'rgb(240, 169, 118)'}
        if not lv: ok('%s: title dark on the light bar (pale on the dark ones), search icon the glass search color' % th, tc == INK[th] and ic == RBS[th], (tc, ic))
        meta = pg.get_attribute('meta[name="theme-color"]', 'content')
        ok('%s: theme-color meta %s' % (th, CHROME[th]), meta == CHROME[th], meta)
        nb, nc = cs(pg, '#bartitle .n', 'background-color'), cs(pg, '#bartitle .n', 'color')
        c3 = pg.evaluate(CONTRAST, [nc, nb])
        want = (rgb('#ffd400'), 'rgb(0, 0, 0)') if lv else SYS27[th]
        ok('%s: section badge %s (the body system color) with %s number, contrast %.1f' % (th, want[0], want[1], c3), (nb, nc) == want and c3 >= 4.5, (nb, nc))
        # bottom toolbar (Contents is marked in a chapter)
        bb = cs(pg, '#bbar', 'background-color')
        on = pg.evaluate("(()=>{const b=document.querySelector('#bbar button.on'),s=getComputedStyle(b);return [b.dataset.act,s.color,s.backgroundColor,s.fontWeight]})()")
        off = pg.evaluate("(()=>{const b=document.querySelector('#bbar button:not(.on)'),s=getComputedStyle(b);return s.color})()")
        c4 = pg.evaluate(CONTRAST, [off, bb]); c5 = pg.evaluate(CONTRAST, [on[1], on[2] if lv else bb])   # build 5: the marked item sits on the bar itself
        if lv:
            ok('lowvision: toolbar unchanged (black, yellow labels, yellow marked item)', bb == 'rgb(0, 0, 0)' and off == rgb('#ffd400') and on[2] == rgb('#ffd400'), (bb, off, on))
        else:
            ok('%s: toolbar is the page color (%s) with %s labels' % (th, MAT[th], TAB[th]), bb == MAT[th] and off == TAB[th], (bb, off))
            ok('%s: marked item (%s) is the accent color %s on the bar, bold' % (th, on[0], ACC[th]), on[0] == 'toc' and on[2] == 'rgba(0, 0, 0, 0)' and on[1] == ACC[th] and int(on[3]) >= 700, on)
        ok('%s: toolbar labels contrast %.1f, marked item %.1f (4.5)' % (th, c4, c5), c4 >= 4.5 and c5 >= 4.5, (off, bb, on))
        # chapter banner number
        h2b, nb2, nc2 = cs(pg, '#content h2', 'background-color'), cs(pg, '#content h2 .h2num', 'background-color'), cs(pg, '#content h2 .h2num', 'color')
        c6 = pg.evaluate(CONTRAST, [nc2, nb2])
        want = (rgb('#ffd400'), 'rgb(0, 0, 0)') if lv else (rgb('#d9b88a'), rgb('#2a170c')) if night else ('rgb(255, 255, 255)', rgb('#234a63'))
        ok('%s: banner number circle %s, number %s, contrast %.1f' % (th, want[0], want[1], c6), (nb2, nc2) == want and c6 >= 4.5, (nb2, nc2, h2b))
        # number circles in the Sources list and in an ordinary list; step lists keep red
        sb, sc = cs(pg, '#content ol.secreflist > li', 'background-color', '::before'), cs(pg, '#content ol.secreflist > li', 'color', '::before')
        c7 = pg.evaluate(CONTRAST, [sc, sb])
        want = {'light': ('#234a63', '#ffffff'), 'sepia': ('#234a63', '#ffffff'), 'dark': ('#cfe2f0', '#1f3d52'), 'night': ('#d9b88a', '#2a170c'), 'lowvision': None}[th]
        if want: ok('%s: Sources list circles %s with %s numbers, contrast %.1f' % (th, want[0], want[1], c7), (sb, sc) == (rgb(want[0]), rgb(want[1])) and c7 >= 4.5, (sb, sc))
        else: ok('lowvision: Sources list circles yellow with black numbers (fixed in D7), contrast %.1f' % c7, (sb, sc) == (rgb('#ffd400'), 'rgb(0, 0, 0)') and c7 >= 4.5, (sb, sc))
        if lv:
            stl = pg.evaluate("(()=>{const l=document.querySelector('#content ol.steps > li');return l?[getComputedStyle(l,'::before').backgroundColor,getComputedStyle(l,'::before').color]:null})()")
            ok('lowvision: step list circles (if any on the page) also carry a black number', stl is None or stl[1] == 'rgb(0, 0, 0)', stl)
        ob = pg.evaluate("(()=>{const o=[...document.querySelectorAll('#content ol:not(.steps):not(.secreflist) > li')][0];return o?getComputedStyle(o,'::before').backgroundColor:null})()")
        ok('%s: ordinary numbered lists use the same circle as Sources' % th, ob is None or ob == sb, (ob, sb))
        # tables: no striping, plain cells, a soft shadow (not in low vision, which keeps its own look)
        tb = pg.evaluate("(()=>{const t=[...document.querySelectorAll('#content table')].find(t=>t.querySelectorAll('tr td').length>=6)||document.querySelector('#content table');const r=[...t.querySelectorAll('tbody tr:not(.tipmem):not(.tipsurv):not(.tipwarn):not(.tipnurse):not(.grp)')].filter(r=>r.querySelector('td')).slice(0,4).map(r=>getComputedStyle(r.querySelector('td:not(:first-child)')||r.querySelector('td')).backgroundColor);const cards=getComputedStyle(t).display==='block';const row=[...t.querySelectorAll('tr')].find(r=>r.querySelector('td'));return [r,cards?getComputedStyle(row).boxShadow:getComputedStyle(t.closest('.tw')||t).boxShadow,getComputedStyle(t).borderTopColor,cards]})()")
        paper = pg.evaluate("(()=>{const x=document.createElement('i');x.style.color=getComputedStyle(document.documentElement).getPropertyValue('--paper');document.body.appendChild(x);const c=getComputedStyle(x).color;x.remove();return c})()")
        if not lv:
            ok('%s: table cells plain (%s), no striping' % (th, paper), len(set(tb[0])) == 1 and tb[0][0] == paper, tb)
            ok('%s: tables have a soft shadow (%s)' % (th, 'each card' if tb[3] else 'the table'), tb[1] not in ('none', ''), tb[1])
        # the menu
        pg.evaluate("()=>document.getElementById('menuBtn')?document.getElementById('menuBtn').click():document.querySelector('#bar .ib').click()"); pg.wait_for_timeout(500)
        dm = pg.evaluate("""(()=>{const g=(s)=>document.querySelector(s);const st=(e,ps)=>e?getComputedStyle(e,ps||null):null;
          const home=g('#drawer .tocgrp[data-act="home"]'),front=[...document.querySelectorAll('#drawer .tocgrp.tg')].find(e=>/front matter/i.test(e.textContent)),
          part=[...document.querySelectorAll('#drawer .tocgrp.tg')].find(e=>/^Part I(?![IVX])/.test(e.textContent)&&e.getAttribute('aria-expanded')==='false'),
          open=g('#drawer .tocgrp.tg[aria-expanded="true"]'),num=part&&part.querySelector('span:not(.tgt)'),cur=g('#drawer .tocrow.cur > a'),dh=g('#drawer .dhead'),card=st(document.documentElement).getPropertyValue('--card').trim();
          return {dr:st(g('#drawer')).backgroundColor,dhw:st(dh).borderBottomWidth,dhc:st(dh).borderBottomColor,home:[st(home).backgroundColor,st(home).color],front:[st(front).backgroundColor,st(front).color],
           part:[st(part).backgroundColor,st(part).color,st(part).textTransform,st(part).boxShadow],open:open?[st(open).backgroundColor,/front|back/i.test(open.textContent),st(open).boxShadow]:null,num:st(num).color,cur:cur?st(cur).backgroundColor:null,curRow:cur?st(cur.parentElement).backgroundColor:null,card:card}})()""")
        if lv:
            ok('lowvision: menu keeps its yellow rows', dm['part'][0] == rgb('#ffd400') and dm['home'][0] == rgb('#ffd400'), dm)
        else:
            if night:   # Night keeps its warm bands; only the lettering changes
                red, navy, redo = '#6b3220', '#4a2e20', '#52261a'
                ok('night: Home and Part bands solid %s, Front matter %s, names not in capitals' % (red, navy),
                   dm['home'][0] == rgb(red) and dm['part'][0] == rgb(red) and dm['front'][0] == rgb(navy) and dm['part'][2] == 'none' and dm['part'][1] == dm['home'][1] == dm['front'][1] == rgb('#f6e0c4'), dm)
                ok('night: the open Part is a darker shade (%s)' % redo, dm['open'] and dm['open'][0] == rgb(redo), dm['open'])
            else:       # build 6: a grouped list. Home, Front matter and the Parts are plain cards on a gray surface, no shadow, no colored edge
                cardc = pg.evaluate("(c)=>{const x=document.createElement('i');x.style.color=c;document.body.appendChild(x);const v=getComputedStyle(x).color;x.remove();return v}", dm['card'])
                ok('%s: Home, Front matter and Part rows are cards (%s) on a grouped surface (%s), no shadow, dark text, names not in capitals' % (th, cardc, dm['dr']),
                   dm['home'][0] == dm['part'][0] == dm['front'][0] == cardc and dm['dr'] != cardc and dm['part'][2] == 'none' and dm['part'][3] == 'none' and dm['part'][1] == dm['home'][1] == dm['front'][1] == INK[th], dm)
                ok('%s: the open Part is the same card with no colored edge' % th, dm['open'] and dm['open'][0] == cardc and dm['open'][2] == 'none', dm['open'])
            ok('%s: Part number in the toolbar label gray (%s)' % (th, dm['num']), dm['num'] == TAB[th], dm['num'])
            cs_ = [pg.evaluate(CONTRAST, [dm[k][1], dm[k][0]]) for k in ('home', 'front', 'part')] + [pg.evaluate(CONTRAST, [dm['num'], dm['part'][0]]), pg.evaluate(CONTRAST, [dm['part'][1], dm['open'][0]])]
            ok('%s: band text and Part number contrast %s (4.5)' % (th, ', '.join('%.1f' % x for x in cs_)), min(cs_) >= 4.5, cs_)
            ok('%s: menu divider 2 px neutral gray (%s)' % (th, dm['dhc']), dm['dhw'] == '2px' and dm['dhc'] == {'light': rgb('#b9c2ca'), 'sepia': rgb('#b9c2ca'), 'dark': rgb('#4a5056'), 'night': rgb('#4a3426')}[th], dm)
            if th == 'light':
                ok('light: menu surface warm gray (#efebe6); only the current chapter row carries the wine tint', dm['dr'] == rgb('#efebe6') and dm['curRow'] == 'rgba(140, 47, 63, 0.1)' and dm['cur'] == 'rgba(0, 0, 0, 0)', dm)
        v = axe(pg)
        ok('axe: %s, chapter page with the menu open, 390 px: 0 violations' % th, not v, v)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        go(pg, '#/s27', 600)
        v = axe(pg)
        ok('axe: %s, chapter page, 390 px: 0 violations' % th, not v, v)
        go(pg, '#/', 800)
        v = axe(pg)
        ok('axe: %s, Home, 390 px: 0 violations' % th, not v, v)
        pg.close()

    # ---------- D. light theme tints: pale blue-gray, reds kept ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2})
    go(pg, '#/s27')
    v = {k: cvar(pg, k) for k in ('--box', '--row', '--line', '--part', '--link-ul', '--tborder', '--tline', '--warn', '--tipwarn', '--hl-p')}
    ok('light: --box is pale blue-gray #e9eef3', v['--box'] == '#e9eef3', v)
    ok('light: red warning tints and the pink highlighter kept', v['--warn'] == '#fdeae6' and v['--tipwarn'] == '#fde7e3' and v['--hl-p'] == '#ffc9d8', v)
    PINK = [rgb(x) for x in ('#f7ecee', '#fbf4f5', '#f5e9eb', '#e4c0c7', '#eadfe1', '#dcb3ba', '#f3e6e8')]
    found = pg.evaluate("""(pk)=>{const out=[];for(const e of document.querySelectorAll('#content *, #bar *, #bbar *, #drawer *')){if(e.closest('.home'))continue;const s=getComputedStyle(e);
      for(const p of ['backgroundColor','borderTopColor','borderBottomColor','borderLeftColor','borderRightColor','textDecorationColor','outlineColor']){
        const w=p.startsWith('border')?s[p.replace('Color','Width')]:p==='outlineColor'?s.outlineWidth:'1px'; if(w==='0px'||(p.startsWith('border')&&s[p.replace('Color','Style')]==='none'))continue;
        if(p==='outlineColor'&&s.outlineStyle==='none')continue; if(pk.includes(s[p]))out.push(e.tagName+'.'+e.className+' '+p+' '+s[p]);}} return out.slice(0,8)}""", PINK)
    ok('light: no pink tint left on the chapter page, top bar, toolbar or menu', not found, found)
    ok('light: dotted heading underline is blue-gray', cs(pg, '#content h3:not(.secrefhead)', 'border-bottom-style') == 'dotted' and cs(pg, '#content h3:not(.secrefhead)', 'border-bottom-color') == rgb('#a9b8c6'))
    ok('light: boxes and pale buttons pale blue-gray', cs(pg, '#content .box', 'background-color') in (None, rgb('#e9eef3')) and pg.evaluate("[...document.querySelectorAll('#content .pinrow .btn.alt, #content .pinrow button')].some(b=>getComputedStyle(b).backgroundColor===%r)" % rgb('#e9eef3')))
    ok('light: table borders darker (%s) and row lines (%s)' % (v['--tborder'], v['--tline']), v['--tborder'] == '#9eafbe' and v['--tline'] == '#cdd6df')
    ok('light: boxes and cards keep a pale blue-gray edge (#c3cdd7), not the darker table line', pg.evaluate("(()=>{const e=document.querySelector('#content .box, #content .scen, .chnav button');return e?getComputedStyle(e).borderTopColor:null})()") == rgb('#c3cdd7'))
    ok('light: step lists keep red circles', True if not pg.evaluate("!!document.querySelector('#content ol.steps')") else cs(pg, '#content ol.steps > li', 'background-color', '::before') == rgb('#8c2f3f'))
    go(pg, '#/s15', 900)
    st = pg.evaluate("(()=>{const l=document.querySelector('#content ol.steps > li');return l?[getComputedStyle(l,'::before').backgroundColor,getComputedStyle(l,'::before').color]:null})()")
    ok('step lists keep red circles with white numbers (Section 15)', st == [rgb('#8c2f3f'), 'rgb(255, 255, 255)'], st)
    # i. Home cards: same computed styles with and without the PR2 block
    go(pg, '#/', 900)
    a = pg.evaluate(SNAP, HOME_SELS); n = pg.evaluate(DROP_PR2); z = pg.evaluate(SNAP, HOME_SELS)
    # build 5: the Home cards do change now (wine Continue card with white text, white tile icons on the tile's color); the rest of Home is as before
    diff = [s[0] for s, x, y in zip(HOME_SELS, a, z) if x != y]
    ok('Home in light: only the Continue card, tile icons and the app name differ from the pre-PR2 styles (build 5 new look; %d rules dropped)' % n, n > 20 and set(diff) <= {'.home .tile .tico', '.home .hero', '.home .hhead b', '.home .btn'} and sum(1 for x in a if x) >= 4, [(s, x, y) for s, x, y in zip(HOME_SELS, a, z) if x != y][:4])
    ok('Home in light: Continue card is the wine gradient with white text; tile icons white on a solid color', 'linear-gradient' in a[3].split('|')[2] and a[3].split('|')[0] == 'rgb(255, 255, 255)' and a[2].split('|')[0] == 'rgb(255, 255, 255)' and a[2].split('|')[1] not in ('rgba(0, 0, 0, 0)', 'rgb(255, 255, 255)'), (a[2], a[3]))
    pg.close()
    for th in ('sepia', 'night', 'dark'):
        pg = fresh(ctx, {'theme': th, 'uiv': 2}); go(pg, '#/s27')
        v = {k: cvar(pg, k) for k in ('--box', '--row', '--tborder', '--tline', '--line', '--link-ul')}
        want = {'sepia': {'--box': '#f1e1d6', '--row': '#f2e8d6', '--tborder': '#e4c0c7', '--tline': '#eadcc5', '--line': '#e2d4bd', '--link-ul': '#dcb3ba'},
                'night': {'--box': '#1f1511', '--row': '#110b08', '--tborder': '#4a3426', '--tline': '#2a1d15', '--line': '#3a2a20', '--link-ul': '#7a4a2c'},
                'dark': {'--box': '#2a2024', '--row': '#1f2225', '--tborder': '#565c62', '--tline': '#2c3034', '--line': '#30353a', '--link-ul': '#7d4652'}}[th]
        ok('%s: tints %s (%s)' % (th, 'unchanged' if th != 'dark' else 'unchanged except neutral gray table borders', v['--tborder']), v == want, v)
        pg.close()

    # ---------- E. low vision unchanged: every checked style equal with and without the PR2 block ----------
    for route, menu in (('#/s27', False), ('#/s27', True), ('#/', False)):
        pg = fresh(ctx, {'theme': 'lowvision', 'uiv': 2}); go(pg, route)
        if menu: pg.evaluate("()=>document.querySelector('#bar .ib').click()"); pg.wait_for_timeout(500)
        a = pg.evaluate(SNAP, LV_SELS + HOME_SELS); n = pg.evaluate(DROP_PR2); z = pg.evaluate(SNAP, LV_SELS + HOME_SELS)
        ok('lowvision %s%s: unchanged (%d of %d elements compared)' % (route, ' with the menu open' if menu else '', sum(1 for x in a if x), len(a)), n > 20 and a == z, [(s, x, y) for s, x, y in zip(LV_SELS + HOME_SELS, a, z) if x != y][:2])
        pg.close()

    # ---------- F. Auto theme on a dark device; desktop sidebar; print ----------
    dctx = b.new_context(has_touch=True, color_scheme='dark')
    pg = fresh(dctx, {'theme': 'auto', 'uiv': 2}); go(pg, '#/s27')
    bar = cs(pg, '#bar', 'background-color'); sb = cs(pg, '#content ol.secreflist > li', 'background-color', '::before'); sc = cs(pg, '#content ol.secreflist > li', 'color', '::before')
    on = pg.evaluate("(()=>{const s=getComputedStyle(document.querySelector('#bbar button.on'));return [s.color,s.backgroundColor]})()")
    ok('auto on a dark device: dark page-color bar, pale blue circles, pink marked item on the bar, neutral table borders',
       bar == MAT['dark'] and (sb, sc) == (rgb('#cfe2f0'), rgb('#1f3d52')) and on == [ACC['dark'], 'rgba(0, 0, 0, 0)'] and cvar(pg, '--tborder') == '#565c62', (bar, sb, sc, on))
    c = [pg.evaluate(CONTRAST, [sc, sb]), pg.evaluate(CONTRAST, [on[0], bar]), pg.evaluate(CONTRAST, [cs(pg, '#bartitle', 'color'), bar])]
    ok('auto on a dark device: contrast %s (4.5)' % ', '.join('%.1f' % x for x in c), min(c) >= 4.5, c)
    v = axe(pg)
    ok('axe: auto on a dark device, chapter page: 0 violations', not v, v)
    pg.close(); dctx.close()
    lctx = b.new_context(color_scheme='light')
    pg = fresh(lctx, {'theme': 'light', 'uiv': 2}, 1280, 900); go(pg, '#/s27')
    d = pg.evaluate("(()=>{const s=getComputedStyle(document.getElementById('drawer'));return [s.borderRightWidth,s.borderRightColor,s.backgroundColor]})()")
    ok('desktop 1280 px: sidebar warm gray (#efebe6) with a 2 px neutral gray edge', d == ['2px', rgb('#b9c2ca'), rgb('#efebe6')], d)
    sh = pg.evaluate("(()=>{const w=document.querySelector('#content .tw');const t=w.querySelector('table');return [getComputedStyle(w).boxShadow,getComputedStyle(t).display,getComputedStyle(w).borderTopColor]})()")
    ok('desktop 1280 px: a table (not cards) has the soft shadow and the darker border', sh[0] != 'none' and sh[1] == 'table' and sh[2] == rgb('#9eafbe'), sh)
    v = axe(pg)
    ok('axe: light, 1280 px chapter page with the sidebar: 0 violations', not v, v)
    pg.emulate_media(media='print')
    ok('print: tables print without a shadow', cs(pg, '#content .tw', 'box-shadow') == 'none')
    pg.close(); lctx.close()
    b.close()

ok('no page errors', not errs, errs[:3])
npass = sum(1 for _, c in res if c)
print('PR2: %d of %d passed' % (npass, len(res)))
print('PASS' if npass == len(res) else 'FAIL')
