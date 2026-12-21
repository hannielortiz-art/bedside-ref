#!/usr/bin/env python3
"""Rebuild the General page for build 11 (iPad) from the live build 10 page (2026-12-17.0345) and the app-src files before
and after apply_ipad + add_news.  usage: build_b11.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR"""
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
assert md5(idx) == '65e55dd4c91e92aa96c9e30bf12bf0cb' and md5(sw) == '6b8abb4e16128c6065a77f186f80333e', 'live is not build 10'
def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), n, a[:80]); return s.replace(a, b)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ipad_text import TXT_JS, TXT_SHELL
idx = rep(idx, rd(OLD + '/app.js'), rd(NEW + '/app.js'))
for a, b in TXT_SHELL: idx = rep(idx, a, b)
idx = rep(idx, digits_first(rd(OLD + '/app.css')), digits_first(rd(NEW + '/app.css')))
idx = rep(idx, '2026-12-17.0345', ver, 3)
sys.path.insert(0, NEW); import whatsnew
e = whatsnew.NEWS[0]; assert e['since'] == '2026-12-17.0345' and e['since'] <= ver
ej = json.dumps({'date': e['date'], 'since': e['since'], 'items': list(e['items'])}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
idx = rep(idx, '"news":[{"date":"December 16, 2026","since":"2026-12-16.1621"', '"news":[' + ej + ',{"date":"December 16, 2026","since":"2026-12-16.1621"')
sw = rep(sw, "const VERSION = '2026-12-17.0345';", "const VERSION = '%s';" % ver)
os.makedirs(out, exist_ok=True)
for n, s in (('index.html', idx), ('sw.js', sw)):
    open(os.path.join(out, n), 'w', encoding='utf-8', newline='').write(s); print(md5(s), n)
