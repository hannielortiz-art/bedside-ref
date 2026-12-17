#!/usr/bin/env python3
"""Build 10: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert "'since': '2026-12-16.1621'" not in s, 'entry already there'
ITEMS = [
    "Quick Guide cards sit at the top of 25 key subsections, such as Sepsis, Pulmonary Embolism and DKA vs HHS: Recognize It, Red Flags and a Bedside Checklist, each line with its source number. Tap the arrow to read the full paragraph. Checks clear after 12 hours.",
]
e = "    {'date': 'December 16, 2026', 'since': '2026-12-16.1621', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
