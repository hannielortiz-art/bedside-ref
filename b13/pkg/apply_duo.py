#!/usr/bin/env python3
"""Build 13 (iPhone Duo): apply to the build 12 web app source (2026-12-21.1340).
Usage: python3 apply_duo.py <app-src folder>
Appends duo.css to app.css and duo.js to app.js. shell.html is unchanged."""
import hashlib, os, sys
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
EXPECT = {'app.css': '103d744daa761f652369c9d551db7f38', 'app.js': 'ef34abb058899f523ca95589447b8725'}
md5 = lambda b: hashlib.md5(b).hexdigest()
for f, h in EXPECT.items():
    got = md5(open(os.path.join(SRC, f), 'rb').read())
    assert got == h, f'{f} is {got}, expected the 1340 file {h}'
for f, add in (('app.css', 'duo.css'), ('app.js', 'duo.js')):
    p = os.path.join(SRC, f); b = open(p, 'rb').read()
    a = open(os.path.join(HERE, add), 'rb').read()
    if not b.endswith(b'\n'): b += b'\n'
    open(p, 'wb').write(b + a)
    print(f, md5(open(p, 'rb').read()))
