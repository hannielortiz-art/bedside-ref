#!/usr/bin/env python3
"""Build 7 (Dec 16, 2026): Quick mode removed. Every section always shows its full text: no Quick | Deep switch,
no Show text / Hide text buttons, no Reading depth row in Settings, no help text about them.
Applies to the app-src files of build 2026-12-16.0423.   usage: python3 apply_b7.py <app-src dir>
Every edit asserts its exact count; nothing is written unless all pass."""
import sys, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from b7_edits import SHELL
src = sys.argv[1]
P = lambda f: os.path.join(src, f)
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
rd = lambda p: open(p, encoding='utf-8', newline='').read()
BASE = {'app.js': 'a2fd1ae632307d8fa24a1e6de5eb3a5d', 'shell.html': 'd6b975489590f76c2a044a614ee1019e'}
T = {}
for f, h in BASE.items():
    T[f] = rd(P(f)); assert md5(T[f]) == h, (f, md5(T[f]), 'expected', h)
def rep(f, old, new, n=1):
    c = T[f].count(old); assert c == n, (f, c, n, old[:90]); T[f] = T[f].replace(old, new)

J = 'app.js'
# the reading depth is always Deep, whatever an older saved setting or a restored backup says
rep(J, "    document.documentElement.setAttribute('data-depth', settings.depth === 'quick' ? 'quick' : 'deep');\n",
       "    settings.depth = 'deep';   // B7: Quick mode is gone; every section shows its full text\n"
       "    document.documentElement.setAttribute('data-depth', 'deep');\n")
# no folded runs, so no Show text buttons and no Quick | Deep switch (the switch is only made for a section that has them)
rep(J, "    addReview(sec, i);\n    addQuick(sec, i);\n", "    addReview(sec, i);\n")

for old, new in SHELL: rep('shell.html', old, new)

for f in BASE:
    open(P(f), 'w', encoding='utf-8', newline='').write(T[f]); print(md5(T[f]), f)
