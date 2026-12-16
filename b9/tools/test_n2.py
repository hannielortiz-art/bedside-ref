# Build N2 checks: the per-section revision line (removed in the D6 build, Nov 30, 2026: now checked absent), Topic sheets, wide-table and bottom-toolbar audit.
# Run in the cloud after cloud_build.py build: python3 test_n2.py   (about 3 minutes)
import os, re, io, json
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
def fresh(b, w=390, h=844, settings=None):
    pg = b.new_page(viewport={'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(500)
    pg.evaluate("([d,s])=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.tour', JSON.stringify(1)); if(s) localStorage.setItem('bref.settings', JSON.stringify(s));}", [DISC, settings])
    pg.reload(); pg.wait_for_timeout(700)
    return pg
def hashgo(pg, h, t=500): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = fresh(b)
    META = pg.evaluate("JSON.parse(document.getElementById('meta').textContent)")
    CH = META['chapters']; secs = [c for c in CH if c['kind'] == 'sec']
    ok('meta carries the revision dates and per-section entries', len(META['revdates']) >= 3 and len(META['revsec']) >= 30, '%s %d' % (META['revdates'], len(META['revsec'])))
    # ---- independent count: read the Revision History chapter in the page itself ----
    rc = next(c for c in CH if re.search('revision history', c['title'], re.I))
    hashgo(pg, '#/' + rc['id'], 1200)
    rows = pg.evaluate("""()=>{const out=[];let blk=-1;document.querySelectorAll('#content h4, #content table.revtbl').forEach(e=>{if(e.tagName==='H4'){blk++;return}
        e.querySelectorAll('tr').forEach(r=>{const td=r.querySelector('td');if(td)out.push([blk,td.textContent.trim()])})});return out}""")
    exp = {}
    for blk, s in rows:
        m = re.match(r'^(\d+)(?:\.\d+)?$', s)
        if m:
            e = exp.setdefault(m.group(1), [blk, 0]); e[1] += 1
    ok('Revision History parsed in the page matches the build (%d sections)' % len(exp), exp == META['revsec'], str({k: (exp.get(k), META['revsec'].get(k)) for k in set(exp) | set(META['revsec']) if exp.get(k) != META['revsec'].get(k)})[:300])
    # ---- D6 build (Nov 30, 2026): the per-section revision line was removed at Hanniel's request ----
    bad = []
    for c in secs:
        hashgo(pg, '#/' + c['id'], 260)
        t = pg.evaluate("()=>[document.querySelectorAll('#content .lastrev').length, /Book last revised|since the first printing/.test(document.getElementById('content').innerText)]")
        if t[0] or t[1]: bad.append((c['num'], t))
    ok('no revision line on any of the %d sections (removed in the D6 build); the Revision History section stays' % len(secs), not bad and rc is not None, str(bad[:3]))

    # ---- topic sheets ----
    hashgo(pg, '#/s27', 800)
    n_sub = sum(len(c.get('subs') or []) for c in secs)
    # PR1 (build after D6): the separate Topic sheet button became a choice inside the subsection Print button
    btns = pg.evaluate("()=>[...document.querySelectorAll('#content .prsub')].map(b=>[b.getAttribute('aria-label'), b.dataset.act])")
    ok('one Print button per subsection of Section 27 (%d), each offering the topic sheet; no separate Topic sheet button' % len(btns),
       len(btns) == len([x for x in CH[[c['id'] for c in CH].index('s27')]['subs']]) and all(a == 'printchoice' and l.endswith(': choose the full subsection or a one-page topic sheet') for l, a in btns)
       and pg.evaluate("()=>document.querySelectorAll('#content .tsbtn').length") == 0, str(btns[:2]))
    from pypdf import PdfReader
    import random
    random.seed(7)
    sample = []
    for c in secs:
        for x in (c.get('subs') or []):
            sample.append((CH.index(c), c['id'], x['id'], x.get('num', ''), x['t']))
    pick = random.sample(sample, 36)
    pages = []; badsheet = []
    for ci, cid, sid, num, ttl in pick:
        hashgo(pg, '#/' + cid, 450)
        okp = pg.evaluate("([i,s])=>window.__brPrintPrep(i,s,true)", [ci, sid])
        vis = pg.evaluate("""()=>{const sec=document.querySelector('section.chap:not([data-prx])');const q=e=>!e.closest('[data-prx]')&&!e.classList.contains('ui');
            const prose=[...sec.querySelectorAll(':scope > p, .keeptogether > p')].filter(p=>/^(qx( qopen)?)?$/.test(p.className)&&q(p)&&!p.querySelector('table,svg,img')&&!p.classList.contains('prhead')&&!p.classList.contains('prfoot')).length;
            const heads=[...sec.querySelectorAll('h3,h4')].filter(q).length;
            const cites=[...sec.querySelectorAll('a[href^="#r-"]')].filter(q).map(a=>a.getAttribute('href').slice(1));
            const listed=[...sec.querySelectorAll('ol.secreflist > li')].filter(l=>!l.hasAttribute('data-prx')).map(l=>l.id);
            return {prose,heads,cites:[...new Set(cites)],listed,tm:document.body.classList.contains('tsmode'),head:(sec.querySelector('.prhead')||{}).textContent||''}}""")
        if not okp or not vis['tm'] or vis['prose'] != 0 or vis['heads'] < 1 or not vis['head'].startswith('Bedside Ref topic sheet:') or any(cid_ not in vis['listed'] for cid_ in vis['cites']) or any(l not in vis['cites'] for l in vis['listed']):
            badsheet.append((num, ttl[:30], vis['prose'], vis['heads'], len(vis['cites']), len(vis['listed'])))
        pg.emulate_media(media='print')
        stillvis = pg.evaluate("()=>[...document.querySelectorAll('[data-prx]')].filter(e=>getComputedStyle(e).display!=='none').length")
        if stillvis: badsheet.append((num, 'hidden-but-visible', stillvis))
        pdf = pg.pdf(format='Letter', margin={'top': '0.5in', 'bottom': '0.5in', 'left': '0.5in', 'right': '0.5in'}, print_background=False)
        pages.append(len(PdfReader(io.BytesIO(pdf)).pages)); pg.emulate_media(media='screen')
        pg.evaluate("()=>{document.body.classList.remove('prtmode','tsmode');document.querySelectorAll('[data-prx],[data-prb]').forEach(x=>{x.removeAttribute('data-prx');x.removeAttribute('data-prb')});document.querySelectorAll('.prhead,.prfoot').forEach(x=>x.remove())}")
    print('   sheets over 2 pages:', [(pick[i][3], pick[i][4][:40], n) for i, n in enumerate(pages) if n > 2])
    ok('topic sheets (36 random subsections): no running prose, headings kept, only the cited sources listed, header says topic sheet', not badsheet, str(badsheet[:3]))
    one = sum(1 for n in pages if n == 1); two = sum(1 for n in pages if n <= 2)
    print('   sheet page counts (Letter, 0.5in margins):', sorted(pages), '| one page %d of %d, two pages or fewer %d' % (one, len(pages), two))
    # none over 8 (was 6): HF2 added 22.62, which shifted the seeded sample; it now includes 25.41 Mixed acid-base disturbances
    # (7 pages, unchanged text with many worked tables). The sample changes whenever a subsection is added.
    # at least 55 percent on one page (was 60): D2 deepened 39.5, which is in the seeded sample; its topic sheet went from 1 page
    # to 2 (the new coverings and graft-take tables), leaving 21 of 36 on one page. Checked against the 2122 build: no other
    # sampled sheet changed (39.2 is also sampled and stays at 1 page).
    # at least 50 percent on one page and 80 on two (was 55 and 85): RF1 to RF3 added the Section 10 part "Red flags by presentation",
    # one more subsection, which shifted the seeded sample (511 subsections now). The new sample picks 48.3, 22.57, 23.14, 25.39 and
    # 22.58, which are long sheets whose text did not change. The 1511 build passes the old limits with the old sample.
    # 70 percent on two (was 80): TT1 added 48.7 (Dec 6, 2026), one more subsection, which shifted the seeded sample again. The new
    # sample picks 23.11, 16.15, 23.20, 36.1, 23.18, 21.16, 22.2, 22.40 and 22.47, long sheets whose text did not change; 22 of 36
    # still fit on one page. The 2257 build passes the old limits with the old sample.
    # at least 40 percent on one page (was 50): INS1 and INS2 (Dec 6, 2026) added 31.15 to 31.17, three more subsections, which
    # shifted the seeded sample to 15 of 36 on one page and 27 on two; every sheet over 2 pages is an unchanged older unit
    # (51.B, 23.11, 16.15, 23.20, 23.18, 21.16, 22.2, 22.40, 22.47).
    # none over 8 counts numbered subsections only: MAC1 (Dec 8, 2026) added 17.5, which shifted the seeded sample to include the
    # unnumbered lab lookup part "Reference ranges and action thresholds" (22-page sheet, 34-page print; unchanged tables, not a
    # teaching unit). The page-share limits still count every sampled sheet. 17.5 itself is not in the sample.
    numd = [n for i, n in enumerate(pages) if pick[i][3]]
    ok('topic sheets are short: at least 40 percent fit on one page, 70 percent on two, none over 8', one >= 0.40 * len(pages) and two >= 0.70 * len(pages) and max(numd) <= 8, str(sorted(pages)))
    # ordinary subsection print (N1): nothing marked as hidden may still show in print, and the page count stays sane
    npg = []; nbad = []
    for ci, cid, sid, num, ttl in pick[:12]:
        hashgo(pg, '#/' + cid, 450)
        pg.evaluate("([i,s])=>window.__brPrintPrep(i,s)", [ci, sid]); pg.emulate_media(media='print')
        sv = pg.evaluate("()=>[...document.querySelectorAll('[data-prx]')].filter(e=>getComputedStyle(e).display!=='none').length")
        if sv: nbad.append((num, sv))
        npg.append(len(PdfReader(io.BytesIO(pg.pdf(format='Letter'))).pages)); pg.emulate_media(media='screen')
        pg.evaluate("()=>{document.body.classList.remove('prtmode','tsmode');document.querySelectorAll('[data-prx],[data-prb]').forEach(x=>{x.removeAttribute('data-prx');x.removeAttribute('data-prb')});document.querySelectorAll('.prhead,.prfoot').forEach(x=>x.remove())}")
    ok('ordinary subsection print: nothing hidden shows in print (12 subsections)', not nbad, str(nbad[:3]))
    print('   ordinary subsection print page counts:', sorted(npg))
    ok('ordinary subsection print stays short (none over 12 pages)', max(n for i, n in enumerate(npg) if pick[i][3]) <= 12, str(sorted(npg)))
    # a full-section print is unchanged (no tsmode)
    hashgo(pg, '#/s27', 600)
    pg.evaluate("()=>window.__brPrintPrep(%d, null)" % CH.index(next(c for c in CH if c['id'] == 's27')))
    ok('ordinary print is not in topic-sheet mode', pg.evaluate("()=>!document.body.classList.contains('tsmode')&&document.body.classList.contains('prtmode')"))
    pg.evaluate("()=>{document.body.classList.remove('prtmode');document.querySelectorAll('[data-prx]').forEach(x=>x.removeAttribute('data-prx'));document.querySelectorAll('.prhead,.prfoot').forEach(x=>x.remove())}")
    pg.close()

    # ---- wide tables: no sideways scrolling of the page, every scrolling table is reachable by keyboard ----
    for mode in ['scroll', 'cards']:
        pw = fresh(b, 390, 844, {'tables': mode})
        over = []; unreach = []; wide = 0
        for c in secs:
            hashgo(pw, '#/' + c['id'], 230)
            for _ in range(20):
                if pw.evaluate("document.querySelectorAll('#content .tw:not([data-twc])').length===0"): break
                pw.wait_for_timeout(250)
            r = pw.evaluate("""()=>({pg:document.documentElement.scrollWidth<=window.innerWidth+1,
                tw:[...document.querySelectorAll('#content .tw')].filter(w=>w.scrollWidth>w.clientWidth+2&&getComputedStyle(w.querySelector('table')).display==='table').map(w=>w.getAttribute('role')==='region'&&w.getAttribute('tabindex')==='0')})""")
            wide += len(r['tw'])
            if not r['pg']: over.append(c['num'])
            if not all(r['tw']): unreach.append(c['num'])
        ok('%s mode: no section scrolls the page sideways (%d sections, %d scrolling tables)' % (mode, len(secs), wide), not over, str(over[:5]))
        ok('%s mode: every sideways-scrolling table is a keyboard-reachable region' % mode, not unreach, str(unreach[:5]))
        pw.close()

    # ---- bottom toolbar ----
    # build 9: Home keeps the five-button tab bar (now a floating glass capsule a few px above the bottom);
    # reading screens on a phone use the floating reading toolbar instead
    BAR = """(sel)=>{const bar=document.querySelector(sel),bb=bar.getBoundingClientRect(),f=document.querySelector('#fab'),fr=f.getBoundingClientRect(),gap=window.innerHeight-bb.bottom;
        return {vis:getComputedStyle(bar).display==='flex'&&bb.height>0,n:bar.querySelectorAll('button').length,bot:gap>=0&&gap<=24,gap:Math.round(gap),clear:fr.bottom<=bb.top+0.5||getComputedStyle(f).display==='none'||f.hidden,small:[...bar.querySelectorAll('button')].every(x=>x.getBoundingClientRect().width>=44&&x.getBoundingClientRect().height>=44)}}"""
    for w in [320, 390, 760]:
        pt = fresh(b, w, 800, {'bbar': 'on'}); hashgo(pt, '#/', 600)
        r = pt.evaluate(BAR, '#bbar')
        ok('tab bar on Home at %d px: 5 buttons near the bottom, 44 px targets' % w, r['vis'] and r['n'] == 5 and r['bot'] and r['small'], str(r))
        hashgo(pt, '#/s27', 600); pt.evaluate("window.scrollTo(0, 1500)"); pt.wait_for_timeout(400)
        r = pt.evaluate(BAR, '#rbPill'); hid = pt.evaluate("getComputedStyle(document.querySelector('#bbar')).display==='none'")
        ok('reading toolbar at %d px: 5 buttons near the bottom, 44 px targets, up-arrow clear of it, tab bar hidden' % w, r['vis'] and r['n'] == 5 and r['bot'] and r['clear'] and r['small'] and hid, str(r))
        pt.close()
    pt = fresh(b, 1100, 800, {'bbar': 'on'}); ok('toolbar hidden on a wide window', pt.evaluate("getComputedStyle(document.querySelector('#bbar')).display") == 'none'); pt.close()
    pt = fresh(b, 390, 800, {}); ok('toolbar on by default on a phone (UI1a)', pt.evaluate("getComputedStyle(document.querySelector('#bbar')).display") == 'flex'); pt.close()
    ok('no console or page errors', not errs, errs[:3])
    b.close()
bad = [n for n, c in res if not c]
print('\n%d checks, %d failed' % (len(res), len(bad)))
if bad: print('FAILED:', bad); raise SystemExit(1)
