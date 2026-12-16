#!/usr/bin/env python3
"""Build 5 (Dec 16, 2026): Apple guideline fixes + new look. Applies to app-src files of build 2026-12-15.2337.
usage: python3 apply_b5.py <app-src dir> [light|wine]   (default bar style below)
Every edit asserts its exact count; nothing is written unless all pass."""
import sys, os, re, hashlib
BARS = 'light'
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
if len(sys.argv) > 2: BARS = sys.argv[2]
assert BARS in ('light', 'wine'), BARS
P = lambda f: os.path.join(src, f)
md5 = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()
BASE = {'app.js': '28be646eb6f8e01eae2ee0aaabd1047c', 'app.css': 'c21efe1e0a9c3e224c1800484bb2e1e2', 'shell.html': 'd37bb4b4462c3217a170909c1743f941'}
T = {}
for f, h in BASE.items():
    T[f] = open(P(f), encoding='utf-8').read()
    assert md5(T[f]) == h, (f, md5(T[f]), 'expected', h)

def rep(f, old, new, n=1):
    c = T[f].count(old)
    assert c == n, (f, c, n, old[:90])
    T[f] = T[f].replace(old, new)

# ---------- app.js ----------
J = 'app.js'
# resume where you left off in the iPhone app too (Apple: Launching)
rep(J, "if (pos && BYID[pos.ch] != null && window.matchMedia('(display-mode: standalone)').matches) {",
       "if (pos && BYID[pos.ch] != null && (window.matchMedia('(display-mode: standalone)').matches || !!window.Capacitor)) {   // B5: the iPhone app too")
# haptics setting
rep(J, "bbar: 'on', advopen: 'auto', uiv: 2 };", "bbar: 'on', advopen: 'auto', hap: 'on', uiv: 2 };")
# back swipe with a flashcard draft open keeps the card (Apple: Modality)
rep(J, "const K_SET = 'bref.settings', K_HL = 'bref.highlights', K_POS = 'bref.position';",
       "const K_SET = 'bref.settings', K_HL = 'bref.highlights', K_POS = 'bref.position';\n  const NAV = { href: location.href };   // B5: the address on screen, so a back swipe can be undone")
rep(J, "function route(scrollY) {\n    a11yNav();", "function route(scrollY) {\n    NAV.href = location.href;\n    a11yNav();")
rep(J, "window.addEventListener('popstate', (e) => {\n    const top = backStack[backStack.length - 1];",
       "window.addEventListener('popstate', (e) => {\n"
       "    if (!$('#fcPop').hidden && ($('#fcQ').value.trim() || $('#fcA').value.trim())) {   // B5: a back swipe would lose the card\n"
       "      history.pushState({}, '', NAV.href); toast('Your card is still open. Save it, or tap Cancel to discard it.'); return;\n"
       "    }\n"
       "    const top = backStack[backStack.length - 1];")
# leaving the app pauses a timed quiz or mock examination (Apple: Multitasking)
rep(J, "  function clockTick() {",
       "  document.addEventListener('visibilitychange', () => {   // B5: leaving the app pauses a running clock; Resume carries on\n"
       "    if (!document.hidden) return;\n"
       "    if (qz && qz.tm && !qz.tm.paused && !qz.tm.off && !qz.tm.done) { const tm = qz.tm; tm.acc += tm.t0 ? Date.now() - tm.t0 : 0; tm.t0 = null; tm.paused = true; if (location.hash === '#/quiz') renderQuiz(); }\n"
       "    if (mk && mk.stage !== 'home' && mk.stage !== 'result' && !mk.tm.paused && !mk.tm.off) { const tm = mk.tm; tm.acc += tm.t0 ? Date.now() - tm.t0 : 0; tm.t0 = null; tm.paused = true; mkSave(); if (location.hash === '#/mock') renderMock(); }\n"
       "  });\n"
       "  function clockTick() {")
# keyboard (Apple: Virtual keyboards)
rep(J, "  document.addEventListener('focusin', (e) => {\n    const t = e.target; if (!t || t.tagName !== 'INPUT') return;",
       "  // B5: while the keyboard is up the bottom tab bar steps aside (it rode up over fields), the top bar stays in view,\n"
       "  // and Return on a one-line field closes the keyboard\n"
       "  let kbT = null;\n"
       "  const isField = (t) => !!t && (t.tagName === 'TEXTAREA' || (t.tagName === 'INPUT' && !/^(checkbox|radio|range|button|submit|file|color|reset)$/.test(t.type)));\n"
       "  const kbPin = () => { const b = $('#bar'), vv = window.visualViewport; if (!b || !vv) return; const y = document.documentElement.classList.contains('kbopen') ? Math.max(0, vv.offsetTop) : 0; b.style.transform = y ? 'translateY(' + y + 'px)' : ''; };\n"
       "  const kbSet = (on) => { clearTimeout(kbT); if (on) { document.documentElement.classList.add('kbopen'); kbPin(); return; }\n"
       "    kbT = setTimeout(() => { if (isField(document.activeElement)) return; document.documentElement.classList.remove('kbopen'); kbPin(); }, 150); };\n"
       "  if (window.visualViewport) { window.visualViewport.addEventListener('scroll', kbPin); window.visualViewport.addEventListener('resize', kbPin); }\n"
       "  document.addEventListener('focusout', () => kbSet(false));\n"
       "  document.addEventListener('focusin', (e) => {\n    const t = e.target; if (isField(t)) kbSet(true);\n    if (!t || t.tagName !== 'INPUT') return;\n"
       "    if (t.type === 'text' && !t.getAttribute('enterkeyhint')) t.setAttribute('enterkeyhint', 'done');")
rep(J, "if (e.key === 'Enter' && t && t.tagName === 'INPUT' && t.type === 'number') t.blur();",
       "if (e.key === 'Enter' && t && t.tagName === 'INPUT' && (t.type === 'number' || t.type === 'text')) t.blur();")
# mock examination: the Submit or Quit question opens in view
rep(J, "k === 'mksubmit') { m.confirm = 'submit'; renderMock(); mkFocus('#mkConfH'); }",
       "k === 'mksubmit') { m.confirm = 'submit'; renderMock(); mkFocus('#mkConfH'); { const c = $('#mkConfH'); if (c) c.scrollIntoView({ block: 'center' }); } }")
rep(J, "k === 'mkquit') { m.confirm = 'quit'; renderMock(); mkFocus('#mkConfH'); }",
       "k === 'mkquit') { m.confirm = 'quit'; renderMock(); mkFocus('#mkConfH'); { const c = $('#mkConfH'); if (c) c.scrollIntoView({ block: 'center' }); } }")
# shorter top bar titles (Apple: Toolbars, concise titles); the page headings keep the full names
rep(J, "$('#bartitle').textContent = 'Bedside calculators';", "$('#bartitle').textContent = 'Calculators';")
rep(J, "$('#bartitle').textContent = 'Disclaimer and terms';", "$('#bartitle').textContent = 'Terms';")
if BARS == 'light':   # the browser's top color follows the lighter bars
    rep(J, "th === 'lowvision' ? '#000000' : night ? '#2a130e' : dark ? '#5a1d28' : '#8c2f3f'));",
           "th === 'lowvision' ? '#000000' : night ? '#130d0a' : dark ? '#1b1e21' : th === 'sepia' ? '#f3ead9' : '#fbf7f2'));")
tail = open(os.path.join(HERE, 'b5_tail.js'), encoding='utf-8').read().replace('%%BARS%%', BARS)
assert T[J].endswith('})();\n')
T[J] = T[J] + tail

# ---------- app.css ----------
S = 'app.css'
n0 = len(re.findall(r'font-size: calc\(([0-9.]+)px \* var\(--fsk, 1\)\)', T[S]))
assert n0 == 167, n0   # nothing on the app's own screens under 11 pt at small text sizes (Apple: Typography)
T[S] = re.sub(r'font-size: calc\(([0-9.]+)px \* var\(--fsk, 1\)\)', r'font-size: max(11px, calc(\1px * var(--fsk, 1)))', T[S])
T[S] += open(os.path.join(HERE, 'b5_fix.css'), encoding='utf-8').read()
T[S] += open(os.path.join(HERE, 'nl_core.css'), encoding='utf-8').read()
if BARS == 'light': T[S] += open(os.path.join(HERE, 'nl_bars.css'), encoding='utf-8').read()

# ---------- shell.html ----------
H = 'shell.html'
rep(H, '<div class="setrow"><span>Bottom toolbar</span><span class="seg" data-key="bbar"><button data-v="off">Off</button><button data-v="on">On</button></span></div>',
       '<div class="setrow"><span>Bottom toolbar</span><span class="seg" data-key="bbar"><button data-v="off">Off</button><button data-v="on">On</button></span></div>\n'
       '  <div class="setrow" id="hapRow" hidden><span>Haptics</span><span class="seg" data-key="hap"><button data-v="on">On</button><button data-v="off">Off</button></span></div>')

if BARS == 'light':   # the first paint matches the lighter bars too (app.js keeps it in step with the theme afterwards)
    rep(H, '<meta name="theme-color" content="#8c2f3f">', '<meta name="theme-color" content="#fbf7f2">')
for w in ['Android', 'Chrome', 'Mac or PC', 'Add to Home Screen', 'install it']:   # the iOS store_wording.py check
    for f in T:
        if f == 'app.js' and w == 'Android': continue
        new = T[f].count(w) - open(P(f), encoding='utf-8').read().count(w)
        assert new == 0, ('added', w, f)
for f in T:
    open(P(f), 'w', encoding='utf-8').write(T[f])
    print(md5(T[f]), f)
print('BARS =', BARS)
