# IC (Nov 28, 2026): the icon swap. 34 new line icons drawn by Hanniel in an icon app from
# "Bedside Ref icon instructions" (24 x 24, stroke only, currentColor, round caps and joins), plus Claude's small tweak of
# the Infusions tile (bag with markings inside, a short tube and a drip). Checks the source, the built app, every
# Home tile and bar icon in five themes at 390 px and 1280 px, contrast of the tile icon on its chip, and axe.
# Run in the cloud after cloud_build.py build: python3 test_ic.py
import os, re, subprocess
from playwright.sync_api import sync_playwright
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
SRC = '/root/fg/src'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
JS = open(SRC + '/app-src/app.js', encoding='utf-8').read()
SH = open(SRC + '/app-src/shell.html', encoding='utf-8').read()
WN = open(SRC + '/app-src/whatsnew.py', encoding='utf-8').read()
IX = open(APP + '/index.html', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)

# New icon bodies (whitespace removed), as they appear in the app source
NEW = {
 'tile-quick-lookup': '<circle cx="11" cy="11" r="8"/><line x1="16.66" y1="16.66" x2="21" y2="21"/><line x1="8.2" y1="9" x2="13.8" y2="9"/><line x1="8.2" y1="13" x2="11.8" y2="13"/>',
 'tile-calculators': '<rect x="4" y="2.2" width="16" height="19.6" rx="2.5"/><rect x="8" y="6.2" width="8" height="4" rx="1"/><path d="M8 14.2h.01M12 14.2h.01M16 14.2h.01"/><path d="M8 18h.01M12 18h.01M16 18h.01"/>',
 'tile-labs': '<line x1="8.5" y1="3" x2="15.5" y2="3"/><path d="M10 3v5.2a2 2 0 0 1-.27 1L4.83 17.7A2.2 2.2 0 0 0 6.73 21h10.54a2.2 2.2 0 0 0 1.9-3.3L14.27 9.2a2 2 0 0 1-.27-1V3"/><path d="M6.2 15.5c2-.8 3.9-.8 5.8 0s3.8.8 5.8 0"/>',
 'tile-infusions': '<path d="M12 2v2.2H8.2a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h7.6a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H12"/><path d="M13 7.5h2M13 10.5h2"/><path d="M12 14.2v1.6"/><path d="M12 16.8c-1.4 1.6-2 2.5-2 3.2a2 2 0 0 0 4 0c0-.7-.6-1.6-2-3.2z"/>',
 'tile-review': '<path d="M21 12a9 9 0 1 1-2.64-6.36"/><polyline points="18.36 2.2 18.36 5.64 14.92 5.64"/><polyline points="8.5 12.2 11 14.7 15.2 10.5"/>',
 'tile-quiz': '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 0 1 5 0c0 1.7-2.5 2-2.5 3.7"/><path d="M12 16.8h.01"/>',
 'tile-scenarios': '<path d="M20.5 14.5A2.5 2.5 0 0 1 18 17H8l-4.5 3.5V6.5A2.5 2.5 0 0 1 6 4h12a2.5 2.5 0 0 1 2.5 2.5Z"/><line x1="8" y1="8.5" x2="16" y2="8.5"/><line x1="8" y1="12.5" x2="13.5" y2="12.5"/>',
 'tile-my-unit': '<path d="M5 21.2V4.5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16.7"/><line x1="3" y1="21.2" x2="21" y2="21.2"/><path d="M9.5 21.2V16a1.2 1.2 0 0 1 1.2-1.2h2.6a1.2 1.2 0 0 1 1.2 1.2v5.2"/>',
 # Dec 5, 2026: small A made taller (Hanniel: the little A was hard to make out)
 'top-settings': '<path d="M2 18.5L5.4 9.8l3.4 8.7"/><line x1="3.2" y1="15.4" x2="7.6" y2="15.4"/><path d="M11.6 18.5L16.6 4.5l5 14"/><line x1="13.1" y1="14.2" x2="20.1" y2="14.2"/>',
 'pin-star': '<path d="M12 2.8l2.53 6.12 6.6.51-5.04 4.3 1.55 6.44L12 16.7l-5.64 3.47 1.55-6.44-5.04-4.3 6.6-.51Z"/>',
}
# UI2 (Dec 4, 2026): the About and help menu rows are plain text, so the menu What's new icon ('menu-whats-new') is gone.
# Old bodies that must be gone (a sample: the wine-glass Infusions, the old tiles, the typed Aa)
OLD = {
 'old Infusions (wine glass)': '<path d="M8 3h8v5a4 4 0 0 1-8 0z"/><path d="M12 12v5M10 21h4M12 17v4"/>',
 'old Quick lookup': '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5"/><path d="M8 9h5M8 12h3.5"/>',
 'old My unit': '<path d="M4 20V8l8-5 8 5v12"/><path d="M9 20v-6h6v6"/>',
 'old search': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
 'old star': '<path d="M12 3.2l2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 17l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z"/>',
 'old menu lines': '<path d="M4 6h16M4 12h16M4 18h16"/>',
 'old small A (before Dec 5)': '<path d="M2.4 18.5L5 11l2.6 7.5"/>',
}

# ---------- A. source and built app ----------
ok("What's new: November 28, 2026, second update (icons)", "'date': 'November 28, 2026, second update'" in WN and 'New icons across the app' in WN)
for n, b in NEW.items():
    ok('source has new ' + n, b in JS or b in SH)
    ok('built app has new ' + n, b in IX)
for n, b in OLD.items():
    ok(n + ' gone from source and build', b not in JS and b not in SH and b not in IX)
setb = re.search(r'<button class="ib" id="setBtn"[^>]*>(<svg.*?</svg>)', IX, re.S).group(1)
ok('Aa button is drawn, not typed text', '<text' not in setb and 'stroke="currentColor"' in setb and 'stroke-width="2.2"' in setb, setb[:140])
tags = re.findall(r'<svg[^>]*viewBox="0 0 24 24"[^>]*>', JS + SH)
stroked = [t for t in tags if 'stroke="currentColor"' in t]
ok('every stroked 24 x 24 icon has round joins (%d)' % len(stroked), stroked and all('stroke-linejoin="round"' in t for t in stroked),
   [t for t in stroked if 'stroke-linejoin' not in t][:2])
ok('no fill on new icon shapes', not re.search(r'<(path|circle|rect|line|polyline)[^>]*\sfill="(?!none)', ''.join(NEW.values())))
ok('Quick lookup and Review reuse the tile icons in the menu', IX.count(NEW['tile-quick-lookup']) == 2 and IX.count(NEW['tile-review']) == 2)

TH = ['light', 'sepia', 'dark', 'night', 'lowvision']
CONTRAST = """([a,b])=>{const p=(c)=>{const x=document.createElement('i');x.style.color=c;document.body.appendChild(x);const m=getComputedStyle(x).color.match(/[\\d.]+/g).map(Number);x.remove();return m;};
 const L=(c)=>{const v=p(c).slice(0,3).map(n=>{n/=255;return n<=0.03928?n/12.92:Math.pow((n+0.055)/1.055,2.4)});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]};
 const l1=L(a),l2=L(b);return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);}"""
RUN = "async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length)}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
def fresh(ctx, settings, w=390, h=844):
    pg = ctx.new_page(); pg.set_viewport_size({'width': w, 'height': h})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("([s,d])=>{localStorage.clear(); localStorage.setItem('bref.settings', JSON.stringify(s)); localStorage.setItem('bref.disclaimer', JSON.stringify(d)); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); localStorage.setItem('bref.tour', JSON.stringify('done'));}", [settings, DISC])
    pg.reload(); pg.wait_for_timeout(900)
    return pg
# drawn size of an icon's shapes (getBBox in icon units) and its rendered box
BOX = """(sel)=>[...document.querySelectorAll(sel)].filter(s=>s.getClientRects().length).map(s=>{const b=s.getBBox(),r=s.getBoundingClientRect();
  return {w:+b.width.toFixed(1),h:+b.height.toFixed(1),x:+b.x.toFixed(1),y:+b.y.toFixed(1),pw:Math.round(r.width),ph:Math.round(r.height)}})"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context()
    # ---------- B. Home tiles, top bar and toolbar in five themes (phone) ----------
    for th in TH:
        pg = fresh(ctx, {'theme': th, 'uiv': 2})
        t = pg.evaluate(BOX, '.tile .tico')
        ok('%s: 8 tile icons drawn at 24 px (36 px chip with 6 px padding), inside the 24 x 24 box' % th,
           len(t) == 8 and all(x['pw'] == 36 and x['ph'] == 36 and x['w'] > 8 and x['h'] > 8 and x['x'] >= 1 and x['y'] >= 1 and x['x'] + x['w'] <= 23 and x['y'] + x['h'] <= 23 for x in t), t[:2])
        cc = pg.evaluate("""()=>[...document.querySelectorAll('.tile .tico')].map(s=>{const c=getComputedStyle(s);return [c.color,c.backgroundColor]})""")
        cr = [round(pg.evaluate(CONTRAST, c), 2) for c in cc]
        ok('%s: tile icon on its chip at least 3:1 (WCAG non-text)' % th, cr and min(cr) >= 3, min(cr) if cr else cr)
        bar = pg.evaluate(BOX, '#bar .ib svg, #bbar svg')
        ok('%s: top bar and toolbar icons drawn (%d)' % (th, len(bar)), len(bar) >= 8 and all(x['w'] > 4 and x['h'] > 4 for x in bar), bar[:2])
        inf = pg.evaluate("""()=>{const s=document.querySelector('.tile[data-v="inf"] .tico');return s?s.innerHTML:''}""")
        ok('%s: Infusions tile is the IV bag with a drip' % th, 'M12 16.8c-1.4' in inf and 'M8 3h8v5' not in inf)
        v = axe(pg); ok('%s: Home axe clean' % th, not v, v)
        pg.click('#menuBtn'); pg.wait_for_timeout(400)
        m = pg.evaluate(BOX, '#drawer svg')
        ok('%s: menu icons drawn (%d)' % (th, len(m)), len(m) >= 15 and all(x['w'] > 4 for x in m))
        v = axe(pg); ok('%s: menu open axe clean' % th, not v, v)
        pg.close()
    # ---------- C. desktop: settings button, pins star filled and empty, recently viewed ----------
    pg = fresh(ctx, {'theme': 'light', 'uiv': 2, 'bbar': 'off'}, 1280, 900)
    s = pg.evaluate(BOX, '#setBtn svg')
    ok('desktop: drawn Aa button visible', s and s[0]['w'] > 15 and s[0]['h'] > 8, s)
    pg.click('#setBtn'); pg.wait_for_timeout(300)
    ok('desktop: Aa still opens Reading settings', pg.is_visible('#settings'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("h=>{location.hash=h}", '#/s34'); pg.wait_for_timeout(1200)
    STAR = """()=>{const p=[...document.querySelectorAll('#content svg path')].find(p=>(p.getAttribute('d')||'').startsWith('M12 2.8l2.53'));return p?p.closest('svg').getAttribute('fill'):null}"""
    st0 = pg.evaluate(STAR)
    ok('desktop: chapter pin button uses the new star outline, empty when not pinned', st0 == 'none', st0)
    pg.click('#content .pinsec'); pg.wait_for_timeout(400)
    st1 = pg.evaluate(STAR)
    ok('desktop: pinned star fills (one closed path)', st1 == 'currentColor', st1)
    pg.close()
    b.close()
ok('no page errors', not errs, errs[:3])
print('%d of %d passed' % (sum(1 for _, c in res if c), len(res)))
if not all(c for _, c in res): raise SystemExit(1)
