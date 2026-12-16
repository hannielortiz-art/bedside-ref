"""Build 8 edits (Dec 16, 2026). SHELL and JS are (old, new, count) text replacements; CSS_SUBS change app.css; B8_CSS is appended.
TS1 = Text size sheet with a slider and live preview; SH1 = Search history panel + back arrow; FONT1 = Atkinson Hyperlegible everywhere."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from ts1_shell import OLD_ROW, NEW_ROW, SHEET
from ts1_js import PAIRS as TS_JS
import sh1_parts as SH
import font1
SET_END = ('rel="license noopener" target="_blank" style="color:var(--link)">CC BY-NC-ND 4.0</a></p>\n</section>\n')
SHELL = [
    (OLD_ROW, NEW_ROW),
    (SET_END, SET_END + SHEET),
    (SH.OLD_PH, SH.NEW_PH),
    (SH.OLD_BAR, SH.NEW_BAR),
    (SH.OLD_BAR0, SH.NEW_BAR0),
    (SH.OLD_BODY, SH.NEW_BODY),
] + list(font1.HTML) + [
    ('Fonts: Nunito, Fredoka, Caveat, Atkinson Hyperlegible (Braille Institute), ', 'Fonts: Atkinson Hyperlegible (Braille Institute), Nunito, Caveat, '),
]
JS = list(TS_JS) + list(SH.JS_PAIRS) + [(SH.ANCHOR, SH.NEW_FUNCS + SH.ANCHOR)] + list(font1.JS)
ATK = "'Atkinson Hyperlegible'"
CSS_SUBS = [   # (old, new, expected count) on app-src/app.css (before build_app adds 'BR Digits')
    ("/* Reading font (Settings > Font): body text only; headings keep Fredoka */", "/* Reading font (Settings > Font): book text only; headings and the app use Atkinson Hyperlegible (FONT1) */", 1),
    ("Fredoka, Nunito, sans-serif", ATK + ", sans-serif", 4),
    ("Fredoka, sans-serif", ATK + ", sans-serif", 44),
    ("font-family: Nunito, sans-serif", "font-family: " + ATK + ", sans-serif", 8),
    ("font-family: Nunito, system-ui, sans-serif", "font-family: " + ATK + ", system-ui, sans-serif", 6),
    (":root { --rfont: Nunito, system-ui, sans-serif; }\n", ":root { --rfont: " + ATK + ", Nunito, system-ui, sans-serif; }   /* FONT1: Atkinson Hyperlegible is the default */\n", 1),
    (":root[data-font=\"legible\"] { --rfont: 'Atkinson Hyperlegible', Nunito, system-ui, sans-serif; }\n",
     ":root[data-font=\"legible\"] { --rfont: 'Atkinson Hyperlegible', Nunito, system-ui, sans-serif; }\n"
     ":root[data-font=\"nunito\"] { --rfont: Nunito, system-ui, sans-serif; }\n", 1),
]
B8_CSS = open(os.path.join(HERE, 'b8.css'), encoding='utf-8').read() + '.fontpick button[data-v="nunito"] { font-family: Nunito, sans-serif; }\n'
