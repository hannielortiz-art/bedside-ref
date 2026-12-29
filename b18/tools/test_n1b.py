# Build N1b checks: IV bag corners, one continuous solid outer border on tables and cards, centered close X.
# Run in the cloud after cloud_build.py build: python3 test_n1b.py
import os, re, io, subprocess
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
HTML = open(APP + '/index.html', encoding='utf-8').read()
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
THEMES = [('light', '', ''), ('sepia', '', 'sepia'), ('dark', 'dark', ''), ('night', 'dark', 'night'), ('lowvision', 'lowvision', '')]
FONTS = ['default', 'atkinson', 'dyslexic', 'serif', 'literata']
def fresh(b, w=390, h=844):
    pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(500)
    # UI1a made Cards the phone default; these frame checks are about the scroll view, so Scroll is saved as a choice (uiv 2)
    pg.evaluate("d=>{localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.tour', JSON.stringify(1)); localStorage.setItem('bref.settings', JSON.stringify({tables: 'scroll', uiv: 2}))}", DISC)
    pg.reload(); pg.wait_for_timeout(700)
    return pg
def hashgo(pg, h, t=600): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
def look(pg, font, theme, tone):
    pg.evaluate("([f,t,n])=>{const r=document.documentElement; if(f==='default') r.removeAttribute('data-font'); else r.setAttribute('data-font',f); if(!t) r.removeAttribute('data-theme'); else r.setAttribute('data-theme',t); if(n) r.setAttribute('data-tone',n); else r.removeAttribute('data-tone');}", [font, theme, tone])
    pg.wait_for_timeout(150)

# ---- IV bag ----
m = re.search(r'<symbol id="cvi6"[^>]*>(.*?)</symbol>', HTML, re.S)
ok('IV bag: the square-cornered tint rect is gone', m and 'rx="0"' not in m.group(1) and 'opacity=".55"' in m.group(1), m.group(1)[:80] if m else '')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 700, 'height': 700})
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="640" height="640" style="background:#fff">' + m.group(1) + '</svg>'
    pg.set_content('<body style="margin:0">' + svg + '</body>')
    png = pg.screenshot(clip={'x': 0, 'y': 0, 'width': 640, 'height': 640})
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert('RGB')
    def px(x, y): return im.getpixel((int(x * 10), int(y * 10)))
    # points just outside the rounded bottom corners of the bag (the old rect covered them): must be white
    outs = [px(16.4, 41.6), px(47.6, 41.6), px(16.1, 41.9), px(47.9, 41.9)]
    ok('IV bag: nothing is painted outside the rounded bottom corners', all(c == (255, 255, 255) for c in outs), str(outs))
    # the border colour runs around the whole bag: sample the middle of each straight edge and a corner arc point
    edge = [px(16, 30), px(48, 30), px(32, 41.9), px(32, 8)]
    ok('IV bag: the border is one color on every side', len(set(edge)) == 1, str(edge))
    pg.close()

    # ---- tables: one continuous outer border ----
    TAB = """()=>{const out=[];document.querySelectorAll('#content .tw').forEach(w=>{const s=getComputedStyle(w);const sides=['Top','Right','Bottom','Left'].map(k=>s['border'+k+'Width']+' '+s['border'+k+'Style']+' '+s['border'+k+'Color']);const t=w.querySelector(':scope > table');const ts=t?getComputedStyle(t):null;
      const tb=t?['Top','Right','Bottom','Left'].map(k=>ts['border'+k+'Width']).join(','):'';
      const cells=[...w.querySelectorAll('td,th')];const rad=cells.filter(c=>getComputedStyle(c).borderRadius!=='0px').length;
      const lastRow=t?[...t.rows].pop():null;const lb=lastRow?[...lastRow.cells].filter(c=>c.tagName==='TD'&&parseFloat(getComputedStyle(c).borderBottomWidth)>0).length:0;
      out.push({u:new Set(sides).size===1&&parseFloat(s.borderTopWidth)>0,tb,rad,lb,r:s.borderTopLeftRadius})});return out}"""
    pg = fresh(b)
    for h in ['#/s32', '#/x21-15', '#/s6']:
        hashgo(pg, h, 1000)
        r = pg.evaluate(TAB)
        ok('tables %s: every table wrapper has one solid border on all four sides (%d)' % (h, len(r)), r and all(x['u'] for x in r))
        ok('tables %s: the table itself has no second border' % h, all(x['tb'] == '0px,0px,0px,0px' for x in r))
        ok('tables %s: no cell has its own rounded corners' % h, all(x['rad'] == 0 for x in r), str([x for x in r if x['rad']][:2]))
        ok('tables %s: the last row has no bottom line doubling the border' % h, all(x['lb'] == 0 for x in r))
    for tn, th, tone in THEMES:
        look(pg, 'default', th, tone); hashgo(pg, '#/s32', 700); look(pg, 'default', th, tone)
        r = pg.evaluate(TAB)
        ok('tables, %s theme: one solid border on every wrapper' % tn, r and all(x['u'] for x in r))
    # card mode: each card has its own one-color border, the wrapper none
    pg.evaluate("()=>{let s=JSON.parse(localStorage.getItem('bref.settings')||'{}'); s.tables='cards'; localStorage.setItem('bref.settings', JSON.stringify(s));}"); pg.reload(); pg.wait_for_timeout(800)
    hashgo(pg, '#/s32', 1200)
    CARD = """()=>{const t=document.querySelector('#content table.cardok');if(!t)return null;const tr=t.querySelector('tr:not(.cardh)');const s=getComputedStyle(tr);const w=getComputedStyle(t.closest('.tw'));
      return {u:new Set(['Top','Right','Bottom','Left'].map(k=>s['border'+k+'Width']+s['border'+k+'Color'])).size===1&&parseFloat(s.borderTopWidth)>0,w:w.borderTopWidth}}"""
    r = pg.evaluate(CARD)
    ok('cards mode: each card row has one solid border and the wrapper adds none', r and r['u'] and r['w'] == '0px', str(r))
    pg.close()

    # ---- cards: every card-like block has the same border on all four sides ----
    SEL = ['.pearl', '.bm', '.tools .calc', '.lookup ul.lkul li', '#content .partlist li', '#content.review .rvcard', '.exbox', '#content .scen',
           '#content details.drugov', '#content .box', '#content .warn', '.res', '.pitem', '.oitem', '.chnav button', '#content .iva']
    CHK = "(sels)=>{const bad=[];let n=0;for(const q of sels){document.querySelectorAll(q).forEach(e=>{if(e.matches('td,th')||!e.offsetParent)return;n++;const s=getComputedStyle(e);const sides=['Top','Right','Bottom','Left'].map(k=>s['border'+k+'Width']+' '+s['border'+k+'Style']+' '+s['border'+k+'Color']);if(new Set(sides).size!==1||parseFloat(s.borderTopWidth)<=0)bad.push(q+' '+sides.join('|'))})}return {n,bad:bad.slice(0,4)}}"
    pg = fresh(b)
    tot = 0; allbad = {}
    pages = ['#/', '#/tools', '#/lookup', '#/review', '#/scenarios', '#/x21-15', '#/s49', '#/s32', '#/faq']
    for tn, th, tone in THEMES:
        for h in pages:
            hashgo(pg, h, 500); look(pg, 'default', th, tone)
            r = pg.evaluate(CHK, SEL); tot += r['n']
            if r['bad']: allbad['%s %s' % (tn, h)] = r['bad']
    ok('cards: %d card blocks across 9 pages x 5 themes all have one solid border on every side' % tot, tot > 150 and not allbad, str(allbad)[:400])
    # drawer (outline) items and search results
    pg.evaluate("document.querySelector('button.outbtn, #outBtn, [data-act=\"outline\"]') && document.querySelector('button.outbtn, #outBtn, [data-act=\"outline\"]').click()"); pg.wait_for_timeout(500)
    r = pg.evaluate(CHK, SEL); ok('cards: outline items checked (%d)' % r['n'], not r['bad'], str(r['bad']))
    pg.close()

    # ---- the close X is centered in its circle, in every font and theme ----
    pg = fresh(b)
    from PIL import Image as I
    worst = 0; seen = 0
    for tn, th, tone in THEMES:
        for f in FONTS:
            look(pg, f, th, tone)
            for sel in ['#outClose', '#setClose', '#tourClose', '#newsClose', '#hlDone']:
                info = pg.evaluate("s=>{const e=document.querySelector(s);if(!e)return null;const p=e.parentElement.parentElement;const hid=[];let a=p;while(a&&a!==document.body){hid.push([a,a.hidden,a.style.display]);a=a.parentElement}return true}", sel)
                if not info: continue
                # show the element wherever it lives by cloning it into a clean stage: same class, same styles
                png = pg.evaluate("""s=>{const e=document.querySelector(s);const c=e.cloneNode(true);c.id='';const st=document.createElement('div');st.id='xstage';st.style.cssText='position:fixed;left:40px;top:40px;z-index:99999;background:#fff;padding:20px';
                    st.appendChild(c);document.body.appendChild(st);const r=c.getBoundingClientRect();return [r.left,r.top,r.width,r.height]}""", sel)
                shot = pg.screenshot(clip={'x': png[0] - 4, 'y': png[1] - 4, 'width': png[2] + 8, 'height': png[3] + 8})
                pg.evaluate("document.getElementById('xstage').remove()")
                im = I.open(io.BytesIO(shot)).convert('RGB'); W, H = im.size
                bgc = im.getpixel((W // 2, 3 * 2))  # inside the circle, near the top edge (circle fill)
                # dark pixels = the cross: far from both the circle fill and the white stage
                xs = []; ys = []
                for y in range(H):
                    for x in range(W):
                        c = im.getpixel((x, y))
                        if sum(abs(c[i] - bgc[i]) for i in range(3)) > 150 and sum(abs(c[i] - 255) for i in range(3)) > 150: xs.append(x); ys.append(y)
                if not xs: continue
                cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
                d = max(abs(cx - W / 2), abs(cy - H / 2)) / 2   # css px (device scale 2)
                worst = max(worst, d); seen += 1
    ok('close X: centered within 0.5 px in %d button renders (5 themes x 5 fonts x 5 buttons), worst offset %.2f px' % (seen, worst), seen > 40 and worst <= 0.5)
    pg.close()
    ok('no page errors', not errs, errs[:3])
    b.close()
bad = [n for n, c in res if not c]
print('\n%d checks, %d failed' % (len(res), len(bad)))
if bad: print('FAILED:', bad); raise SystemExit(1)
