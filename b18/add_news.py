#!/usr/bin/env python3
"""Build 18: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert "'since': '2026-12-29.1609'" not in s, 'entry already there'
ITEMS = [
    "49.4 now ends with ICU Bolus Doses: adult bolus ranges, push rates, and repeat times for 11 drugs, how to give a bolus step by step, and when to call.",
    "The Dose row of each pain and sedation drug in 49.4 now has a bolus line, and 25.21, 25.23, 31.14, and 50.5 link to it.",
]
e = "    {'date': 'December 29, 2026', 'since': '2026-12-29.1609', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
