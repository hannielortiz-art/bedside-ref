from ecglib import *
QRS, RR = 0.08, 0.32           # 8 small boxes from R to R
def beat(t, sinus):
    if sinus: return sinus_beat(t, 0.16, QRS, 0.36)
    v = sinus_beat(t, 0.16, QRS, 0.28, p=0, tw=0.20)            # SVT beat: no P in front ...
    if 0.03 <= t <= 0.13: v -= 0.17 * math.sin(math.pi * (t - 0.03) / 0.10) ** 2   # ... but an upside-down one at its end
    return v
SINUS = [-0.52, 0.28, 1.08, 1.88]; START = 2.52
SVT = [round(START + RR * i, 2) for i in range(12)]
def ecg(t):
    v = sum(beat(t - r, True) for r in SINUS if -0.21 <= t - r <= 0.33) + sum(beat(t - r, False) for r in SVT if -0.04 <= t - r <= 0.25)
    if 2.24 <= t <= 2.34: v += 0.12 * math.sin(math.pi * (t - 2.24) / 0.10) ** 1.6    # early P wave, long PR 0.24 s
    return v
W = 540; s = []
def line(x0, y0, x1, y1, c=NAVY): return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.8" fill="none"/><circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (x0, y0, x1, y1, c, x1, y1, c)
# 1. six-second strip: sinus rhythm, then the SVT starts
s += [text(15, 22, 'SVT (AVNRT)', 19, 'start', True), text(525, 22, 'Lead II, 6 seconds', 14, 'end', fill=GRAY)]
k = 3.4; x = 15; y = 108
s += [grid(x, y, 150, 22, 5, k), trace(ecg, 0, 6, x, y, k, 1.7)]
X = lambda t: x + t * 25 * k
ry = y - 13.2 * k
s += [span(X(0.28), X(1.88), ry, 5), text(X(1.08), ry - 9, 'Sinus, 75', 14.5, bold=True, halo=True),
      span(X(START), X(SVT[10]), ry, 5, RED), text(X((START + SVT[10]) / 2), ry - 9, 'SVT, about 188, starts in one beat', 14.5, bold=True, fill=RED, halo=True)]
s.append(text(15, 146, 'R to R is 8 small boxes, fixed: 60 &#247; 0.32 s = about 188 beats/min.', 14.5, 'start', True))
# 2. sinus beat and SVT beats side by side
K = 16.5; by = 192 + 14 * K; xa, xb = 15, 277.5
s += [text(xa, 180, 'Same patient in sinus', 16, 'start', True), text(xb, 180, 'In SVT', 16, 'start', True, RED)]
Y = lambda mm: by - mm * K
A = lambda t: xa + (t + 0.24) * 25 * K
Z = lambda t: xb + (t + 0.08) * 25 * K
s += [grid(xa, by, 15, 14, 7, K), trace(lambda t: ecg(1.08 + t), -0.24, 0.36, xa, by, K, 3.2), grid(xb, by, 15, 14, 7, K), trace(lambda t: ecg(SVT[4] + t), -0.08, 0.52, xb, by, K, 3.2)]
s += [text(A(-0.15), Y(2.0), 'P', 19, bold=True, halo=True), text(A(0), Y(10.6), 'R', 19, bold=True, halo=True), text(A(0.24), Y(3.5), 'T', 19, bold=True, halo=True),
      text(A(-0.15), Y(-2.3), 'P before', 14.5, bold=True, halo=True), text(A(-0.15), Y(-2.3) + 19, 'the QRS', 14.5, bold=True, halo=True)]
s += [span(Z(0), Z(RR), Y(12.0), 5), text(Z(RR / 2), Y(12.0) - 10, 'R to R 0.32 s', 15, bold=True, halo=True), text(Z(0.16), Y(2.6), 'T', 19, bold=True, halo=True),
      line(Z(0.13), Y(-3.7), Z(0.076), Y(-1.95), RED), text(Z(0.10), Y(-3.7) + 18, 'P wave just after the QRS,', 14.5, bold=True, fill=RED, halo=True).replace('text-anchor="middle"', 'text-anchor="start"').replace('x="%.1f"' % Z(0.10), 'x="%.1f"' % (xb + 8)),
      text(xb + 8, Y(-3.7) + 37, 'or hidden inside it', 14.5, 'start', True, RED, True)]
# 3. the three regular, narrow, fast rhythms
ty = by + 7 * K + 30; cols = (20, 112, 268, 398)
s += [text(c, ty, v, 14.5, 'start', True) for c, v in zip(cols, ('Check', 'SVT (AVNRT)', '2:1 flutter', 'Sinus tachycardia'))]
rows = [('Rate', '150 to 250, fixed', 'Near 150, fixed', 'Over 100, drifts'), ('P wave', 'Hidden or after QRS', 'Flutter waves', 'Before each QRS'),
        ('Adenosine', 'Stops it', 'Shows the waves', 'Slows, then back')]
for i, q in enumerate(rows):
    yy = ty + 24 * (i + 1)
    s.append('<path d="M15 %.1fH525" stroke="#c9d3dc" stroke-width="1"/>' % (yy - 17))
    s += [text(c, yy, v, 14.5, 'start', j == 0, NAVY if j == 0 else '#222') for j, (c, v) in enumerate(zip(cols, q))]
s += [text(20, yy + 28, 'Unstable: synchronized cardioversion.', 14.5, 'start', True, RED),
      text(20, yy + 50, 'Stable: vagal maneuver, then adenosine, with the strip running.', 14.5, 'start', True)]
H = yy + 64
alt = 'SVT (AVNRT) in lead II. Sinus rhythm at 75 changes in one beat to a regular narrow rhythm at about 188 beats per minute, 8 small boxes from R to R. Enlarged side by side: in sinus the P wave comes before the QRS; in SVT there is no P wave in front, and a small upside-down P wave sits just after the QRS.'
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %.0f" width="100%%" role="img" aria-label="%s"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W, H, alt, ''.join(s))
open('svt.svg', 'w').write(svg)
print(len(svg), H)
