#!/usr/bin/env python3
"""Build 9: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert "'since': '2026-12-16.0958'" not in s, 'entry already there'
ITEMS = [
    "On a phone, reading screens have a new look: a round back button at the top left, the section title in the middle, and a round search button at the top right.",
    "A floating toolbar at the bottom of each section holds Contents, Find in page, Highlights and notes, Text size, and a More button with the rest.",
    "Find in page searches the section you are reading, shows how many matches it found, and steps through them with the up and down arrows.",
    "Toolbars and buttons have a frosted glass look in light and dark mode. For solid ones, turn on Reduce Transparency or Increase Contrast in your phone's accessibility settings.",
    "Fixed: the source number on the Exam page sits inside its circle, and rounded tables have rounded inside corners.",
]
e = "    {'date': 'December 16, 2026', 'since': '2026-12-16.0958', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
