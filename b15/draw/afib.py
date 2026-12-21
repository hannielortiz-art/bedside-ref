from ecglib import *
import random
QRS, QT, T_MV = 0.08, 0.32, 0.20
RR = [0.56, 0.84, 0.60, 0.48, 0.92, 0.68, 0.52, 0.76]      # no pattern, all on the small boxes
Rs = [0.28]
for d in RR: Rs.append(round(Rs[-1] + d, 2))
# Fibrillatory baseline: waves of uneven size, shape and spacing, 300 to 500 a minute (0.12 to 0.20 s each).
def fib(seed):
    rnd = random.Random(seed); pts = [(-0.5, 0.0)]; t = -0.5
    while t < 6.4:
        d = rnd.uniform(0.12, 0.20); up = rnd.uniform(0.32, 0.68)      # one wave: a rise, then a fall
        pts += [(t + d * up, rnd.uniform(0.01, 0.10)), (t + d, -rnd.uniform(0.01, 0.07))]; t += d
    return pts
def p_like(pts):
    """Largest single P-sized hump sitting where a P wave would be (0.20 to 0.06 s before R) in any beat, mV."""
    return max(v - min(pts[i - 1][1], pts[i + 1][1]) for r in Rs for i, (t, v) in enumerate(pts[1:-1], 1) if v > 0 and -0.20 <= t - r <= -0.06)
def coarse(pts):                                                       # visible waves in the enlarged beat
    return sum(v for t, v in pts if v > 0 and Rs[5] - 0.62 <= t <= Rs[5] - 0.22)
seed = max(range(20000), key=lambda n: coarse(fib(n)) - 4 * p_like(fib(n)))   # keep any baseline from faking a P wave
fw = fib(seed)
ecg = lambda t: through(t, fw) + next((sinus_beat(t - r, 0.16, QRS, QT, p=0, tw=T_MV) for r in Rs if -0.04 <= t - r <= 0.30), 0.0)
W = 540; s = []
# 1. six-second strip
s += [text(15, 22, 'Atrial fibrillation', 19, 'start', True), text(525, 22, 'Lead II, 6 seconds', 14, 'end', fill=GRAY)]
k = 3.4; x = 15; y = 102
s += [grid(x, y, 150, 20, 5, k), trace(ecg, 0, 6, x, y, k, 1.7)]
X = lambda t: x + t * 25 * k
ry = y - 12.4 * k
for a, b in zip(Rs, Rs[1:]):
    s += [span(X(a) + 1.5, X(b) - 1.5, ry, 4, w=1.6), text((X(a) + X(b)) / 2, ry - 7, '%d' % round((b - a) / 0.04), 14.5, bold=True, halo=True)]
s += [text(15, 139, 'Small boxes from R to R: no two intervals match, no pattern.', 14.5, 'start', True),
      text(15, 159, 'Rate: %d R waves in 6 seconds &#215; 10 = about %d beats/min.' % (len(Rs), len(Rs) * 10), 14.5, 'start', True)]
# 2. one beat, enlarged
s.append(text(15, 193, 'One beat, enlarged', 16, 'start', True))
K = 20; bx = 20; by = 205 + 14 * K; r0 = Rs[5]; t0 = -0.64
B = lambda t: bx + (t - t0) * 25 * K
Y = lambda mm: by - mm * K
s += [grid(bx, by, 25, 14, 5, K), trace(lambda t: ecg(r0 + t), t0, t0 + 1.0, bx, by, K, 3.4)]
on, off = -QRS / 2, QRS / 2; te = on + QT
guide = lambda t, a, b: '<path d="M%.2f %.2fV%.2f" stroke="%s" stroke-width="1.3" stroke-dasharray="4 4"/>' % (B(t), Y(a), Y(b), NAVY)
s += [span(B(-0.60), B(on) - 3, Y(-2.0)), text((B(-0.60) + B(on)) / 2, Y(-2.0) + 22, 'Fibrillatory waves, wavy baseline', 15.5, bold=True, halo=True)]
s += ['<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="8" fill="none" stroke="%s" stroke-width="2.2" stroke-dasharray="6 5"/>' % (B(-0.20), Y(1.8), 2.5 * K, 3 * K, RED),
      text(B(-0.15), Y(1.8) - 28, 'No P wave', 17, bold=True, fill=RED, halo=True), text(B(-0.15), Y(1.8) - 10, 'before the QRS', 14.5, bold=True, fill=RED, halo=True)]
s += [guide(on, 12.3, 0), guide(off, 12.3, 0), span(B(on), B(off), Y(12.3)), text(B(on) - 9, Y(12.3) + 5, 'Narrow QRS 0.08 s', 15.5, 'end', True, halo=True)]
s += [text(B(0), Y(11.15), 'R', 19, bold=True, halo=True), text(B(0.18), Y(3.0), 'T', 20, bold=True, halo=True)]
# 3. checklist
ty = by + 5 * K + 30; cols = (20, 130, 355)
s += [text(cols[0], ty, 'Check', 14.5, 'start', True), text(cols[1], ty, 'This strip', 14.5, 'start', True), text(cols[2], ty, 'Normal sinus', 14.5, 'start', True)]
rows = [('Rate', 'About 90 beats/min', '60 to 100'), ('Rhythm', 'Irregularly irregular', 'Regular'), ('P wave', 'None', '1 before every QRS'),
        ('PR interval', 'None to measure', '0.12 to 0.20 s'), ('QRS', '0.08 s (2 small boxes)', '0.06 to 0.10 s')]
for i, r in enumerate(rows):
    yy = ty + 24 * (i + 1)
    s.append('<path d="M15 %.1fH525" stroke="#c9d3dc" stroke-width="1"/>' % (yy - 17))
    s += [text(c, yy, v, 14.5, 'start', j == 0, NAVY if j == 0 else '#222') for j, (c, v) in enumerate(zip(cols, r))]
yy = ty + 24 * 6 + 4
s.append(text(20, yy, 'Ventricular rate over 100 = AF with RVR (rapid ventricular response).', 14.5, 'start', True, RED))
H = yy + 14
alt = 'Atrial fibrillation in lead II at about 90 beats per minute: irregularly irregular, no P waves, a wavy fibrillatory baseline and a narrow QRS of 0.08 seconds. The small boxes between R waves are 14, 21, 15, 12, 23, 17, 13 and 19. One beat is enlarged to show no P wave before the QRS.'
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %.0f" width="100%%" role="img" aria-label="%s"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W, H, alt, ''.join(s))
open('atrial-fibrillation.svg', 'w').write(svg)
print(len(svg), H, seed, round(p_like(fw), 3), round(coarse(fw), 3))
