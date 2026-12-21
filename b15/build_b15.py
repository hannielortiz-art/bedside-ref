#!/usr/bin/env python3
"""Build 15 (ECG figures) from the live build 14 page (2026-12-21.1621).  usage: build_b15.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR
OLD_SRC/NEW_SRC = app-src before and after (whatsnew.py from add_news.py; app.js from edits_ecg.py ... appjs, checked against the page here)."""
import sys, os, json, hashlib, subprocess
ver, live, OLD, NEW, out = sys.argv[1:6]; HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: open(p, encoding='utf-8', newline='').read()
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), n, a[:80]); return s.replace(a, b)
idx, sw = rd(live + '/index.html'), rd(live + '/sw.js')
assert md5(idx) == 'd6dc4599580049a1655c96caeb0ec22e' and md5(sw) == '89236ee161302c8796adc91eb42b6976', 'live is not build 14 (1621)'
assert idx.count(rd(OLD + '/app.js')) == 1
os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, '-B', HERE + '/edits_ecg.py', live + '/index.html', out + '/index.html', 'index'], check=True)
subprocess.run([sys.executable, '-B', HERE + '/edits_ecg.py', OLD + '/app.js', NEW + '/app.js', 'appjs'], check=True)
idx = rd(out + '/index.html'); assert idx.count(rd(NEW + '/app.js')) == 1, 'app.js in the page differs from app-src/app.js'
idx = rep(idx, '2026-12-21.1621', ver, 3)
sys.path.insert(0, NEW); import whatsnew
e = whatsnew.NEWS[0]; assert e['since'] == '2026-12-21.1621' and e['since'] <= ver
ej = json.dumps({'date': e['date'], 'since': e['since'], 'items': list(e['items'])}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
idx = rep(idx, '"news":[{"date":"December 21, 2026","since":"2026-12-21.1505"', '"news":[' + ej + ',{"date":"December 21, 2026","since":"2026-12-21.1505"')
sw = rep(sw, "const VERSION = '2026-12-21.1621';", "const VERSION = '%s';" % ver)
for n, s in (('index.html', idx), ('sw.js', sw)):
    open(os.path.join(out, n), 'w', encoding='utf-8', newline='').write(s); print(md5(s), n)
