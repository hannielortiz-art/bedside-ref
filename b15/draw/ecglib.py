# Code-drawn ECG strips for Bedside Ref. Original drawings, true scale: 25 mm/s, 10 mm/mV.
# Every wave starts and ends exactly where stated, so the intervals on the grid can be counted.
import math
FONT = "font-family=\"'BR Digits', Helvetica, Arial, sans-serif\""
NAVY, RED, GRAY, TRACE = '#234a63', '#b3261e', '#4a5560', '#111'

def ramp(t, t0, v0, t1, v1):            # smooth move from (t0, v0) to (t1, v1)
    return v0 + (v1 - v0) * (1 - math.cos(math.pi * (t - t0) / (t1 - t0))) / 2

def through(t, pts):
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t <= b: return ramp(t, a, va, b, vb)
    return 0.0

def sinus_beat(t, pr=0.16, qrs=0.08, qt=0.36, p_w=0.10, p=0.15, r=1.0, tw=0.30):
    """mV at t seconds from the R peak. The QRS starts qrs/2 before R."""
    on = -qrs / 2; ps = on - pr; te = on + qt
    if ps <= t <= ps + p_w: return p * math.sin(math.pi * (t - ps) / p_w) ** 1.6
    if on <= t <= -on: return through(t, [(on, 0), (on * 0.62, -0.08), (0, r), (-on * 0.58, -0.20), (-on, 0)])
    return through(t, [(te - 0.20, 0), (te - 0.08, tw), (te, 0)])

def grid(x, y, wmm, up, down, k):
    """ECG paper: up mm above and down mm below baseline, k units per mm. Heavy lines fall on the baseline."""
    top, bot = y - up * k, y + down * k
    f = lambda heavy: ' '.join('M%.2f %.2fV%.2f' % (x + i * k, top, bot) for i in range(wmm + 1) if (i % 5 == 0) == heavy) + ' ' + ' '.join('M%.2f %.2fH%.2f' % (x, y - j * k, x + wmm * k) for j in range(-down, up + 1) if (j % 5 == 0) == heavy)
    return ('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#fffafa"/>' % (x, top, wmm * k, bot - top)
            + '<path d="%s" stroke="#f3cfcf" stroke-width="%.2f" fill="none"/>' % (f(False), 0.45 if k < 8 else 0.8)
            + '<path d="%s" stroke="#dc9696" stroke-width="%.2f" fill="none"/>' % (f(True), 0.9 if k < 8 else 1.5))

def trace(fn, t0, t1, x, y, k, w, dt=0.002):
    n = round((t1 - t0) / dt)
    pts = [(x + i * dt * 25 * k, y - 10 * k * fn(t0 + i * dt)) for i in range(n + 1)]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):   # drop points on straight runs
        if abs((b[1] - a[1]) - (c[1] - b[1])) > 1e-6: out.append(b)
    out.append(pts[-1])
    return '<path d="M%s" stroke="%s" stroke-width="%g" fill="none" stroke-linejoin="round" stroke-linecap="round"/>' % (' L'.join('%.2f %.2f' % p for p in out), TRACE, w)

def text(x, y, s, size=15, anchor='middle', bold=False, fill=NAVY, halo=False):
    h = ' stroke="#fffafa" stroke-width="4" paint-order="stroke" stroke-linejoin="round"' if halo else ''
    return '<text x="%.1f" y="%.1f" font-size="%g" text-anchor="%s" fill="%s"%s%s %s>%s</text>' % (x, y, size, anchor, fill, ' font-weight="bold"' if bold else '', h, FONT, s)

def span(x0, x1, y, tick=6, color=NAVY, w=2):
    return '<path d="M%.2f %.2fV%.2f M%.2f %.2fV%.2f M%.2f %.2fH%.2f" stroke="%s" stroke-width="%g" fill="none"/>' % (x0, y - tick, y + tick, x1, y - tick, y + tick, x0, y, x1, color, w)
