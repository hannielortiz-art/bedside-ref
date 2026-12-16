#!/usr/bin/env python3
"""Build 6: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert '2026-12-16.0300' not in s, 'entry already there'
ITEMS = [
    "Contents is now a grouped list: each Part is one group, with a thin line between chapters, and subsections lined up under their chapter.",
    "Only the chapter you are reading is marked in color.",
    "New chapter icons: one picture for each topic, all drawn in one style.",
    "The icon on the Continue reading card is centered.",
]
e = "    {'date': 'December 16, 2026', 'since': '2026-12-16.0300', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
