# FONT1: Atkinson Hyperlegible for the whole app (book text, headings, buttons). Nunito stays as a choice in Reading settings.
ATK = "'Atkinson Hyperlegible'"
CSS_ALL = [   # (old, new) replaced everywhere in the CSS
  ("Fredoka, Nunito, sans-serif", ATK + ", sans-serif"),
  ("Fredoka, sans-serif", ATK + ", sans-serif"),
  ("'BR Digits', Nunito, system-ui, sans-serif", "'BR Digits', " + ATK + ", system-ui, sans-serif"),
  ("'BR Digits', Nunito, sans-serif", "'BR Digits', " + ATK + ", sans-serif"),
]
CSS_ADD = (":root[data-font=\"nunito\"] { --rfont: 'BR Digits', Nunito, system-ui, sans-serif; }\n"
           ".fontpick button[data-v=\"nunito\"] { font-family: 'BR Digits', Nunito, sans-serif; }\n")
HTML = [
  ('<button data-v="default">Nunito<small>Default</small></button>', '<button data-v="default">Atkinson Hyperlegible<small>Default, easy to read</small></button>'),
  ('<button data-v="legible">Atkinson Hyperlegible<small>Easy to tell letters apart</small></button>', '<button data-v="nunito">Nunito<small>Rounded, friendly</small></button>'),
]
JS = [
  ("  function applySettings() {\n", "  function applySettings() {\n    if (settings.font === 'legible') settings.font = 'default';   // FONT1: Atkinson Hyperlegible is now the default\n"),
]
def apply(s, rep):
    import re
    # CSS: only inside <style> blocks
    def fix(m):
        c = m.group(0)
        for a, b in CSS_ALL: c = c.replace(a, b)
        return c
    s = re.sub(r'<style[^>]*>.*?</style>', fix, s, flags=re.S)
    k = s.rfind('</style>'); s = s[:k] + '\n' + CSS_ADD + s[k:]
    for a, b in HTML + JS: s = rep(s, a, b)
    return s
