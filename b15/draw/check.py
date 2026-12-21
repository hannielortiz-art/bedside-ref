# Reads each finished SVG back and prints R-to-R spacing in small boxes, so labels can be checked against the drawing.
import re, sys
for f in sys.argv[1:]:
    s = open(f + '.svg').read(); print('==', f)
    ks = [(float(b), float(m)) for b, m in re.findall(r'<rect x="[\d.]+" y="[\d.]+" width="([\d.]+)" height="([\d.]+)" fill="#fffafa"/>', s)]
    for (w, _), (d, tw) in zip(ks, re.findall(r'<path d="M([^"]+)" stroke="#111" stroke-width="([\d.]+)" fill', s)):
        if w < 480: continue
        p = [(float(a), -float(b)) for a, b in re.findall(r'([\d.]+) ([\d.-]+)', d)]
        k = {'1.7': 3.4, '2.2': 6.8, '2.8': 12.75, '3.2': 17, '3.4': 20}[tw]; base = sorted(v for _, v in p)[len(p) // 2]
        top = max(v for _, v in p); R = [p[i][0] / k for i in range(1, len(p) - 1) if p[i][1] > p[i-1][1] and p[i][1] >= p[i+1][1] and (p[i][1] - base) > 0.55 * (top - base)]
        print('  k=%s peaks %d  RR small boxes: %s' % (k, len(R), ' '.join('%.1f' % (b - a) for a, b in zip(R, R[1:]))))
