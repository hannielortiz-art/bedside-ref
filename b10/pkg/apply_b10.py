#!/usr/bin/env python3
"""Build 10 (QG1 Quick Guide cards): edit app-src app.js and app.css.  usage: python3 apply_b9.py <app-src dir>
Expects the build 9 (2026-12-16.1621) app-src: app.js 50a8785f, app.css d07460ed."""
import sys, os, hashlib
d, here = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
rd = lambda p: open(p, encoding='utf-8', newline='').read()
js, css = rd(os.path.join(d, 'app.js')), rd(os.path.join(d, 'app.css'))
assert md5(js) == '50a8785ff9a8e8734290642e1f081728' and md5(css) == 'd07460ed0fc60252e338a6b27c59bf4b', 'not the build 9 app-src'
blk, qcss = rd(os.path.join(here, 'qg_block.js')), rd(os.path.join(here, 'qg.css'))
A = '  function mountSection(sec, i) {'
B = 'addStars(sec, i); syncStars(); addRead(sec, i); addJumps(sec, i);'
assert js.count(A) == 1 and js.count(B) == 1
js = js.replace(A, blk + A).replace(B, B + ' addQG(sec);')
css = css.rstrip('\n') + '\n\n' + qcss
for n, s in (('app.js', js), ('app.css', css)):
    open(os.path.join(d, n), 'w', encoding='utf-8', newline='').write(s); print(md5(s), n)
