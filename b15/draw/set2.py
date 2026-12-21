# Ventricular, arrest, paced, WPW, cardioversion, potassium and pericarditis figures.
# Wording follows sections 22.2, 22.3, 22.37, 22.38, 22.40, 23.8, 23.19, 27.7, 33.4 and 33.5.
from figlib import *

def pvcs():
    f = Fig('Premature ventricular contractions (PVCs)', 'Lead II')
    s = Sig(); [s.beat(r) for r in (0.28, 1.08, 1.88, 3.48, 4.28, 5.08, 5.88)]; s.vent(2.36)
    f.head('One PVC', '6 seconds', gap=0)
    f.panel(s, up=19, down=8).lab(2.44, 15, 'PVC', 14.5, RED).br(1.88, 3.48, -6.2)
    f.note('Compensatory pause: the gap around the PVC is 2 normal beats long.')
    f.head('Sinus beat, then the PVC')
    p = f.panel(s, 1.64, 30, 17, 16, 7)
    p.lab(1.73, 2.1, 'P', 19).lab(1.88, 10.6, 'Narrow QRS', 15).lab(2.13, 3.5, 'T', 19)
    p.br(2.36, 2.52, 14.4, 'Early and wide, 0.16 s', RED, side='l', size=15).lab(2.645, -5.3, 'T points the other way', 14.5, RED, dx=-14)
    p.lab(2.27, 6.2, 'No P', 15, RED).lab(2.27, 5.1, 'before it', 15, RED)
    f.head('Bigeminy', 'Every other beat is a PVC')
    s = Sig()
    for i in range(4): s.beat(0.28 + 1.6 * i); s.vent(0.76 + 1.6 * i)
    p = f.panel(s, up=15); f.head('Trigeminy', 'Every third beat is a PVC')
    s = Sig()
    for i in range(3): s.beat(0.28 + 2.4 * i); s.beat(1.08 + 2.4 * i); s.vent(1.56 + 2.4 * i)
    f.panel(s, up=15); f.head('Couplet', '2 in a row')
    s = Sig(); [s.beat(r) for r in (0.28, 1.08, 1.88, 4.28, 5.08, 5.88)]; s.vent(2.36).vent(2.84)
    f.panel(s, up=15)
    f.y += 4; f.note('3 or more in a row is VT.', RED)
    f.note('Look for a cause: potassium, magnesium, oxygen, ischemia, lines.')
    f.save('pvcs', 'Premature ventricular contractions in lead II: an early, wide QRS with no P wave before it, a T wave in the opposite direction and a compensatory pause. Bigeminy, trigeminy and a couplet are shown below.')

def vt():
    f = Fig('Monomorphic ventricular tachycardia (VT)')
    s = Sig(); [s.vent(-0.2 + 0.36 * i, r=1.3, tw=-0.45, qt=0.36) for i in range(19)]
    p = f.panel(s, up=21); a = -0.2 + 0.36 * 4 + 0.0832
    p.br(a, a + 0.36, 16.2, '9 small boxes: 60 &#247; 0.36 s = about 167 beats/min', side='r')
    f.head('Enlarged: every beat has the same shape')
    p = f.panel(s, 1.12, 30, 17, 17, 7); on = -0.2 + 0.36 * 5
    p.br(on, on + 0.16, 15.4, 'Wide QRS 0.16 s', RED, side='r', size=15.5); p.dash(on, 15.4, 0).dash(on + 0.16, 15.4, 0)
    f.table((20, 200), ('Patient', 'First treatment'), [('No pulse', 'Defibrillate'), ('Pulse, unstable', 'Synchronized cardioversion'), ('Pulse, stable', 'Antiarrhythmic, with expert consultation')])
    f.note('Wide and regular is VT until proven otherwise.', RED).note('Over 30 seconds, or stopped sooner because unstable = sustained.')
    f.save('monomorphic-vt', 'Monomorphic ventricular tachycardia in lead II at about 167 beats per minute: regular, wide QRS complexes of 0.16 seconds, all the same shape.')

T0 = 2.50
def tors(t):
    if t < T0: return 0.0
    u = t - T0; ph = 2 * math.pi * u / 0.26; e = min(1, u / 0.12)
    twist = math.sin(math.pi * u / 1.56)
    amp = 0.20 + 0.92 * abs(twist)
    return e * (amp * (math.sin(ph) + 0.22 * math.sin(2 * ph + 0.6)) + 0.30 * twist)
def torsades():
    f = Fig('Torsades de pointes')
    s = Sig(tors); s.beat(0.32, qt=0.56, tw=0.34).beat(2.00, qt=0.66, tw=0.38); s.vent(0.94, r=1.2, tw=-0.35)
    # the run starts on the T wave of the beat after the pause
    p = f.panel(s, up=19, down=17)
    p.br(0.32, 1.01, -6.5, 'Short', below=True).br(1.035, 1.985, -6.5, 'Long', below=True).br(2.01, 2.55, -6.5, 'Short', below=True).lab(4.4, 15.4, 'QRS twists around the baseline', 14.5, RED)
    f.note('An early beat, a pause, then the run: short, long, short.').note('Run: 200 to 250 a minute. The QRS grows, shrinks and flips over.')
    f.head('Look at the QT before the run')
    y0 = f.y + 22
    for i, (nm, qt, c) in enumerate((('Normal QT 0.36 s', 0.36, NAVY), ('Long QT 0.56 s', 0.56, RED))):
        f.y = y0; x = 15 + i * 262.5; q = Sig().beat(0, qt=qt, tw=0.34)
        f.s.append(text(x + 124, y0 - 7, nm, 15.5, bold=True, fill=c))
        p = f.panel(q, -0.24, 20, 12.375, 12, 5, x=x, stay=i == 0); p.br(-0.04, qt - 0.04, -2.4, 'QT', c, below=True, size=16)
    f.table((20, 160, 335), ('QT before', 'Usual cause', 'First treatment'), [('Normal', 'Acute ischemia', 'Beta blocker, amiodarone'), ('Long (torsades)', 'Drugs, low K+, low Mg++', 'IV magnesium; stop the drug')])
    f.note('No pulse: defibrillate. Do not use the SYNC mode.', RED)
    f.save('torsades', 'Torsades de pointes in lead II: after a short interval, a long pause and a beat with a long QT, a fast wide rhythm starts with QRS complexes that grow, shrink and flip around the baseline. A normal QT of 0.36 seconds is compared with a long QT of 0.56 seconds.')

def vf(seed=22):
    r = random.Random(seed); pts = [(-0.3, 0)]; t = -0.3; sg = 1
    while t < 6.4: t += r.uniform(0.07, 0.15); pts.append((t, sg * r.uniform(0.10, 0.62))); sg = -sg
    return lambda x: through(x, pts)
def arrest():
    f = Fig('Cardiac arrest rhythms')
    f.head('Ventricular fibrillation (VF)', 'Shock', RED, gap=0); f.panel(Sig(vf()), up=9, down=9)
    f.note('Chaotic. No QRS you can identify.')
    f.head('Pulseless VT', 'Shock', RED); s = Sig(); [s.vent(-0.2 + 0.32 * i, r=1.2, tw=-0.45, qt=0.32) for i in range(21)]; f.panel(s, up=15, down=6)
    f.note('Wide and fast, and the patient has no pulse.')
    f.head('Asystole', 'No shock'); f.panel(Sig(lambda t: 0.018 * math.sin(1.1 * t) + 0.012 * math.sin(2.7 * t + 1)), up=6, down=6)
    f.note('Flat line. Confirm in 2 leads, and check the leads and the gain.')
    f.head('Pulseless electrical activity (PEA)', 'No shock'); s = Sig(); [s.beat(0.32 + 1.0 * i, qt=0.38) for i in range(6)]; f.panel(s, up=13)
    f.note('It can look like any organized rhythm. No pulse makes it PEA.', RED)
    f.table((20, 160), ('Rhythm', 'What to do'), [('VF, pulseless VT', 'Defibrillate now, high-quality CPR'), ('Asystole', 'CPR, epinephrine, treat reversible causes'), ('PEA', 'CPR, epinephrine, find and fix the cause (H&#8217;s and T&#8217;s)')])
    f.save('arrest-rhythms', 'Four cardiac arrest rhythms in lead II. Ventricular fibrillation is chaotic and pulseless ventricular tachycardia is wide and fast: both are shocked. Asystole is a flat line and pulseless electrical activity is an organized rhythm without a pulse: neither is shocked.')

def aivr():
    f = Fig('Slow ventricular rhythms')
    f.head('Idioventricular', '20 to 40', gap=0); s = Sig(); [s.vent(0.30 + 1.72 * i, r=1.0, tw=-0.32, qt=0.48) for i in range(4)]
    f.panel(s, up=16).br(0.3832, 2.1032, 12.6, '43 small boxes: 60 &#247; 1.72 s = about 35', side='r')
    f.head('Accelerated idioventricular (AIVR)', '40 to 100'); s = Sig(); [s.vent(0.20 + 0.8 * i, r=1.0, tw=-0.32, qt=0.46) for i in range(8)]
    f.panel(s, up=16).br(0.2832, 1.0832, 12.6, '4 large boxes: 300 &#247; 4 = 75', side='r')
    f.head('One beat, enlarged')
    p = f.panel(s, 0.76, 30, 17, 14, 6); p.br(1.0, 1.16, 11.8, 'Wide QRS 0.16 s', RED, side='r', size=15.5).lab(0.87, 1.0, 'No P wave', 15, RED).lab(1.31, -4.4, 'T', 19)
    f.table((20, 160, 260), ('Rhythm', 'Rate', 'What it usually means'), [('Idioventricular', '20 to 40', 'Escape: patient may be near arrest'), ('AIVR', '40 to 100', 'After reperfusion; usually benign'), ('VT', 'Over 100', 'Depends on pulse and stability')])
    f.note('Do not suppress AIVR. Assess perfusion.', RED)
    f.save('idioventricular-aivr', 'Two slow ventricular rhythms in lead II: idioventricular rhythm at about 35 and accelerated idioventricular rhythm at 75. Both are regular with a wide QRS and no P wave before it.')

def pacing():
    f = Fig('Pacing: working and not working')
    f.head('Capture', 'Every spike has a wide QRS and a broad T', gap=0); s = Sig(); [s.paced(0.24 + 0.8 * i) for i in range(8)]; f.panel(s, up=10, down=13)
    f.head('Failure to capture', 'Spikes with no QRS after them', RED); s = Sig()
    for e in (0.30, 2.30, 4.30): s.vent(e - 0.08, r=0.8, tw=-0.25, qt=0.46); s.spikes += [e + 0.8, e + 1.6]
    p = f.panel(s, up=12, down=7); [p.lab(t, -5.2, 'none', 14, RED) for t in s.spikes if t < 5.8]
    f.note('Only slow escape beats. Raise the output; check pads, lead, K+, acidosis.')
    f.head('Failure to sense (undersensing)', 'Spikes in the wrong place', RED); s = Sig(); [s.beat(0.30 + 0.84 * i, qt=0.40) for i in range(7)]; s.spikes = [round(0.40 + 0.88 * i, 2) for i in range(7)]
    p = f.panel(s, up=13, down=9); p.lab(3.2, -7.4, 'The spikes walk onto the T wave', 14.5, RED)
    f.note('The pacer ignores the patient&#8217;s own beats. Risk: R-on-T.')
    f.head('Oversensing', 'A pause with no spike', RED); s = Sig(); [s.paced(t) for t in (0.24, 1.04, 1.84, 4.24, 5.04, 5.84)]
    p = f.panel(s, up=10, down=13); p.br(2.34, 4.20, 2.6, 'No spike, no beat', RED)
    f.note('The device thinks the heart beat, so it does not pace.')
    f.y += 4; f.note('Spikes are not a pulse. Confirm capture at the femoral pulse.', RED)
    f.save('pacing', 'Four paced strips in lead II. Capture: every spike is followed by a wide QRS and a broad T wave. Failure to capture: spikes with no QRS after them. Undersensing: spikes land on the patient&#8217;s own beats and T waves. Oversensing: a long pause with no spike.')

def wpw():
    f = Fig('WPW pattern (pre-excitation)')
    w = lambda s, R: s.p(R - 0.18, d=0.09).shape(R, [(-0.08, 0), (-0.035, 0.24), (0, 1.0), (0.04, -0.10), (0.06, 0)]).t(R + 0.09, R + 0.30, -0.20)
    s = Sig(); [w(s, 0.28 + 0.8 * i) for i in range(8)]
    f.panel(s, up=12); f.head('Normal beat'); f.s.append(text(277.5, f.y - 10, 'WPW beat', 16, 'start', True, RED)); f.y += 4
    p = f.panel(Sig().beat(0), -0.24, 15, 16.5, 14, 7, stay=True); p.br(-0.20, -0.04, -3.0, 'PR 0.16 s', below=True, size=15).br(-0.04, 0.04, 11.8, '0.08 s', side='r', size=15).lab(-0.15, 2.1, 'P', 18).lab(0.24, 3.6, 'T', 18)
    q = Sig(); w(q, 0); p = f.panel(q, -0.24, 15, 16.5, 14, 7, x=277.5); p.br(-0.18, -0.08, -3.0, 'PR 0.10 s', RED, below=True, size=15).br(-0.08, 0.06, 11.8, '0.14 s', RED, side='r', size=15).lab(-0.135, 2.1, 'P', 18)
    p.dot(-0.105, 5.4, -0.052, 1.9).lab(-0.232, 6.8, 'Delta', 15, RED, 'start').lab(-0.232, 5.8, 'wave', 15, RED, 'start')
    f.table((20, 130, 300), ('Check', 'Normal', 'WPW'), [('PR', '0.12 to 0.20 s', 'Under 0.12 s'), ('QRS start', 'Sharp', 'Slurred: the delta wave'), ('QRS width', '0.06 to 0.10 s', 'Wide')])
    f.note('Flag it. If this patient goes into AF: no AV nodal blockers.', RED)
    f.save('wpw', 'WPW pattern in lead II beside a normal beat: the PR interval is short at 0.10 seconds, the QRS starts with a slurred upstroke called the delta wave, and the QRS is wide at 0.14 seconds.')

def cardioversion():
    import afib
    base = lambda t: through(t, afib.fw)
    R = [0.36]; [R.append(round(R[-1] + d, 2)) for d in (0.44, 0.60, 0.40, 0.52, 0.68, 0.44, 0.56, 0.40, 0.64, 0.48)]
    f = Fig('Synchronized cardioversion', 'AF, 6 seconds')
    tri = lambda p, t, mm, c: p.raw('<path d="M%.1f %.1fl-5.5 -9h11z" fill="%s"/>' % (p.X(t), p.Y(mm), c))
    def sig():
        s = Sig(base); [s.beat(r, pr=0, qt=0.30, tw=0.24) for r in R]; return s
    f.head('Correct: a sync marker on every QRS', gap=0); p = f.panel(sig(), up=16); [tri(p, r, 11.4, NAVY) for r in R]
    f.head('Wrong: markers on the T waves', c=RED); p = f.panel(sig(), up=16); [tri(p, r + 0.18, 4.2, RED) for r in R if r + 0.18 < 6]
    f.note('Do not shock. Choose a lead with a tall R wave and check again.', RED)
    f.head('Why the timing matters')
    q = Sig().beat(0, pr=0, qt=0.36, tw=0.30); K = 17
    f.y += 0; p = Panel(f, 15, f.y + 14 * K, K, -0.44)
    at = len(f.s); p = f.panel(q, -0.44, 30, K, 14, 4)
    f.s.insert(at + 1, '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity=".13"/>' % (p.X(0.12), p.Y(9), p.X(0.32) - p.X(0.12), 9 * K, RED))
    tri(p, 0, 10.6, NAVY); p.lab(-0.06, 11.3, 'The shock is timed', 15, NAVY, 'end').lab(-0.06, 10.2, 'to the R wave', 15, NAVY, 'end').lab(0.35, 7.6, 'Vulnerable period:', 15, RED, 'start').lab(0.35, 6.5, 'a shock here can', 15, RED, 'start').lab(0.35, 5.4, 'cause VF', 15, RED, 'start').lab(0.24, 3.6, 'T', 19)
    f.table((20, 300), ('Rhythm with a pulse', 'First energy (AHA 2025)'), [('AF or atrial flutter', '200 J'), ('Narrow regular (SVT)', '100 J'), ('Monomorphic VT', '100 J'), ('Polymorphic VT', 'Not synchronized: defibrillate')])
    f.note('Press SYNC again before every shock.', RED)
    f.save('synchronized-cardioversion', 'Synchronized cardioversion: sync markers belong on every QRS, not on the T waves. A shock on the T wave, the vulnerable period, can cause ventricular fibrillation.')

def potassium():
    f = Fig('Potassium and the ECG', 'Lead II, one beat each')
    k = 9; lo = lambda t: 0
    def low(s): return s.beat(0, qt=0.36, tw=0.09).hump(0.33, 0.17, 0.17).shape(0, [(0.04, 0), (0.09, -0.08), (0.13, -0.05), (0.18, 0)])
    def pk(s): return s.p(-0.20).qrs(0).t(0.13, 0.33, 0.95, 0.5)
    def flat(s): return s.p(-0.29, d=0.12, amp=0.05).qrs(0).t(0.12, 0.33, 0.95, 0.5)
    def wide(s): return s.shape(-0.10, [(0, 0), (0.08, 0.72), (0.13, -0.30), (0.20, 0.05), (0.32, 0.72), (0.46, 0)])
    sine = lambda t: 0.62 * math.sin(2 * math.pi * (t + 0.10) / 0.46)
    cells = [('Low K+', 'Flat T, U wave', low, NAVY), ('Normal', '3.5 to 5.0 mEq/L', lambda s: s.beat(0), NAVY), ('High K+: 1', 'Peaked T', pk, RED),
             ('High K+: 2', 'Flat P, long PR', flat, RED), ('High K+: 3', 'Wide QRS', wide, RED), ('High K+: 4', 'Sine wave', None, RED)]
    for row in (0, 1):
        y0 = f.y + (38 if row == 0 else 52)
        for i in range(3):
            a, b, fn, c = cells[row * 3 + i]; f.y = y0; x = 15 + i * 174
            s = Sig(sine) if fn is None else fn(Sig()); f.s += [text(x + 81, y0 - 24, a, 15.5, bold=True, fill=c), text(x + 81, y0 - 7, b, 14.5, fill='#222')]
            p = f.panel(s, -0.32, 21, 162 / 21, 13, 8, x=x, w=2.6, stay=i < 2)
            if a == 'Low K+': p.lab(0.415, 3.0, 'U', 16, NAVY)
            if b == 'Peaked T': p.lab(0.23, 10.2, 'T', 16, RED)
            if b == 'Flat P, long PR': p.br(-0.29, -0.04, -2.6, 'PR', RED, below=True)
            if b == 'Wide QRS': p.br(-0.10, 0.10, -4.4, '0.20 s', RED, below=True)
    f.y += 6; f.note('High K+ can move from peaked T waves to a sine wave to arrest.', RED)
    f.table((20, 110, 320), ('', 'What the ECG shows', 'First step'), [('Low', 'Flat T, U wave, ST depression', 'Replace K+; check magnesium'), ('High', 'Peaked T, then wide QRS', 'Calcium, then shift, remove')])
    f.note('Never give IV push potassium.', RED)
    f.save('potassium-ecg', 'Six single beats in lead II. Low potassium: flat T wave and a U wave. Normal. High potassium in order: peaked T wave, flat P wave with a long PR, wide QRS, and a sine wave.')

def pericarditis():
    f = Fig('Pericarditis or STEMI?', 'One beat each')
    y0 = f.y + 24; K = 16.5
    pc = Sig().p(-0.22).shape(0, [(-0.12, 0), (-0.09, -0.09), (-0.055, -0.09), (-0.04, 0)]).shape(0, [(-0.04, 0), (-0.025, -0.08), (0, 0.9), (0.035, 0.16), (0.09, 0.13), (0.23, 0.48), (0.34, 0)])
    st = Sig().p(-0.20).shape(0, [(-0.04, 0), (-0.025, -0.10), (0, 0.8), (0.03, 0.34), (0.15, 0.60), (0.36, 0)])
    for i, (n, s, c) in enumerate((('Pericarditis', pc, NAVY), ('STEMI', st, RED))):
        f.y = y0; x = 15 + 262.5 * i; f.s.append(text(x, y0 - 8, n, 16, 'start', True, c)); p = f.panel(s, -0.24, 15, K, 14, 6, x=x, stay=i == 0)
        if i == 0: p.lab(0.03, 12.4, 'Concave ST', 15, c, 'start').lab(0.03, 11.3, '(saddle shape)', 15, c, 'start').dot(0.14, 10.8, 0.105, 1.9, c).lab(-0.215, -3.5, 'PR depression', 15, c, 'start').dot(-0.09, -2.5, -0.075, -1.3, c)
        else: p.lab(0.06, 12.4, 'Convex or', 15, c, 'start').lab(0.06, 11.3, 'straight ST', 15, c, 'start').dot(0.14, 10.8, 0.11, 6.1, c)
    f.table((20, 140, 325), ('Check', 'Pericarditis', 'STEMI'), [('Where', 'Many territories', 'One territory'), ('ST depression', 'Only in aVR (and V1)', 'In the opposite leads'), ('PR depression', 'Common', 'Unusual'), ('Q waves', 'No', 'May develop')])
    f.note('Look at all 12 leads: widespread, or one territory?', RED)
    f.save('pericarditis-stemi', 'One beat of pericarditis beside one beat of STEMI. Pericarditis: PR depression and concave, saddle-shaped ST elevation across many territories. STEMI: convex or straight ST elevation in one territory.')

if __name__ == '__main__':
    for fn in (pvcs, vt, torsades, arrest, aivr, pacing, wpw, cardioversion, potassium, pericarditis): fn()
