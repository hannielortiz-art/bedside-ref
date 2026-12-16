#!/usr/bin/env python3
"""Rebuild the General page for build 9 from the live 0958 page and the app-src files before and after apply_b9 + add_news.
usage: build_b9.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR"""
import sys, os, re, json, hashlib
ver, live, OLD, NEW, out = sys.argv[1:6]
rd = lambda p: open(p, encoding='utf-8', newline='').read()
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
_BRD = "'BR Digits'"
def digits_first(t):   # same as build_app.py
    def css(m):
        v = m.group(2).strip()
        return m.group(1) + (v if v.startswith(_BRD) or (v.split() or ['inherit'])[0].rstrip(';') in ('inherit', 'initial', 'unset') else _BRD + ', ' + v)
    t = re.sub(r'(font-family\s*:\s*)([^;}"]+)', css, t)
    t = re.sub(r'(--rfont\s*:\s*)([^;}]+)', css, t)
    t = re.sub(r'(font-family=")([^"]+)', lambda m: m.group(1) + (m.group(2) if m.group(2).startswith(_BRD) else _BRD + ', ' + m.group(2)), t)
    return t
idx, sw = rd(os.path.join(live, 'index.html')), rd(os.path.join(live, 'sw.js'))
assert md5(idx) == '9070649c8d3b8e57a914df92985086fb' and md5(sw) == '9b79da29dd5c6ce87c644b68ef5dd403'
def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), n, a[:80]); return s.replace(a, b)
idx = rep(idx, rd(OLD + '/app.js'), rd(NEW + '/app.js'))
idx = rep(idx, digits_first(rd(OLD + '/app.css')), digits_first(rd(NEW + '/app.css')))
assert rd(OLD + '/shell.html') == rd(NEW + '/shell.html')
idx = rep(idx, '2026-12-16.0958', ver, 3)
sys.path.insert(0, NEW); import whatsnew
e = whatsnew.NEWS[0]; assert e['since'] == '2026-12-16.0958' and e['since'] <= ver
ej = json.dumps({'date': e['date'], 'since': e['since'], 'items': list(e['items'])}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
idx = rep(idx, '"news":[{"date":"December 16, 2026","since":"2026-12-16.0554"', '"news":[' + ej + ',{"date":"December 16, 2026","since":"2026-12-16.0554"')
sw = rep(sw, "const VERSION = '2026-12-16.0958';", "const VERSION = '%s';" % ver)
os.makedirs(out, exist_ok=True)
for n, s in (('index.html', idx), ('sw.js', sw)):
    open(os.path.join(out, n), 'w', encoding='utf-8', newline='').write(s); print(md5(s), n)
