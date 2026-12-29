#!/usr/bin/env python3
"""Build 17: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert "'since': '2026-12-22.1150'" not in s, 'entry already there'
ITEMS = [
    "Section 11 has a new subsection, Email, Secure Chat, and Text, with examples you can copy.",
    "38.2 now has words you can use to teach the patient and family, and 35.4 (the prone turn) and 27.14 (bladder irrigation set-up) now go step by step.",
    "43.5 now shows what belongs in an event report and how to write one. 33.5 lists what to find out about pacing on your unit before you need it.",
]
e = "    {'date': 'December 29, 2026', 'since': '2026-12-22.1150', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
