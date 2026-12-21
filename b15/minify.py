"""Copy ../NAME.svg to svg/NAME.svg for the app: drop the embedded metadata, round coordinates to 0.1 unit (the figures are 540 wide)
and simplify the traces (max error 0.06 unit = under 0.01 mm on a phone).  usage: python3 minify.py"""
import re, glob, os
def num(v):
    t = ('%.1f' % v).rstrip('0').rstrip('.'); return '0' if t in ('-0', '') else t
def rdp(p, eps):
    keep = [False] * len(p); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop(); (x1, y1), (x2, y2) = p[a], p[b]; dx, dy = x2 - x1, y2 - y1; L = (dx * dx + dy * dy) ** .5 or 1e-9; m, k = 0, None
        for i in range(a + 1, b):
            d = abs(dy * (p[i][0] - x1) - dx * (p[i][1] - y1)) / L
            if d > m: m, k = d, i
        if m > eps: keep[k] = True; st += [(a, k), (k, b)]
    return [q for q, z in zip(p, keep) if z]
def path(m):
    d = m.group(2)
    if re.fullmatch(r'[ML\d\s.,-]+', d) and d.count('M') >= 1:
        out = []
        for sub in [x for x in d.split('M') if x.strip()]:
            n = [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', sub)]; p = list(zip(n[::2], n[1::2]))
            if len(p) > 3: p = rdp(p, .06)
            out.append('M' + 'L'.join(num(x) + ' ' + num(y) for x, y in p))
        d = ''.join(out)
    return m.group(1) + d + '"'
tot = 0
for f in sorted(glob.glob('../*.svg')):
    s = open(f, encoding='utf-8').read(); n0 = len(s)
    s = re.sub(r'<metadata.*?</metadata>', '', s, flags=re.S).replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
    s = re.sub(r'(\sd=")([^"]+)"', path, s)
    s = re.sub(r'(\s(?:x|y|x1|x2|y1|y2|cx|cy|r|rx|width|height)=")(-?\d+\.\d+)"', lambda m: m.group(1) + num(float(m.group(2))) + '"', s)
    s = s.strip(); assert s.startswith('<svg') and s.endswith('</svg>')
    open('svg/' + os.path.basename(f), 'w', encoding='utf-8').write(s); tot += len(s); print(os.path.basename(f), n0, len(s))
print('total', tot)
