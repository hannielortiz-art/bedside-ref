# MI leads and shapes, STEMI equivalents, Sgarbossa, and the less common strips.
# Wording follows sections 22.10, 22.12, 22.33 to 22.39 and 22.43.
from figlib import *
from set2 import vf

def cells(f, items, cols, mm, k, up, down, t0=-0.32, gap=12, first=38, step=54):
    """Grid of single-beat panels: (title, subtitle, Sig, color, annotate(panel) or None)."""
    cw = mm * k
    for n in range(0, len(items), cols):
        y0 = f.y + (first if n == 0 else step)
        for i, (a, b, s, c, fn) in enumerate(items[n:n + cols]):
            f.y = y0; x = 15 + i * (cw + gap)
            f.s += [text(x + cw / 2, y0 - 24, a, 15.5, bold=True, fill=c), text(x + cw / 2, y0 - 7, b, 14.5, fill='#222')]
            p = f.panel(s, t0, mm, k, up, down, x=x, w=2.6, stay=True)
            if fn: fn(p)
        f.y = y0 + (up + down) * k
    return f

def mi_leads():
    f = Fig('12-lead ECG: which wall, which artery', None)
    G = [('I', 'L'), ('aVR', ''), ('V1', 'S'), ('V4', 'A'), ('II', 'I'), ('aVL', 'L'), ('V2', 'S'), ('V5', 'L'), ('III', 'I'), ('aVF', 'I'), ('V3', 'A'), ('V6', 'L')]
    C = {'I': ('Inferior', '#d9e7f2'), 'L': ('Lateral', '#e3eedb'), 'S': ('Septal', '#f6e3c9'), 'A': ('Anterior', '#f3d3d0'), '': ('', '#f4f5f7')}
    w, h = 127.5, 54
    def box(x, y, w, a, b, fill): f.s.extend(['<rect x="%.1f" y="%.1f" width="%.1f" height="%g" fill="%s" stroke="%s" stroke-width="1.2"/>' % (x, y, w, h, fill, NAVY), text(x + w / 2, y + 23, a, 18, bold=True), text(x + w / 2, y + 43, b, 14.5, fill='#222')])
    for i, (lead, t) in enumerate(G): box(15 + (i % 4) * w, f.y + (i // 4) * h, w, lead, *C[t])
    f.y += 3 * h; f.head('Extra leads you may be asked for')
    box(15, f.y, 249, 'V7 to V9', 'Posterior', '#e6dff0'); box(276, f.y, 249, 'V4R', 'Right ventricle', '#e6dff0'); f.y += h
    f.table((20, 105, 218, 365), ('Wall', 'ST up in', 'Mirror change in', 'Usual artery'), [('Septal', 'V1, V2', 'None typical', 'LAD'), ('Anterior', 'V3, V4', 'II, III, aVF', 'LAD'), ('Lateral', 'I, aVL, V5, V6', 'II, III, aVF', 'Circumflex or diagonal'),
            ('Inferior', 'II, III, aVF', 'I, aVL', 'RCA in about 80%'), ('Posterior', 'V7 to V9', 'V1 to V3', 'RCA or circumflex'), ('Right', 'V4R', 'None typical', 'Proximal RCA')], size=14.2)
    f.note('Inferior STEMI: get V4R before anyone gives nitroglycerin.', RED).note('ST depression in V1 to V3: think posterior, ask for V7 to V9.', RED)
    f.save('mi-leads', '12-lead map. Septal V1 and V2, anterior V3 and V4, lateral I, aVL, V5 and V6, inferior II, III and aVF. Posterior is seen in V7 to V9 and the right ventricle in V4R. The table gives the mirror changes and the usual artery for each wall.')

def st_shapes():
    f = Fig('ST, T and Q wave changes', 'One beat each'); P = lambda: Sig().p(-0.20)
    ste = P().shape(0, [(-0.04, 0), (-0.025, -0.08), (0, 0.85), (0.04, 0.25), (0.20, 0.52), (0.34, 0)])
    std = P().shape(0, [(-0.04, 0), (-0.025, -0.08), (0, 1.0), (0.032, -0.24), (0.045, -0.17), (0.15, -0.17), (0.24, 0.10), (0.32, 0)])
    hyp = P().shape(0, [(-0.04, 0), (-0.025, -0.06), (0, 0.55), (0.035, 0.03), (0.06, 0.04), (0.21, 0.95), (0.40, 0)])
    q = Sig().p(-0.23).shape(0, [(-0.07, 0), (-0.042, -0.42), (-0.012, 0), (0.012, 0.62), (0.05, 0)]).t(0.12, 0.32, 0.22)
    J = lambda mm: lambda p: p.dot(0.13 if mm > 0 else 0.10, 7.6 if mm > 0 else -5.0, 0.045, mm + (0.7 if mm > 0 else -0.7)).lab(0.15 if mm > 0 else 0.10, 8.2 if mm > 0 else -6.4, 'J point', 14.5, RED)
    cells(f, [('Normal', 'ST on the baseline', Sig().beat(0), NAVY, None), ('ST elevation', '1 mm or more', ste, RED, J(2.5)), ('ST depression', '0.5 mm or more', std, RED, J(-1.7)),
              ('T inversion', 'Over 1 mm', Sig().beat(0, tw=-0.30), RED, None), ('Hyperacute T', 'Broad, tall, bulky', hyp, RED, None), ('Pathologic Q', '0.04 s or wider', q, RED, lambda p: p.br(-0.07, -0.012, -5.1, 'Q', RED, below=True, size=16))],
          3, 21, 162 / 21, 13, 8)
    f.y += 6; f.table((20, 160), ('Change', 'What it means'), [('ST elevation', 'Injury. STEMI needs 2 contiguous leads'), ('ST depression', 'Ischemia, or the mirror of a STEMI'), ('T inversion', 'Ischemia'), ('Hyperacute T', 'Can be the first minutes: repeat the ECG'), ('Pathologic Q', 'Muscle with no electrical activity')])
    f.note('V2 and V3 need more: 2 mm (men 40+), 2.5 mm (men under 40),').note('1.5 mm (women).')
    f.save('st-t-q-changes', 'Six single beats: normal, ST elevation, ST depression, T wave inversion, a broad tall hyperacute T wave, and a pathologic Q wave at least 0.04 seconds wide.')

def equivalents():
    f = Fig('Hidden heart attacks (STEMI equivalents)', None); k = 9.9
    P = lambda: Sig().p(-0.20)
    pv = P().shape(0, [(-0.04, 0), (0, 1.15), (0.035, -0.22), (0.12, -0.20), (0.24, 0.45), (0.36, 0)])
    p8 = P().shape(0, [(-0.04, 0), (-0.02, -0.16), (0.005, 0.42), (0.035, 0.11), (0.12, 0.13), (0.21, 0.24), (0.34, 0)])
    dw = P().shape(0, [(-0.04, 0), (-0.005, 0.70), (0.03, -0.35), (0.05, -0.24), (0.10, -0.08), (0.22, 0.95), (0.35, 0)])
    wa = P().shape(0, [(-0.04, 0), (-0.018, 0.30), (0.015, -0.75), (0.04, 0), (0.12, 0.02), (0.20, 0.26), (0.28, -0.26), (0.38, 0)])
    wb = P().shape(0, [(-0.04, 0), (-0.018, 0.30), (0.015, -0.75), (0.04, 0), (0.12, 0), (0.25, -0.65), (0.39, 0)])
    lb = lambda t1, m1, s1, t2, m2: lambda p: p.dot(t1, m1 + (-0.9 if m1 > m2 else 0.9), t2, m2).lab(t1, m1 + (0.25 if m1 > m2 else -0.9), s1, 14.5, RED)
    f.head('Posterior MI: the mirror image', gap=0)
    cells(f, [('What you see: V1 to V3', 'Tall R, ST down, T up', pv, NAVY, lb(0.20, -5.2, 'ST depression', 0.09, -2.7)), ('What V7 to V9 show', 'ST up, 0.5 mm is enough', p8, RED, lb(0.20, 7.4, 'ST elevation', 0.08, 1.9))], 2, 25, k, 13, 7, first=36, gap=15)
    f.head('Blocked LAD without ST elevation')
    cells(f, [('de Winter', 'V1 to V6', dw, RED, lambda p: (lb(0.24, -5.2, 'ST slopes up from below', 0.07, -2.6)(p), p.lab(0.43, 9.0, 'Tall T', 14.5, RED)))], 2, 25, k, 13, 7, first=36, gap=15)
    y = f.y - 20 * k; x = 292
    for i, t in enumerate(('Treat as a STEMI:', 'call the cath lab team.', '', 'It can look like high', 'potassium at first glance.')): f.s.append(text(x, y + 60 + 22 * i, t, 15.5, 'start', i < 2, RED if i < 2 else '#222'))
    f.head('Wellens: a warning, seen when pain-free')
    cells(f, [('Biphasic T', 'V2 and V3', wa, RED, lb(0.42, 7.0, 'Up, then down', 0.25, 1.6)), ('Deep inverted T', 'V2 and V3', wb, RED, None)], 2, 25, k, 9, 9, first=36, gap=15)
    f.y += 4; f.note('Tight narrowing high in the LAD. It is open now and may close.').note('If pain returns: 12-lead immediately.', RED)
    f.save('stemi-equivalents', 'STEMI equivalents. Posterior MI shows ST depression, tall R waves and upright T waves in V1 to V3, with ST elevation in V7 to V9. De Winter pattern: upsloping ST depression with tall symmetric T waves. Wellens pattern: biphasic or deeply inverted T waves in V2 and V3 when pain-free.')

def sgarbossa():
    f = Fig('LBBB and MI: Sgarbossa criteria', 'One beat each'); k = 9.9; w = 0.14; o = -0.07
    neg = lambda S, j, T: Sig().p(-0.24).shape(o, [(0, 0), (0.02, 0.06), (0.075, S), (w, j), (w + 0.07, j + 0.06), (w + 0.17, T), (w + 0.28, 0)])
    pos = Sig().p(-0.24).shape(o, [(0, 0), (0.045, 0.72), (0.075, 0.62), (0.10, 0.80), (w, 0.20), (w + 0.07, 0.24), (w + 0.17, 0.42), (w + 0.28, 0)])
    dep = Sig().p(-0.24).shape(o, [(0, 0), (0.02, 0.06), (0.075, -1.0), (w, -0.20), (w + 0.09, -0.20), (w + 0.17, 0.15), (w + 0.28, 0)])
    cells(f, [('Expected in LBBB', 'ST goes the opposite way', neg(-1.35, 0.15, 0.48), NAVY, lambda p: p.lab(0.31, -5.5, 'QRS down, ST up', 14.5)), ('ST up, same way as QRS', '1 mm or more: 5 points', pos, RED, lambda p: p.dot(0.22, 6.6, 0.09, 2.7).lab(0.24, 7.0, 'QRS up, ST up', 14.5, RED)),
              ('ST down in V1, V2 or V3', '1 mm or more: 3 points', dep, RED, lambda p: p.dot(0.22, -5.6, 0.12, -2.6).lab(0.27, -7.1, 'QRS down, ST down', 14.5, RED)), ('ST up, opposite, too big', '5 mm or more: 2 points', neg(-1.35, 0.56, 0.86), RED, lambda p: p.dot(0.30, -4.0, 0.09, 5.0).lab(0.31, -5.5, 'QRS down, ST far up', 14.5, RED))],
          2, 25, k, 10, 14, gap=15)
    f.y += 4; f.note('Original: 3 points or more is positive.')
    f.note('Modified (Smith): any 1 is positive. For the last one, use ST height at').note('least 25% of the S wave depth in place of 5 mm.')
    f.note('A new LBBB alone is no longer treated as a STEMI.', RED)
    f.save('sgarbossa', 'Left bundle branch block with one beat of each pattern: the expected opposite ST change, then the three Sgarbossa criteria: ST elevation in the same direction as the QRS, ST depression in V1 to V3 in the same direction as the QRS, and excessive opposite ST elevation.')

def preexcited():
    RR = [.24, .28, .22, .32, .24, .26, .22, .36, .24, .28, .24, .30, .22, .26, .34, .24, .22, .28, .24, .32, .26]
    W = [.14, .10, .15, .16, .08, .14, .12, .15, .16, .10, .14, .15, .13, .08, .16, .14, .12, .15, .10, .16, .14, .13]
    H = [1.1, .85, 1.25, 1.3, .8, 1.05, 1.0, 1.3, 1.2, .85, 1.1, 1.25, 1.0, .8, 1.3, 1.1, .95, 1.2, .9, 1.3, 1.1, 1.0]
    on = [0.14]; [on.append(round(on[-1] + d, 2)) for d in RR]; s = Sig()
    for i, (o, w, h) in enumerate(zip(on, W, H)):
        nx = on[i + 1] if i + 1 < len(on) else o + 0.3
        s.shape(o, [(0, 0), (w * 0.38, h * (0.28 if w > 0.09 else 0.12)), (w * 0.62, h), (w, -0.12), (min(w + 0.05, nx - o - 0.03), -0.26), (nx - o, 0)])
    f = Fig('AF with WPW (pre-excited AF)')
    f.panel(s, up=15, down=5); f.note('Very fast: %d QRS in 6 seconds &#215; 10 = about %d beats/min.' % (len(on), 10 * len(on)))
    f.head('Enlarged: every QRS is a little different')
    a = 5; p = f.panel(s, on[a] - 0.06 - 0.0, 30, 17, 16, 5)
    for i in range(a, a + 4): p.br(on[i], on[i] + W[i], 14.1, '%.2f s' % W[i], RED if W[i] > 0.1 else NAVY)
    f.table((20, 165), ('Check', 'What you see'), [('Rhythm', 'Irregular, often over 200'), ('QRS', 'Wide, and the shape and width keep changing'), ('Unstable', 'Synchronized cardioversion'), ('Stable', 'Procainamide or ibutilide')])
    f.note('No adenosine, beta blocker, diltiazem, verapamil, digoxin', RED).note('or IV amiodarone. It can turn into VF.', RED)
    f.save('pre-excited-af', 'Atrial fibrillation with WPW in lead II at about 220 beats per minute: irregular, very fast, with wide QRS complexes whose width and shape change from beat to beat.')

def atrial_tach():
    f = Fig('Focal atrial tachycardia'); f.head('Every P conducts, 150', gap=0)
    s = Sig(); [s.beat(0.20 + 0.40 * i, pr=0.12, qt=0.26, tw=0.18, kind='inv') for i in range(15)]
    p = f.panel(s, up=16, down=7); p.br(0.60, 1.00, 12.9, '2 large boxes: 300 &#247; 2 = 150 beats/min', side='r'); [p.lab(0.09 + 0.40 * i, -5.2, 'P', 14, NAVY) for i in range(15)]
    f.note('The same odd-shaped P wave before every QRS.')
    f.head('With AV block: think digoxin toxicity', c=RED)
    s = Sig(); on = [0.06 + 0.36 * i for i in range(17)]; C = (0, 2, 4, 7, 9, 11, 14, 16)
    for i, o in enumerate(on):
        s.p(o, 'inv', d=0.09)
        if i in C: s.qrs(o + 0.18).t(o + 0.24, o + 0.44, 0.16)
    p = f.panel(s, up=13, down=7); [p.lab(o + 0.045, -5.2, 'P', 14, NAVY if i in C else RED) for i, o in enumerate(on) if o < 5.85]
    f.note('P waves march at about 167. The red ones have no QRS.')
    f.table((20, 150), ('Check', 'What to look for'), [('Drips and lines', 'Inotropes; a catheter tip in the atrium'), ('Labs', 'Potassium, magnesium, digoxin level'), ('Oxygen', 'Hypoxia')])
    f.save('focal-atrial-tachycardia', 'Focal atrial tachycardia in lead II at 150 beats per minute with the same inverted P wave before every QRS. Below, atrial tachycardia with AV block: P waves at about 167 with only some conducted, a sign of digoxin toxicity.')

def pause():
    import afib
    R = [0.20, 0.62, 0.94, 1.46, 1.80]; off = 2.20
    s = Sig(lambda t: through(t, afib.fw) * (1 if t < off else max(0, 1 - (t - off) / 0.05)))
    for r in R: s.beat(r, pr=0, qt=0.28, tw=0.22)
    s.beat(5.00, qt=0.40)
    f = Fig('Tachy-brady: the pause after AF stops'); p = f.panel(s, up=17); p.br(1.80, 5.00, 12.4, '3.2 seconds with no beat', RED).lab(0.9, 12.6, 'Fast AF', 14.5).lab(5.0, 12.6, '', 14.5)
    f.note('AF stops, and the sinus node takes seconds to wake up.')
    f.head('Report'); f.note('&#8226; The length of the pause in seconds.').note('&#8226; What happened just before: AF ending, suctioning, a dose of metoprolol.').note('&#8226; Any symptoms. The patient may faint during the pause.').note('Print the strip.', RED)
    f.save('tachy-brady-pause', 'Tachy-brady in lead II: fast atrial fibrillation stops, there is a 3.2 second pause with no beat, and then a sinus beat.')

def r_on_t():
    v = vf(7); T = 2.28
    s = Sig(lambda t: 0 if t < T else v(t) * min(1, (t - T) / 0.25))
    for r in (0.28, 1.08, 1.88): s.beat(r)
    s.shape(2.12, [(0, 0), (0.06, 0.55), (0.09, 1.05), (0.17, 0)])
    f = Fig('R-on-T: how one beat can start VF'); p = f.panel(s, up=17, down=8); p.lab(2.10, 14.9, 'PVC on the T wave', 14.5, RED).lab(4.3, 9.4, 'VF', 16, RED)
    f.head('Enlarged'); p = f.panel(s, 1.60, 30, 17, 16, 7, x=15)
    f.s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity=".13"/>' % (p.X(2.00), p.Y(6), p.X(2.20) - p.X(2.00), 6 * 17, RED))
    p.lab(1.69, 2.1, 'P', 19).lab(1.88, 10.6, 'R', 19).lab(2.09, 4.4, 'T', 19).lab(2.07, 14.9, 'The PVC lands on the T wave,', 15, RED).lab(2.07, 13.7, 'the vulnerable period', 15, RED).lab(2.64, 7.6, 'VF', 20, RED)
    f.table((20, 230), ('What can land on the T wave', 'How it is prevented'), [('A PVC', 'Fix K+, Mg++, oxygen, ischemia'), ('A pacing spike', 'Report undersensing at once'), ('An unsynchronized shock', 'SYNC on, marker on the QRS')])
    f.save('r-on-t', 'R-on-T in lead II: after two sinus beats a premature ventricular beat lands on the T wave, the vulnerable period, and ventricular fibrillation starts.')

if __name__ == '__main__':
    for fn in (mi_leads, st_shapes, equivalents, sgarbossa, preexcited, atrial_tach, pause, r_on_t): fn()
