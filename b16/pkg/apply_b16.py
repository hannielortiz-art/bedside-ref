#!/usr/bin/env python3
"""Build 16 (white cards on the gray page): apply to the build 15 web app source (2026-12-21.1825).
Usage: python3 apply_b16.py <app-src folder>"""
import hashlib, os, sys
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
md5 = lambda b: hashlib.md5(b).hexdigest()
EXPECT = {'app.css': '6d398fa2ab6e0d0df6b5436dc8038296'}
for f, h in EXPECT.items():
    got = md5(open(os.path.join(SRC, f), 'rb').read()); assert got == h, f'{f} is {got}, expected the 1825 file {h}'
p = os.path.join(SRC, 'app.css'); b = open(p, 'rb').read()
if not b.endswith(b'\n'): b += b'\n'
open(p, 'wb').write(b + open(os.path.join(HERE, 'cards.css'), 'rb').read())
for f in ('app.css',): print(f, md5(open(os.path.join(SRC, f), 'rb').read()))
