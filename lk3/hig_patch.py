"""HIG1 app.js changes as exact (old, new, count) pairs. Run on app-src/app.js (source) or on a built index.html.
usage: python3 hig_patch.py <file>"""
import sys
PAIRS = [
 # Dynamic Type: honor the iOS text size on top of the in-app setting
 ("  function applySettings() {\n",
  "  // HIG1: honor the iOS text size setting (Dynamic Type). A hidden probe set in the system body text style\n"
  "  // measures 17 px at the default size; the ratio scales the reading size on top of the in-app setting.\n"
  "  function sysTextScale() {\n"
  "    try {\n"
  "      const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);\n"
  "      if (!ios || !(window.CSS && CSS.supports && CSS.supports('font', '-apple-system-body')) || !document.body) return 1;\n"
  "      const p = document.createElement('span'); p.className = 'ui'; p.setAttribute('aria-hidden', 'true');\n"
  "      p.style.cssText = 'position:absolute;left:-999px;top:0;visibility:hidden;font:-apple-system-body;'; p.textContent = 'M';\n"
  "      document.body.appendChild(p); const px = parseFloat(getComputedStyle(p).fontSize); p.remove();\n"
  "      return px > 0 ? Math.min(2, Math.max(0.8, px / 17)) : 1;\n"
  "    } catch (e) { return 1; }\n"
  "  }\n"
  "  function applySettings() {\n", 1),
 ("    r.setProperty('--fs', (base * settings.fs / 100).toFixed(2) + 'px');",
  "    const fsPx = Math.min(44, base * settings.fs / 100 * sysTextScale());\n"
  "    r.setProperty('--fs', fsPx.toFixed(2) + 'px');\n"
  "    r.setProperty('--fsk', Math.min(2, fsPx / base).toFixed(3));   // HIG1: the app's own screens follow the text size too (1 at 100 percent)\n"
  "    document.documentElement.toggleAttribute('data-bigtext', fsPx >= 21);   // HIG1: large text stacks label over value in Quick lookup\n"
  "    document.documentElement.toggleAttribute('data-hugetext', fsPx >= 28);  // HIG1: very large text puts Home tiles in one column\n"
  "    const hq = document.getElementById('q');   // HIG1: a short search hint at large text (the long one was cut off); the spoken label keeps the full wording\n"
  "    if (hq) { if (!hq.dataset.ph) hq.dataset.ph = hq.placeholder; hq.placeholder = fsPx >= 21 ? 'Search' : hq.dataset.ph; hq.setAttribute('aria-label', hq.dataset.ph); }", 1),
 ("  document.addEventListener('visibilitychange', () => { schedTick(); syncWake(); });",
  "  document.addEventListener('visibilitychange', () => { schedTick(); syncWake(); });\n"
  "  // HIG1: pick up a changed iOS text size on return; keyboards: Done on number pads, no autocorrect in search fields\n"
  "  let sysTS = 1;\n"
  "  document.addEventListener('visibilitychange', () => { if (document.hidden) return; const s = sysTextScale(); if (s !== sysTS) { sysTS = s; applySettings(); } });\n"
  "  document.addEventListener('focusin', (e) => {\n"
  "    const t = e.target; if (!t || t.tagName !== 'INPUT') return;\n"
  "    if (t.type === 'number' && !t.getAttribute('enterkeyhint')) t.setAttribute('enterkeyhint', 'done');\n"
  "    if (t.type === 'search') { if (!t.getAttribute('autocorrect')) t.setAttribute('autocorrect', 'off'); if (!t.getAttribute('aria-label') && t.placeholder) t.setAttribute('aria-label', t.placeholder); }\n"
  "  });\n"
  "  document.addEventListener('keydown', (e) => { const t = e.target; if (e.key === 'Enter' && t && t.tagName === 'INPUT' && t.type === 'number') t.blur(); });", 1),
 # Toolbars: a view's title is not the app name
 ("    if (i < 0) { t.innerHTML = 'Bedside Ref'; document.title = 'Bedside Ref'; return; }",
  "    if (i < 0) { t.innerHTML = 'Home'; document.title = 'Bedside Ref'; return; }", 1),
]
def run(path):
    s = open(path, encoding='utf-8').read()
    for a, b, n in PAIRS:
        c = s.count(a)
        if c != n: sys.exit('%s: expected %d of %r, found %d' % (path, n, a[:70], c))
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
if __name__ == '__main__':
    for p in sys.argv[1:]: run(p)
