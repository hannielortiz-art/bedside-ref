#!/usr/bin/env python3
"""IP1 (build 11, iPad): run on build 10 app-src (app.css 6e26131c, app.js d57f9f9c, shell.html 0af14433). Widens the
build 9 glass media query to every touch screen and appends ipad.css; hides the Haptics switch on iPad (no haptics there);
two Settings lines name tablets.  usage: apply_ipad.py APP_SRC_DIR"""
import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ipad_text import TXT_JS, TXT_SHELL
d = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(d, 'app.css'); s = open(p, encoding='utf-8', newline='').read()
assert hashlib.md5(s.encode()).hexdigest() == '6e26131ce6f6df91dc64ce642651341f', 'app.css is not build 10'
A = '@media screen and (max-width: 760px), screen and (pointer: coarse) and (max-height: 500px)'
B = '@media screen and (max-width: 760px), screen and (pointer: coarse)'
assert s.count(A) == 14, s.count(A)
s = s.replace(A, B)
s = s.rstrip('\n') + '\n' + open(os.path.join(here, 'ipad.css'), encoding='utf-8').read()
if os.environ.get('ALINE', '1') == '1':   # arterial line waveform on the Start reading card (art.css); ALINE=0 leaves it out
    s = s.rstrip('\n') + '\n' + open(os.path.join(here, 'art.css'), encoding='utf-8').read()
open(p, 'w', encoding='utf-8', newline='').write(s)
print(hashlib.md5(s.encode()).hexdigest(), 'app.css')
for name, want, edits in (('app.js', 'd57f9f9c857fadda9230ed8a55d77f0a', TXT_JS), ('shell.html', '0af144336c505cdc4304142c152d0535', TXT_SHELL)):
    p = os.path.join(d, name); t = open(p, encoding='utf-8', newline='').read()
    assert hashlib.md5(t.encode()).hexdigest() == want, name + ' is not build 10'
    for a, b in edits:
        assert t.count(a) == 1, (name, a); t = t.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(t)
    print(hashlib.md5(t.encode()).hexdigest(), name)
