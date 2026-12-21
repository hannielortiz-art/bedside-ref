#!/usr/bin/env python3
"""Build 14 (cool gray Light page): apply to the build 13 web app source (2026-12-21.1505).
Usage: python3 apply_b14.py <app-src folder>"""
import hashlib, os, sys
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
md5 = lambda b: hashlib.md5(b).hexdigest()
EXPECT = {'app.css': 'c07aa763c303f2177a9a8c0ee0c92eba', 'app.js': 'e78cde817e3e6b8fa80c7bf6e8a04d5b', 'shell.html': '8c62b2539924a7f3c5546d0928e54bd2'}
for f, h in EXPECT.items():
    got = md5(open(os.path.join(SRC, f), 'rb').read()); assert got == h, f'{f} is {got}, expected the 1505 file {h}'
TXT_JS = [(": th === 'sepia' ? '#f3ead9' : '#fbf7f2'));", ": th === 'sepia' ? '#f3ead9' : '#eceef2'));   // BG1: cool gray page")]
TXT_SHELL = [('<meta name="theme-color" content="#fbf7f2">', '<meta name="theme-color" content="#eceef2">')]
def edit(f, pairs):
    p = os.path.join(SRC, f); s = open(p, encoding='utf-8', newline='').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, a); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
edit('app.js', TXT_JS); edit('shell.html', TXT_SHELL)
p = os.path.join(SRC, 'app.css'); b = open(p, 'rb').read()
if not b.endswith(b'\n'): b += b'\n'
open(p, 'wb').write(b + open(os.path.join(HERE, 'bg.css'), 'rb').read())
for f in ('app.css', 'app.js', 'shell.html'): print(f, md5(open(os.path.join(SRC, f), 'rb').read()))
