#!/usr/bin/env python3
"""Build 5: add the What's new entry at the top of app-src/whatsnew.py.  usage: python3 add_news.py <app-src dir>"""
import sys, os, hashlib
p = os.path.join(sys.argv[1], 'whatsnew.py')
s = open(p, encoding='utf-8').read()
assert s.count("NEWS = [\n") == 1, 'anchor'
assert '2026-12-16.0000' not in s, 'entry already there'
ITEMS = [
    "A fresh look: lighter top and bottom bars, and one color and icon for each body system in Contents, search, Quick lookup, and chapter banners.",
    "Home now shows the days to your CCRN examination, the test-plan sections you have read, and the Review questions due today.",
    "In the iPhone app, Bedside Ref opens where you left off and keeps a second copy of your notes, highlights, and progress in the app's own storage on your phone.",
    "Leaving the app pauses a timed quiz or mock examination; tap Resume to carry on.",
    "While you type, the bottom bar steps aside, and a back swipe no longer loses a flashcard you are writing.",
    "Larger buttons, small print no smaller than 11 points at the standard text size, and citation numbers you can see in colored table headers.",
    "In the iPhone app, Settings has a Haptics switch.",
]
e = "    {'date': 'December 16, 2026', 'since': '2026-12-16.0000', 'items': [\n" + ''.join('        %r,\n' % i for i in ITEMS) + "    ]},\n"
s = s.replace("NEWS = [\n", "NEWS = [\n" + e)
open(p, 'w', encoding='utf-8').write(s)
print(hashlib.md5(s.encode('utf-8')).hexdigest(), 'whatsnew.py')
