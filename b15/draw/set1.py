# Sinus, atrial, junctional and AV block figures. Wording follows sections 22.1, 22.2, 22.36, 22.37 and 22.39.
from figlib import *

def sinus_family():
    f = Fig('Sinus rhythms: slow, fast, varying')
    f.head('Sinus bradycardia, 50', gap=0)
    s = Sig(); [s.beat(0.32 + 1.2 * i, qt=0.40) for i in range(6)]
    f.panel(s, up=16).br(0.32, 1.52, 12.9, '6 large boxes: 300 &#247; 6 = 50 beats/min', side='r')
    f.head('Sinus tachycardia, 125')
    s = Sig(); [s.beat(0.24 + 0.48 * i, pr=0.14, qt=0.30, tw=0.25) for i in range(-1, 14)]
    f.panel(s, up=16).br(0.24, 0.72, 12.9, '12 small boxes: 60 &#247; 0.48 s = 125 beats/min', side='r')
    f.head('Sinus arrhythmia')
    R = [0.24]; [R.append(R[-1] + d) for d in (0.68, 0.72, 0.84, 0.96, 1.00, 0.84, 0.68)]
    s = Sig(); [s.beat(r) for r in R]
    p = f.panel(s, up=19)
    for a, b in zip(R, R[1:]): p.br(a + 0.015, b - 0.015, 12.2, '%d' % round((b - a) / 0.04))
    f.note('Small boxes from R to R rise and fall with breathing.')
    f.table((20, 150, 265), ('Rhythm', 'Rate', 'Clue'), [('Bradycardia', 'Under 60', 'Otherwise normal'), ('Tachycardia', 'Over 100', 'Gradual; P may hide in the T wave'),
            ('Arrhythmia', 'Varies', 'Normal, especially in the young')])
    f.note('Tachycardia: treat the cause, not the rate.', RED).note('Bradycardia: treat only if symptomatic.')
    f.save('sinus-rhythms', 'Three sinus rhythms in lead II: sinus bradycardia at 50, sinus tachycardia at 125, and sinus arrhythmia, where the spacing changes with breathing. Every QRS has a normal P wave before it.')

def pac():
    f = Fig('Premature atrial contraction (PAC)')
    s = Sig(); [s.beat(r) for r in (0.28, 1.08, 1.88, 3.36, 4.16, 4.96, 5.76)]
    s.p(2.24, 'inv', amp=0.17); s.qrs(2.44).t(2.56, 2.76, 0.28)
    f.panel(s, up=18).br(1.08, 1.88, 12.2, '20').br(1.90, 2.44, 12.2, '14', RED).lab(2.62, 12.0, 'small boxes: this beat is early', 14.5, RED, 'start')
    f.head('A sinus beat, then the PAC')
    p = f.panel(s, 1.64, 30, 17, 14, 6)
    p.lab(1.73, 2.1, 'P', 19).lab(1.88, 10.6, 'QRS', 16).lab(2.12, 3.5, 'T', 19).lab(2.44, 10.6, 'Normal QRS', 16)
    p.dot(2.29, -3.0, 2.29, -1.95).lab(2.29, -4.0, 'Early P wave, different shape', 15, RED)
    f.table((20, 130, 330), ('Check', 'PAC', 'PVC'), [('P wave', 'Early, abnormal shape', 'None before it'), ('QRS', 'Normal', 'Wide, bizarre'), ('Meaning', 'May herald AF', 'Check K+, Mg++, oxygen')])
    f.note('PACs usually need no treatment.')
    f.save('pac', 'Premature atrial contraction in lead II: in a sinus rhythm at 75, one beat comes early. Its P wave has a different shape and its QRS is normal.')

def mat():
    f = Fig('Multifocal atrial tachycardia (MAT)')
    RR = [0.52, 0.60, 0.44, 0.64, 0.48, 0.56, 0.52, 0.64, 0.44, 0.56]
    beats = [('up', .14), ('inv', .16), ('peak', .20), ('up', .12), ('inv', .20), ('peak', .16), ('up', .16), ('peak', .16), ('inv', .20), ('up', .12), ('peak', .18)]
    R = [0.32]; [R.append(round(R[-1] + d, 2)) for d in RR]
    s = Sig()
    for r, (kd, pr) in zip(R, beats): s.beat(r, pr=pr, qt=0.29, tw=0.20, kind=kd)
    p = f.panel(s, up=19)
    for a, b in zip(R, R[1:]): p.br(a + 0.015, b - 0.015, 12.2, '%d' % round((b - a) / 0.04))
    f.note('Small boxes from R to R: irregular.').note('Rate: %d R waves in 6 seconds &#215; 10 = about %d beats/min.' % (len(R), len(R) * 10))
    f.head('Three beats, three P wave shapes')
    p = f.panel(s, 0.04, 40, 12.75, 14, 6)
    for i, (n, pr) in enumerate(((1, .14), (2, .16), (3, .20))):
        r = R[i]; on = r - 0.04 - pr; y = 3.9
        p.lab(on + 0.05, y, 'P%d' % n, 18, RED); p.br(on, r - 0.04, -2.6, '%.2f s' % pr, below=True)
    p.lab(R[1], 11.0, 'One P before every QRS', 15)
    f.y += 2; f.note('The PR changes too: each focus is a different distance from the node.')
    f.table((20, 130, 330), ('Check', 'MAT', 'Atrial fibrillation'), [('P waves', '3 or more shapes', 'None'), ('Rhythm', 'Irregular, over 100', 'Irregularly irregular'), ('Setting', 'Lung disease, often COPD', 'Many triggers')])
    f.note('Treat the lungs, the potassium and the magnesium. Do not shock it.', RED)
    f.save('mat', 'Multifocal atrial tachycardia in lead II at about 110 beats per minute: irregular, with a P wave before every QRS and at least three different P wave shapes. The PR interval varies.')

def junctional():
    f = Fig('Junctional rhythm')
    s = Sig(); [s.beat(0.32 + 1.2 * i, pr=0, qt=0.40) for i in range(5)]
    f.panel(s, up=16).br(0.32, 1.52, 12.9, '6 large boxes: 300 &#247; 6 = 50 beats/min', side='r')
    f.head('Three places the P wave can be')
    tops = (('Hidden', 'in the QRS', None), ('Inverted, before', 'short PR', -0.14), ('Inverted, after', 'the QRS', 0.05))
    y0 = f.y + 40
    for i, (a, b, on) in enumerate(tops):
        f.y = y0; q = Sig().beat(0, pr=0, qt=0.56)
        if on is not None: q.p(on, 'inv', d=0.08, amp=0.17)
        x = 15 + i * 174; f.s += [text(x + 81, y0 - 25, a, 15, bold=True, fill=RED), text(x + 81, y0 - 7, b, 15, bold=True, fill=RED)]
        p = f.panel(q, -0.18, 11, 14.7, 12, 5, x=x, stay=i < 2)
        if on is not None: p.lab(on + 0.04, -3.2, 'P', 18, RED)
    f.table((20, 190, 310), ('Rhythm', 'Rate', 'What it usually means'), [('Junctional escape', '40 to 60', 'A backup: never suppress it'), ('Accelerated', '60 to 100', 'An irritated junction'), ('Tachycardia', 'Over 100', 'Same causes, more marked')])
    f.note('Narrow QRS. Treat the cause, and check the digoxin level.', RED)
    f.save('junctional-rhythm', 'Junctional rhythm in lead II at 50 beats per minute with a narrow QRS. The P wave is hidden in the QRS, inverted just before it with a short PR, or inverted just after it.')

def av_blocks():
    f = Fig('AV blocks')
    def ps(p, ons, dropped=(), mm=-4.6):
        for i, on in enumerate(ons): p.lab(on + 0.05, mm, 'P', 14.5, RED if i in dropped else NAVY)
    f.head('First degree', 'Long PR, every P conducts', gap=0)
    s = Sig(); on = [0.08 + 0.8 * i for i in range(7)]; [s.beat(o + 0.32, pr=0.28) for o in on]
    p = f.panel(s, up=13, down=10); ps(p, on); [p.lab(o + 0.12, -8.9, '0.28', 14) for o in on]
    f.note('PR is over 0.20 s and never changes. Here it is 7 small boxes.')
    f.head('Second degree, Mobitz I (Wenckebach)', 'Longer, longer, drop')
    s = Sig(); PR = [0.20, 0.32, 0.40, None]; on = [0.04 + 0.8 * i for i in range(8)]
    for i, o in enumerate(on): s.beat(o + PR[i % 4] + 0.04, pr=PR[i % 4]) if PR[i % 4] else s.p(o)
    p = f.panel(s, up=13, down=10); ps(p, on, (3, 7))
    for i, o in enumerate(on): p.lab(o + (0.12 if PR[i % 4] else 0.05), -8.9, '%.2f' % PR[i % 4] if PR[i % 4] else 'drop', 14, NAVY if PR[i % 4] else RED)
    f.note('PR lengthens beat by beat until a P has no QRS, then it resets.')
    f.head('Second degree, Mobitz II', 'Same PR, sudden drop')
    s = Sig(); on = [0.08 + 0.8 * i for i in range(8)]; D = (3, 6)
    for i, o in enumerate(on):
        s.p(o)
        if i not in D: s.bbb(o + 0.16)
    p = f.panel(s, up=13, down=10); ps(p, on, D)
    for i, o in enumerate(on): p.lab(o + (0.12 if i not in D else 0.05), -8.9, '0.16' if i not in D else 'drop', 14, RED if i in D else NAVY)
    f.note('PR never changes, then a QRS is missing. Often a wide QRS.')
    f.head('Third degree (complete)', 'No link between P and QRS')
    s = Sig(); on = [0.10 + 0.76 * i for i in range(8)]; [s.p(o) for o in on]
    V = [0.52 + 1.72 * i for i in range(4)]; [s.vent(v, r=1.0, tw=-0.30, qt=0.46) for v in V]
    p = f.panel(s, up=16, down=8); ps(p, on, mm=-6.3); p.br(V[0] + 0.08, V[1] + 0.08, 12.0, '43 small boxes: 60 &#247; 1.72 s = about 35', RED, side='r')
    f.note('P waves march at 79, the QRS at 35. No P conducts.')
    f.table((20, 120, 240, 398), ('Block', 'PR', 'Missing QRS?', 'Usual action'), [('First', 'Long, fixed', 'No', 'Watch'), ('Mobitz I', 'Gets longer', 'After the longest PR', 'Only if symptoms'),
            ('Mobitz II', 'Fixed', 'With no warning', 'Pads on; pacing'), ('Third', 'No link', 'No P conducts', 'Pads on; pacing')])
    f.save('av-blocks', 'The four AV blocks in lead II, one above the other. First degree: PR 0.28 seconds, every P conducts. Mobitz I: PR 0.20, 0.32, 0.40, then a dropped QRS. Mobitz II: PR fixed at 0.16 with sudden dropped QRS complexes and a wide QRS. Third degree: P waves at 79 and a wide escape rhythm at about 35, with no relationship.')

def av_blocks_2():
    f = Fig('2:1 and high-grade AV block')
    f.head('2:1 block', 'Every other P conducts', gap=0)
    s = Sig(); on = [0.08 + 0.64 * i for i in range(9)]
    for i, o in enumerate(on): s.beat(o + 0.20, qt=0.36) if i % 2 == 0 else s.p(o)
    p = f.panel(s, up=16, down=7)
    for i, o in enumerate(on): p.lab(o + 0.05, -5.0, 'P', 14.5, RED if i % 2 else NAVY)
    p.br(on[0] + 0.20, on[2] + 0.20, 12.0, '32 small boxes: 60 &#247; 1.28 s = about 47', side='r')
    f.note('You cannot see whether the PR would lengthen.')
    f.head('High-grade block', '2 or more P waves in a row blocked')
    s = Sig(); on = [0.08 + 0.8 * i for i in range(8)]; D = (2, 3, 6, 7)
    for i, o in enumerate(on):
        s.p(o)
        if i not in D: s.bbb(o + 0.16)
    p = f.panel(s, up=13, down=7)
    for i, o in enumerate(on): p.lab(o + 0.05, -5.0, 'P', 14.5, RED if i in D else NAVY)
    f.note('Red P waves have no QRS. Some other P waves still conduct.')
    f.table((20, 135, 320), ('Block', 'Where it may be', 'What usually happens'), [('2:1, narrow', 'Suggests the AV node', 'Often responds to atropine'), ('2:1, wide', 'Suggests below the node', 'Atropine does not help'), ('High-grade', 'Usually below the node', 'Pads on; pacing')])
    f.note('Pads on for Mobitz II, high-grade and complete block.', RED)
    f.save('av-block-2to1-high-grade', 'Two AV blocks in lead II. In 2:1 block every other P wave conducts, for a ventricular rate of about 47. In high-grade block two P waves in a row are not conducted, although others are.')

if __name__ == '__main__':
    sinus_family(); pac(); mat(); junctional(); av_blocks(); av_blocks_2()
