from ecglib import *
RR, PR, QRS, QT = 0.80, 0.16, 0.08, 0.36
Rs = [0.2 + RR * i for i in range(-1, 9)]
fn = lambda t: next((sinus_beat(t - r, PR, QRS, QT) for r in Rs if -0.22 <= t - r < RR - 0.22), 0.0)
W = 540; s = []
# 1. six-second strip
s += [text(15, 22, 'Normal sinus rhythm', 19, 'start', True), text(525, 22, 'Lead II, 6 seconds', 14, 'end', fill=GRAY)]
k = 3.4; x = 15; y = 96
s += [grid(x, y, 150, 15, 5, k), trace(fn, 0, 6, x, y, k, 1.7)]
X = lambda t: x + t * 25 * k
ry = y - 12.6 * k
s += [span(X(Rs[2]), X(Rs[3]), ry, 5), text(X(Rs[3]) + 9, ry + 5, '4 large boxes: 300 &#247; 4 = 75 beats/min', 14.5, 'start', True, halo=True)]
# 2. one beat, enlarged
s.append(text(15, 146, 'One beat, enlarged', 16, 'start', True))
K = 20; bx = 20; by = 158 + 14 * K; t0 = -0.40
B = lambda t: bx + (t - t0) * 25 * K
Y = lambda mm: by - mm * K
s += [grid(bx, by, 25, 14, 7, K), trace(lambda t: fn(Rs[2] + t), t0, t0 + 1.0, bx, by, K, 3.4)]
on, off = -QRS / 2, QRS / 2; ps = on - PR; te = on + QT
guide = lambda t, a, b: '<path d="M%.2f %.2fV%.2f" stroke="%s" stroke-width="1.3" stroke-dasharray="4 4"/>' % (B(t), Y(a), Y(b), NAVY)
s += [guide(ps, 0, -2.9), guide(on, 0, -5.3), guide(te, 0, -5.3)]
s += [span(B(ps), B(on), Y(-2.9)), text((B(ps) + B(on)) / 2, Y(-2.9) + 21, 'PR 0.16 s', 15.5, bold=True, halo=True)]
s += [span(B(on), B(te), Y(-5.3)), text((B(on) + B(te)) / 2, Y(-5.3) + 21, 'QT 0.36 s', 15.5, bold=True, halo=True)]
s += [guide(on, 12.3, 0), guide(off, 12.3, 0), span(B(on), B(off), Y(12.3)), text(B(off) + 9, Y(12.3) + 5, 'QRS 0.08 s', 15.5, 'start', True, halo=True)]
s += [text(B(ps + 0.05), Y(2.1), 'P', 20, bold=True, halo=True), text(B(on) - 7, Y(-1.35), 'Q', 17, 'end', True, halo=True), text(B(0), Y(10.45), 'R', 20, bold=True, halo=True) ,
      text(B(off) - 3, Y(-2.9), 'S', 17, 'start', True, halo=True), text(B(te - 0.08), Y(3.6), 'T', 20, bold=True, halo=True), text(B(0.08), Y(0.55), 'ST', 15, bold=True, halo=True)]
# box key, on the grid itself
kx, ky = B(0.40), Y(10)
s += ['<rect x="%.2f" y="%.2f" width="%g" height="%g" fill="none" stroke="%s" stroke-width="2.4"/>' % (kx, ky, 5 * K, 5 * K, NAVY),
      '<rect x="%.2f" y="%.2f" width="%g" height="%g" fill="%s"/>' % (kx, ky + 4 * K, K, K, NAVY),
      text(kx + 2.5 * K, ky - 8, 'Large box 0.20 s', 14, bold=True, halo=True), text(kx + 2.5 * K, ky + 5 * K + 18, 'Small box 0.04 s', 14, bold=True, halo=True)]
# 3. checklist
ty = by + 7 * K + 30; cols = (20, 130, 330)
s += [text(cols[0], ty, 'Check', 14.5, 'start', True), text(cols[1], ty, 'This strip', 14.5, 'start', True), text(cols[2], ty, 'Normal', 14.5, 'start', True)]
rows = [('Rate', '75 beats/min', '60 to 100'), ('Rhythm', 'Regular', 'Regular'), ('P wave', '1 before every QRS', '1 before every QRS'),
        ('PR interval', '0.16 s (4 small boxes)', '0.12 to 0.20 s'), ('QRS', '0.08 s (2 small boxes)', '0.06 to 0.10 s'), ('QT', '0.36 s (9 small boxes)', 'Under half of R to R')]
for i, r in enumerate(rows):
    yy = ty + 24 * (i + 1)
    s.append('<path d="M15 %.1fH525" stroke="#c9d3dc" stroke-width="1"/>' % (yy - 17))
    s += [text(c, yy, v, 14.5, 'start', j == 0, NAVY if j == 0 else '#222') for j, (c, v) in enumerate(zip(cols, r))]
H = ty + 24 * 6 + 12
alt = 'Normal sinus rhythm in lead II at 75 beats per minute: regular, one P wave before every QRS, PR 0.16 seconds, QRS 0.08 seconds, QT 0.36 seconds. One beat is enlarged with P, Q, R, S, ST and T labeled.'
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %.0f" width="100%%" role="img" aria-label="%s"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W, H, alt, ''.join(s))
open('normal-sinus-rhythm.svg', 'w').write(svg)
print(len(svg), H)
