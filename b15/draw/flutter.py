from ecglib import *
CL, QRS = 0.20, 0.08           # one flutter wave = 0.20 s = 1 large box = 300 a minute
LEAD = 0.08                    # each QRS peak falls 0.08 s after a flutter wave top
SAW = [(0, 0.06), (0.40, -0.01), (0.72, -0.20), (1, 0.06)]      # lead II: slow slide down, dip, sharp rise
def saw(ph):
    ph %= 1
    for (a, va), (b, vb) in zip(SAW, SAW[1:]):
        if a <= ph <= b: return va + (vb - va) * (ph - a) / (b - a)
def flutter(t, r0):            # corners rounded over 0.024 s
    return sum(saw((t - r0 + LEAD + j * 0.002) / CL) for j in range(-6, 7)) / 13
def strip(r0, rr, qt, tw):
    Rs = [round(r0 + rr * i, 2) for i in range(-1, 20)]
    return lambda t: flutter(t, r0) + next((sinus_beat(t - r, 0.16, QRS, qt, p=0, tw=tw) for r in Rs if -0.04 <= t - r <= 0.32), 0.0)
W = 540; s = []
line = lambda x0, y0, x1, y1, c=NAVY: '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.8" fill="none"/><circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (x0, y0, x1, y1, c, x1, y1, c)
# 1. six-second strip, 4:1
four = strip(0.28, 0.80, 0.34, 0.12)
s += [text(15, 22, 'Atrial flutter', 19, 'start', True), text(525, 22, 'Lead II, 4:1 block, 6 seconds', 14, 'end', fill=GRAY)]
k = 3.4; x = 15; y = 96
s += [grid(x, y, 150, 15, 5, k), trace(four, 0, 6, x, y, k, 1.7)]
X = lambda t: x + t * 25 * k
ry = y - 12.6 * k
s += [span(X(1.88), X(2.68), ry, 5), text(X(2.68) + 9, ry + 5, '4 large boxes: 300 &#247; 4 = 75 beats/min', 14.5, 'start', True, halo=True)]
# 2. enlarged, 4:1
s.append(text(15, 146, '4:1 block, enlarged: the sawtooth is easy to see', 16, 'start', True))
K = 17; bx = 15; by = 158 + 14 * K; t0 = -0.28
B = lambda t: bx + (t - t0) * 25 * K
Y = lambda mm: by - mm * K
s += [grid(bx, by, 30, 14, 7, K), trace(lambda t: four(1.88 + t), t0, t0 + 1.2, bx, by, K, 3.2)]
for i in range(4):
    a = -LEAD + CL * i
    s += [span(B(a) + 2, B(a + CL) - 2, Y(-3.1), 5), text(B(a + CL / 2), Y(-3.1) + 21, str(i + 1), 17, bold=True, halo=True)]
s.append(text(B(-LEAD + 0.40), Y(-3.1) + 42, '4 flutter waves for each QRS', 15.5, bold=True, halo=True))
s += [span(B(0), B(0.80), Y(12.2)), text(B(0.40), Y(12.2) + 22, 'R to R 0.80 s', 15.5, bold=True, halo=True),
      text(B(0.42), Y(6.6), 'One flutter wave = 1 large box', 15.5, bold=True, halo=True), text(B(0.42), Y(6.6) + 21, '0.20 s = 300 a minute', 15.5, bold=True, halo=True),
      text(B(0.20), Y(1.75), 'T on wave 2', 14.5, bold=True, halo=True),
      line(B(0.42), Y(6.6) + 29, B(0.42), Y(0.9))]
# 3. three seconds of 2:1, twice the size of the first strip
two = strip(0.28, 0.40, 0.28, 0.13)
yh = by + 7 * K + 32
s += [text(15, yh, '2:1 block: the flutter waves hide', 16, 'start', True), text(525, yh, '3 seconds', 14, 'end', fill=GRAY)]
k2 = 6.8; y2 = yh + 12 + 20 * k2
s += [grid(15, y2, 75, 20, 5, k2), trace(two, 0, 3, 15, y2, k2, 2.2)]
Z = lambda t: 15 + t * 25 * k2
V = lambda t: y2 - 10 * k2 * two(t)
r = 1.48; ly = y2 - 13.6 * k2
s += [line(Z(r - LEAD), ly - 2, Z(r - LEAD), V(r - LEAD) - 6, RED), text(Z(r - LEAD) + 8, ly - 10, 'Looks like a P wave', 14.5, 'end', True, RED, True),
      line(Z(r + 0.13), ly - 2, Z(r + 0.13), V(r + 0.13) - 6, RED), text(Z(r + 0.13) - 2, ly - 10, 'Hides on the T wave', 14.5, 'start', True, RED, True)]
yy = y2 + 5 * k2 + 21
s.append(text(15, yy, 'R to R is 2 large boxes: 300 &#247; 2 = 150 beats/min, and it stays there.', 14.5, 'start', True))
# 4. checklist
ty = yy + 34; cols = (20, 150, 350)
s += [text(c, ty, v, 14.5, 'start', True) for c, v in zip(cols, ('Check', '4:1 block', '2:1 block'))]
rows = [('Atrial rate', '300 a minute', '300 a minute'), ('Ventricular rate', '75, regular', '150, regular'), ('P wave', 'None: sawtooth', 'None: a look-alike'),
        ('QRS', '0.08 s, narrow', '0.08 s, narrow')]
for i, q in enumerate(rows):
    yy = ty + 24 * (i + 1)
    s.append('<path d="M15 %.1fH525" stroke="#c9d3dc" stroke-width="1"/>' % (yy - 17))
    s += [text(c, yy, v, 14.5, 'start', j == 0, NAVY if j == 0 else '#222') for j, (c, v) in enumerate(zip(cols, q))]
s += [text(20, yy + 28, 'A narrow rate stuck at 150 is flutter until proven otherwise.', 14.5, 'start', True, RED),
      text(20, yy + 50, 'Variable block is irregular, but in groups. It is often mistaken for AF.', 14.5, 'start', True)]
H = yy + 64
alt = 'Atrial flutter in lead II. With 4:1 block, sawtooth flutter waves at 300 a minute, four for each narrow QRS, and a regular ventricular rate of 75. With 2:1 block, a regular ventricular rate of 150: one flutter wave falls just before the QRS and looks like a P wave, and the other hides on the T wave.'
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %.0f" width="100%%" role="img" aria-label="%s"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W, H, alt, ''.join(s))
open('atrial-flutter.svg', 'w').write(svg)
print(len(svg), H)
