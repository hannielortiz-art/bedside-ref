#!/usr/bin/env python3
"""Build 8: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert "'since': '2026-12-16.0554'" not in s, 'entry already there'
ITEMS = [
    "Text size has its own screen. In Reading settings, tap Text size, then drag the slider and watch the text you were reading change size.",
    "Search keeps a history of up to 40 searches. Tap the clock button at the top right of Search to run one again, remove one, or turn history off.",
    "Search has a back arrow at the top left in place of Close.",
    "The whole app now uses Atkinson Hyperlegible, a font made to be easy to read. Nunito is still in Reading settings under Font.",
]
e = "    {'date': 'December 16, 2026', 'since': '2026-12-16.0554', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
