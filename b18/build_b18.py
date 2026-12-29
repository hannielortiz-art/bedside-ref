#!/usr/bin/env python3
"""Rebuild the General page for build 18 (ICU bolus doses: edits_bd.py) from the live build 17 page (2026-12-29.1609).
usage: build_b18.py VERSION LIVE_DIR NEW_SRC OUT_DIR   (NEW_SRC holds whatsnew.py after add_news.py)"""
import sys, os, json, hashlib, subprocess
ver, live, NEW, out = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: open(p, encoding='utf-8', newline='').read()
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
idx, sw = rd(os.path.join(live, 'index.html')), rd(os.path.join(live, 'sw.js'))
assert md5(idx) == '1f4ceb8f8a47ca23884d3b066c36f0c8' and md5(sw) == 'b7a16a2759de532916d99241e790cd23', 'live is not build 17 (1609)'
os.makedirs(out, exist_ok=True); tmp = os.path.join(out, 'index.html')
subprocess.run([sys.executable, os.path.join(HERE, 'edits_bd.py'), os.path.join(live, 'index.html'), tmp, 'index'], check=True); idx = rd(tmp)
def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), n, a[:80]); return s.replace(a, b)
idx = rep(idx, '2026-12-29.1609', ver, 3)
sys.path.insert(0, NEW); import whatsnew
e = whatsnew.NEWS[0]; assert e['since'] == '2026-12-29.1609'
ej = json.dumps({'date': e['date'], 'since': e['since'], 'items': list(e['items'])}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
idx = rep(idx, '"news":[{"date":"December 29, 2026"', '"news":[' + ej + ',{"date":"December 29, 2026"')
idx = rep(idx, 'const total = menus.reduce((s, x) => s + x.items.length, 0);', "const total = menus.reduce((s, x) => s + x.items.filter((h) => h.id !== 'm-bolus').length, 0);   // the bolus table is not a drug")
sw = rep(sw, "const VERSION = '2026-12-29.1609';", "const VERSION = '%s';" % ver)
for n, s in (('index.html', idx), ('sw.js', sw)):
    open(os.path.join(out, n), 'w', encoding='utf-8', newline='').write(s); print(md5(s), n)
