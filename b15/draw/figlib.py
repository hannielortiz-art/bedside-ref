# Page builder for the strip figures: signals made of timed waves, strips, enlarged panels, tables.
from ecglib import *
import random

class Sig:
    """An ECG as a sum of timed waves. Times in seconds, heights in mV."""
    def __init__(s, base=None): s.ev, s.base, s.spikes = [], base, []
    def __call__(s, t): return (s.base(t) if s.base else 0.0) + sum(f(t) for a, b, f in s.ev if a <= t <= b)
    def add(s, a, b, f): s.ev.append((a, b, f)); return s
    def hump(s, a, d, amp, pw=1.6): return s.add(a, a + d, lambda t: amp * math.sin(math.pi * min(1, max(0, (t - a) / d))) ** pw)
    def shape(s, a, pts): return s.add(a + pts[0][0], a + pts[-1][0], lambda t: through(t - a, pts))
    def p(s, on, kind='up', d=0.10, amp=0.15):
        if kind == 'inv': return s.hump(on, d, -amp)
        if kind == 'peak': return s.hump(on, d, 0.26, 2.6)
        if kind == 'notch': return s.hump(on, d * 0.6, 0.12).hump(on + d * 0.45, d * 0.6, 0.12)
        return s.hump(on, d, amp)
    def qrs(s, R, r=1.0): return s.shape(R, [(-0.04, 0), (-0.0248, -0.08), (0, r), (0.0232, -0.20), (0.04, 0)])
    def t(s, on, off, amp, peak=0.6): return s.shape(0, [(on, 0), (on + (off - on) * peak, amp), (off, 0)])
    def beat(s, R, pr=0.16, qt=0.36, tw=0.30, r=1.0, kind='up'):
        if pr: s.p(R - 0.04 - pr, kind, d=min(0.10, pr - 0.02))
        return s.qrs(R, r).t(R - 0.04 + qt - 0.20, R - 0.04 + qt, tw)
    def bbb(s, on, w=0.14, qt=0.42):      # conducted beat, wide notched QRS, T the other way
        return s.shape(on, [(0, 0), (w * 0.38, 0.72), (w * 0.55, 0.58), (w * 0.72, 0.80), (w, 0)]).t(on + w + 0.02, on + qt, -0.20)
    def vent(s, on, w=0.16, r=1.35, tw=-0.42, qt=0.42):     # beat from the ventricle: tall, wide, T the other way
        return s.shape(on, [(0, 0), (w * 0.30, r * 0.42), (w * 0.52, r), (w, 0)]).t(on + w, on + qt, tw, 0.5)
    def paced(s, on, w=0.16, spike=True, qt=0.44):          # spike, then a wide QRS and a broad T
        if spike: s.spikes.append(on)
        return s.shape(on + 0.01, [(0, 0), (w * 0.25, -0.35), (w * 0.55, -1.0), (w, 0)]).t(on + 0.01 + w, on + qt, 0.42, 0.55)

class Panel:
    def __init__(p, fig, x, y, k, t0): p.f, p.x, p.y, p.k, p.t0 = fig, x, y, k, t0
    def X(p, t): return p.x + (t - p.t0) * 25 * p.k
    def Y(p, mm): return p.y - mm * p.k
    def lab(p, t, mm, s, size=14.5, c=NAVY, anchor='middle', dx=0): p.f.s.append(text(p.X(t) + dx, p.Y(mm), s, size, anchor, True, c, True)); return p
    def br(p, a, b, mm, s='', c=NAVY, below=False, size=14.5, side=None):
        tick = 4 if p.k < 8 else 6
        p.f.s.append(span(p.X(a), p.X(b), p.Y(mm), tick, c, 1.6 if p.k < 8 else 2))
        if side == 'r': p.f.s.append(text(p.X(b) + 8, p.Y(mm) + 5, s, size, 'start', True, c, True))
        elif side == 'l': p.f.s.append(text(p.X(a) - 8, p.Y(mm) + 5, s, size, 'end', True, c, True))
        elif s: p.f.s.append(text((p.X(a) + p.X(b)) / 2, p.Y(mm) + (tick + 14 if below else -tick - 4), s, size, 'middle', True, c, True))
        return p
    def dash(p, t, a, b): p.f.s.append('<path d="M%.2f %.2fV%.2f" stroke="%s" stroke-width="1.3" stroke-dasharray="4 4"/>' % (p.X(t), p.Y(a), p.Y(b), NAVY)); return p
    def dot(p, t, mm0, t1, mm1, c=RED):
        x0, y0, x1, y1 = p.X(t), p.Y(mm0), p.X(t1), p.Y(mm1)
        p.f.s.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.8" fill="none"/><circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (x0, y0, x1, y1, c, x1, y1, c)); return p
    def raw(p, svg): p.f.s.append(svg); return p

class Fig:
    def __init__(f, title, sub='Lead II, 6 seconds'):
        f.s, f.y = [text(15, 22, title, 19, 'start', True)], 34
        if sub: f.s.append(text(525, 22, sub, 14, 'end', fill=GRAY))
    def head(f, s, right='', c=NAVY, gap=14):
        f.y += gap; f.s.append(text(15, f.y + 12, s, 16, 'start', True, c))
        if right: f.s.append(text(525, f.y + 12, right, 14, 'end', fill=GRAY))
        f.y += 22; return f
    def panel(f, sig, t0=0.0, mm=150, k=3.4, up=15, down=5, x=15, w=None, stay=False):
        y = f.y + up * k; p = Panel(f, x, y, k, t0)
        w = w or (1.7 if k < 5 else 2.2 if k < 8 else 2.8 if k < 14 else 3.2)
        f.s += [grid(x, y, mm, up, down, k), trace(sig, t0, t0 + mm / 25, x, y, k, w)]
        for sp in getattr(sig, 'spikes', []):
            if t0 <= sp <= t0 + mm / 25: f.s.append('<path d="M%.2f %.2fV%.2f" stroke="%s" stroke-width="%g"/>' % (p.X(sp), p.Y(-3), p.Y(8), RED, max(1.8, w * 0.8)))
        if not stay: f.y = y + down * k
        return p
    def note(f, s, c=NAVY, size=14.5): f.y += 20; f.s.append(text(15, f.y, s, size, 'start', True, c)); return f
    def table(f, cols, head, rows, size=14.5):
        f.y += 30
        f.s += [text(c, f.y, v, size, 'start', True) for c, v in zip(cols, head)]
        for r in rows:
            f.y += 24; f.s.append('<path d="M15 %.1fH525" stroke="#c9d3dc" stroke-width="1"/>' % (f.y - 17))
            f.s += [text(c, f.y, v, size, 'start', j == 0, NAVY if j == 0 else '#222') for j, (c, v) in enumerate(zip(cols, r))]
        f.y += 6; return f
    def save(f, name, alt):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 %.0f" width="100%%" role="img" aria-label="%s"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (f.y + 14, alt, ''.join(f.s))
        open(name + '.svg', 'w').write(svg); print(name, round(f.y + 14))
