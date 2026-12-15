"""FX3 (Dec 15, 2026): iPhone zooms the page when a text field with a font size under 16 px gets focus, and it does
not zoom back. Since build 2026-12-15.1642 the text fields follow the text size (--fsk), so a text size under
100 percent (in the app or on the iPhone) took them under 16 px. Text fields now never go below 16 px.
Usage: python3 fix_zoom.py FILE [FILE...]   (app.css, scale.css, or a built index.html)"""
import sys
R = [('.fullbar input', '17'), ('#hlpop textarea', '16'), ('.tools .cin input', '18'), ('.lookup #lkq', '17'),
     ('#content.exam .exset input', '16'), ('#content.unit .unitf input, #content.unit .unitf textarea', '16'),
     ('#content .jump select', '16'), ('#fcPop textarea', '16'), ('.tourunit input', '16')]
for f in sys.argv[1:]:
    s = open(f, encoding='utf-8').read(); n = 0
    for sel, px in R:
        old = '%s { font-size: calc(%spx * var(--fsk, 1)); }' % (sel, px)
        new = '%s { font-size: max(16px, calc(%spx * var(--fsk, 1))); }' % (sel, px)
        assert s.count(old) == 1, (f, sel, s.count(old))
        s = s.replace(old, new); n += 1
    open(f, 'w', encoding='utf-8').write(s); print(f, n, 'rules changed')
