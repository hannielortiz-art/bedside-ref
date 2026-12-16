#!/usr/bin/env python3
"""Build 8 (Dec 16, 2026): Text size sheet (slider + live preview), Search history panel with a back arrow, and
Atkinson Hyperlegible for the whole app. Applies to the app-src files of build 2026-12-16.0554.
usage: python3 apply_b8.py <app-src dir>      Every edit asserts its exact count; nothing is written unless all pass."""
import sys, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import b8_edits as E
src = sys.argv[1]
P = lambda f: os.path.join(src, f)
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
rd = lambda p: open(p, encoding='utf-8', newline='').read()
BASE = {'app.js': 'efe80df0917a2a8566e86a632d90d201', 'shell.html': '20fac7d4687e4cf0f47243e83b73cae4', 'app.css': '58cc4016d3f9fbda6f035453349af6aa'}
T = {}
for f, h in BASE.items():
    T[f] = rd(P(f)); assert md5(T[f]) == h, (f, md5(T[f]), 'expected', h)
def rep(f, old, new, n=1):
    c = T[f].count(old); assert c == n, (f, c, n, old[:90]); T[f] = T[f].replace(old, new)
for old, new in E.SHELL: rep('shell.html', old, new)
for old, new in E.JS: rep('app.js', old, new)
for old, new, n in E.CSS_SUBS: rep('app.css', old, new, n)
assert 'Fredoka' not in T['app.css'], 'Fredoka left in app.css'
T['app.css'] = T['app.css'].rstrip('\n') + '\n' + E.B8_CSS
for f in BASE:
    open(P(f), 'w', encoding='utf-8', newline='').write(T[f]); print(md5(T[f]), f)
