#!/usr/bin/env python3
"""Build 11: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert "'since': '2026-12-17.0345'" not in s, 'entry already there'
ITEMS = [
    "Made for iPad, from iPad mini to the 13-inch iPad Pro: the floating tab bar and reading toolbar from the iPhone, centered on the larger screen. In landscape, Contents stays open beside the page; in portrait it slides in when you need it. Works in Split View and Stage Manager windows too.",
]
e = "    {'date': 'December 21, 2026', 'since': '2026-12-17.0345', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
