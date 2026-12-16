#!/usr/bin/env python3
"""Build 6 (Dec 16, 2026): Contents as a grouped list, one icon per chapter group, centered hero icon.
Applies to the app-src files of build 2026-12-16.0155.   usage: python3 apply_b6.py <app-src dir>
Every edit asserts its exact count; nothing is written unless all pass."""
import sys, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
P = lambda f: os.path.join(src, f)
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
rd = lambda p: open(p, encoding='utf-8', newline='').read()
BASE = {'app.js': '28b792c4c7eaf7495eb733173237a5c3', 'app.css': '6c827d05ac6d57ca04b27e912c51a14f', 'shell.html': '237cd641a68248c0efd6ded0aaf29761'}
T = {}
for f, h in BASE.items():
    T[f] = rd(P(f)); assert md5(T[f]) == h, (f, md5(T[f]), 'expected', h)
def rep(f, old, new, n=1):
    c = T[f].count(old); assert c == n, (f, c, n, old[:90]); T[f] = T[f].replace(old, new)

# ---------- app.css: append the build 6 rules ----------
css = rd(os.path.join(HERE, 'b6.css'))
assert T['app.css'].endswith('\n') and css.startswith('\n/* ===== B6')
T['app.css'] += css

# ---------- app.js: one icon per chapter group (Tabler Icons, MIT), same line weight ----------
J = 'app.js'
blk = rd(os.path.join(HERE, 'icons_block.js'))
a = T[J].index("  const ICON = {\n    cardio:"); b = T[J].index("  const NUM = {}; CH.forEach")
assert T[J].count("  const ICON = {\n    cardio:") == 1 and a < b
T[J] = T[J][:a] + blk + T[J][b:]
rep(J, 'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">\' + d + \'</svg>\';',
       'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">\' + d + \'</svg>\';')
rep(J, "if (s && s !== 'practice' && /^\\s*\\d/", "if (s && !GEN[s] && /^\\s*\\d/")

# chapter banner color for the new icon keys: laboratory = blood, burns and bones = trauma, every other new key = the neutral one
rep(J, "sec.style.setProperty('--nl-ban', BAN[s]); sec.classList.add('nl-ban');",
       "sec.style.setProperty('--nl-ban', BAN[s] || BAN[s === 'lab' ? 'blood' : (s === 'burn' || s === 'ortho') ? 'trauma' : 'practice']); sec.classList.add('nl-ban');")

# ---------- shell.html: credit for the icon set ----------
rep('shell.html', "under the SIL Open Font License, and TeX Gyre Pagella, under the GUST Font License.",
    "under the SIL Open Font License, and TeX Gyre Pagella, under the GUST Font License. Chapter icons: Tabler Icons, copyright © 2020-2026 Paweł Kuna, under the MIT License.")

for f in BASE:
    open(P(f), 'w', encoding='utf-8', newline='').write(T[f]); print(md5(T[f]), f)
