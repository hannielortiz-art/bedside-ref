# ECG signs whose shape the app text did not describe. Shapes come from the sources in SOURCES.md.
from figlib import *
from set3 import cells

def bbb():
    f = Fig('Right or left bundle branch block?', 'One beat each'); k = 9.9; o = -0.07
    P = lambda: Sig().p(-0.24)
    r1 = P().shape(o, [(0, 0), (0.025, 0.22), (0.055, -0.32), (0.10, 0.78), (0.14, 0)]).t(0.10, 0.34, -0.24)
    r6 = P().shape(o, [(0, 0), (0.012, -0.08), (0.04, 0.95), (0.062, 0), (0.10, -0.32), (0.14, 0)]).t(0.13, 0.35, 0.24)
    l1 = P().shape(o, [(0, 0), (0.018, 0.10), (0.075, -1.15), (0.14, 0.12), (0.22, 0.20), (0.32, 0.46), (0.42, 0)])
    l6 = P().shape(o, [(0, 0), (0.045, 0.85), (0.075, 0.70), (0.10, 0.92), (0.14, -0.06), (0.21, -0.12), (0.31, -0.36), (0.41, 0)])
    w = lambda mm: lambda p: p.br(-0.07, 0.07, mm, '0.14 s', RED, side='r')
    f.head('Right (RBBB)', gap=0)
    cells(f, [('V1', 'Second R wave, taller and wider', r1, RED, lambda p: (w(10.6)(p), p.lab(-0.06, 3.3, 'r', 16, RED).lab(0.065, 8.4, 'R&#8217;', 16, RED), None)), ('V6', 'Wide S wave', r6, NAVY, lambda p: p.lab(0.035, -5.4, 'S', 16, RED))], 2, 25, k, 12, 7, first=36, gap=15)
    f.head('Left (LBBB)')
    cells(f, [('V1', 'Deep, wide, points down', l1, NAVY, w(7.4)), ('V6', 'Broad, notched R, no Q wave', l6, RED, lambda p: p.dot(0.20, 8.4, 0.02, 7.7).lab(0.22, 8.2, 'Notch', 14.5, RED, 'start').lab(0.24, -5.6, 'T goes the opposite way', 14.5, RED))], 2, 25, k, 11, 13, first=36, gap=15)
    f.table((20, 100, 315), ('Check', 'RBBB', 'LBBB'), [('QRS', '0.12 s or more', '0.12 s or more'), ('V1', 'rSR&#8217; pattern', 'Mostly negative'), ('I and V6', 'Wide S (over 0.04 s)', 'Broad, notched R; no Q')])
    f.note('New block in an anterior MI: complete block may follow. Pads on.', RED).note('A new LBBB alone is no longer treated as a STEMI.')
    f.save('bundle-branch-blocks', 'Right and left bundle branch block compared in V1 and V6. Right: a second, wider R wave in V1 and a wide S wave in V6. Left: a deep wide negative QRS in V1 and a broad notched R wave without a Q wave in V6. Both have a QRS of 0.14 seconds.')

def pair(f, items, up, down, t0=-0.24):
    """Two panels side by side, 0.6 s each, at the size of the main enlarged beats."""
    y0 = f.y + 24
    for i, (name, sig, c, fn) in enumerate(items):
        f.y = y0; x = 15 + 262.5 * i; f.s.append(text(x, y0 - 8, name, 16, 'start', True, c))
        p = f.panel(sig, t0, 15, 16.5, up, down, x=x, stay=i == 0)
        if fn: fn(p)
    return f

def brugada():
    f = Fig('Brugada pattern (type 1)', 'V1 or V2, one beat each')
    n = Sig().p(-0.20, amp=0.10).shape(0, [(-0.04, 0), (-0.018, 0.25), (0.012, -0.75), (0.04, 0)]).t(0.10, 0.32, 0.20)
    b = Sig().p(-0.20, amp=0.10).shape(0, [(-0.04, 0), (-0.02, 0.22), (0.005, -0.38), (0.045, 0.40), (0.24, -0.28), (0.35, 0)])
    pair(f, [('Normal', n, NAVY, lambda p: p.lab(0.232, 2.6, 'T', 18)),
             ('Brugada', b, RED, lambda p: p.dot(0.15, 6.9, 0.052, 4.5).lab(-0.02, 7.4, 'ST up 2 mm or more', 15, RED, 'start').lab(0.24, -4.3, 'T inverted', 15, RED))], 9, 9)
    f.table((20, 160), ('Check', 'What you see'), [('Where', 'V1 and V2, sometimes V3'), ('ST', 'Starts high, then curves down (coved)'), ('T wave', 'Inverted')])
    f.note('Fever and some drugs, such as sodium channel blockers,').note('can bring it out.')
    f.note('Linked to fainting and sudden death: report it.', RED)
    f.save('brugada', 'Normal beat in V1 or V2 beside the type 1 Brugada pattern: the ST segment starts at least 2 mm high and curves down into an inverted T wave.')

def epsilon():
    f = Fig('Epsilon wave', 'V1, one beat each')
    q = [(-0.04, 0), (-0.018, 0.25), (0.012, -0.80), (0.045, 0)]
    n = Sig().p(-0.20, amp=0.10).shape(0, q).t(0.12, 0.32, 0.14)
    e = Sig().p(-0.20, amp=0.10).shape(0, q).hump(0.055, 0.045, 0.13, 1.4).t(0.13, 0.34, -0.32)
    pair(f, [('Normal', n, NAVY, lambda p: p.lab(0.24, 2.1, 'T', 18)),
             ('Epsilon wave', e, RED, lambda p: p.dot(0.13, 5.2, 0.079, 1.9).lab(0.03, 5.8, 'Small extra wave', 15, RED, 'start').lab(0.255, -4.6, 'T inverted', 15, RED))], 8, 10)
    f.note('A tiny wave after the QRS and before the T wave, in V1 to V3.')
    f.note('Think ARVC: a disease of the right ventricle that can cause VT.').note('Clue: a young athlete with fainting or VT of LBBB shape.', RED)
    f.save('epsilon-wave', 'Normal beat in V1 beside a beat with an epsilon wave: a tiny extra wave after the QRS and before an inverted T wave, a sign of arrhythmogenic right ventricular cardiomyopathy.')

def osborn():
    f = Fig('Osborn (J) wave: think hypothermia', 'One beat')
    s = Sig().p(-0.24).shape(0, [(-0.04, 0), (-0.025, -0.08), (0, 0.95), (0.03, 0.12), (0.06, 0.42), (0.12, 0)]).t(0.24, 0.48, 0.22)
    p = f.panel(s, -0.32, 30, 17, 13, 4); p.dot(0.20, 7.2, 0.072, 4.7).lab(0.21, 7.2, 'Hump where the QRS meets the ST', 15, RED, 'start').lab(-0.19, 2.1, 'P', 18).lab(0, 10.1, 'R', 18).lab(0.385, 2.9, 'T', 18)
    f.note('Look in the inferior leads (II, III, aVF) and the lateral chest leads.').note('Also reported with high calcium and brain injury.')
    f.note('Handle a hypothermic patient gently: movement can cause VF.', RED)
    f.save('osborn-wave', 'Osborn or J wave: a dome-shaped hump where the QRS meets the ST segment, seen in hypothermia.')

def s1q3t3():
    f = Fig('S1Q3T3: think pulmonary embolism', 'One beat each')
    l1 = Sig().p(-0.20).shape(0, [(-0.04, 0), (0, 0.60), (0.035, -0.42), (0.06, 0)]).t(0.14, 0.32, 0.18)
    l3 = Sig().p(-0.21).shape(0, [(-0.05, 0), (-0.028, -0.34), (-0.004, 0), (0.015, 0.55), (0.045, 0)]).t(0.12, 0.32, -0.24)
    pair(f, [('Lead I', l1, NAVY, lambda p: p.lab(0.035, -5.5, 'S wave', 16, RED)), ('Lead III', l3, NAVY, lambda p: p.lab(-0.028, -4.7, 'Q wave', 16, RED).lab(0.245, -3.7, 'T inverted', 16, RED))], 8, 7)
    f.note('S wave in I, Q wave in III, inverted T wave in III.')
    f.note('Famous but uncommon. Its absence does not rule out PE.', RED).note('Sinus tachycardia is the classic finding.')
    f.save('s1q3t3', 'S1Q3T3: an S wave in lead I, and a Q wave and an inverted T wave in lead III, a pattern sometimes seen in pulmonary embolism.')

def alternans():
    f = Fig('Electrical alternans: think tamponade')
    s = Sig(); [s.beat(0.28 + 0.56 * i, pr=0.14, qt=0.32, tw=0.12, r=0.62 if i % 2 == 0 else 0.30) for i in range(11)]
    p = f.panel(s, up=11, down=5); [p.lab(0.28 + 0.56 * i, 7.6 if i % 2 == 0 else 4.4, 'tall' if i % 2 == 0 else 'short', 14, RED) for i in range(4)]
    f.head('Enlarged'); p = f.panel(s, 0.08, 30, 17, 9, 4); p.lab(0.28, 7.0, 'Tall', 16, RED).lab(0.84, 3.9, 'Short', 16, RED)
    f.note('QRS size alternates as the heart swings in fluid.').note('Specific but not sensitive. Low voltage is also seen.').note('Echo is the diagnostic test: advocate for one at the bedside.', RED)
    f.save('electrical-alternans', 'Electrical alternans in lead II: the QRS height alternates tall and short from beat to beat, a sign of a large pericardial effusion or tamponade.')

if __name__ == '__main__':
    for fn in (bbb, brugada, epsilon, osborn, s1q3t3, alternans): fn()
