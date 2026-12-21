#!/usr/bin/env python3
"""Build 15: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1 and "'since': '2026-12-21.1621'" not in s
ITEMS = [
    "34 new ECG figures, drawn to scale, sit next to the text they explain: rhythm strips, heart blocks, paced rhythms, MI leads, potassium changes and more. Tap a figure to enlarge it. The line at the top of 22.2 shows where to find each strip.",
]
e = "    {'date': 'December 21, 2026', 'since': '2026-12-21.1621', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
