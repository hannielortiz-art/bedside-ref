"""Build 15 (Dec 21, 2026): 34 original ECG figures, 5 cited shape descriptions, a strip finder in 22.2, and the PAC abbreviation fix.

usage: python3 edits_ecg.py IN OUT source    General (or Reston) source HTML, run LAST in build.sh, after edits_ed6
       python3 edits_ecg.py IN OUT index     a built index.html (cloud rebuilds); also renumbers the cites in app.js inside it
       python3 edits_ecg.py IN OUT appjs     app-src/app.js alone (Quick Guide rows carry cite numbers)
New sources take the number of their first citation, so later numbers in Sections 22, 23 and 46 move up. MAP below is the record.
Figures come from svg/ (minify.py); drawings and sources: bedside-ref-ecg/ (set1.py to set4.py, SOURCES.md)."""
import re, sys, html, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT, KIND = sys.argv[1:4]
s = open(IN, encoding='utf-8', newline='').read()
SHIFT_FILE = os.path.join(HERE, 'cite_shift.json')     # {"s22": [first old number that moves, ...]}, written by the source/index run

def pl(x): return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))).strip()

# ---- new sources (key: section, AMA text) ----
SRC = {
 'JANK': ('s22', 'Jankowski K, Kostrubiec M, Ozdowska P, et al. Electrocardiographic differentiation between acute pulmonary embolism and non-ST elevation acute coronary syndromes at the bedside. <em>Ann Noninvasive Electrocardiol</em>. 2010;15(2):145-150. doi:10.1111/j.1542-474X.2010.00355.x (PMC6932174)'),
 'HARV': ('s22', 'Harvey M. S1Q3T3 electrocardiographic pattern in saddle pulmonary embolism. <em>HeartRhythm Case Rep</em>. 2023;9(10):779-780. doi:10.1016/j.hrcr.2023.09.002 (PMC10691939)'),
 'ANTZ': ('s22', 'Antzelevitch C, Yan GX, Ackerman MJ, et al. J-wave syndromes expert consensus conference report: emerging concepts and gaps in knowledge. <em>J Arrhythm</em>. 2016;32(5):315-339. doi:10.1016/j.joa.2016.07.002 (PMC5063270)'),
 'MITB': ('s22', 'Mitchell LB. Brugada syndrome. In: <em>Merck Manual Professional Version</em>. Merck &amp; Co. Full review June 2026; last updated August 2026. Accessed December 21, 2026. https://www.msdmanuals.com/professional/cardiovascular-disorders/arrhythmogenic-cardiac-disorders/brugada-syndrome'),
 'PERE': ('s23', 'P&eacute;rez-Riera AR, Barbosa-Barros R, Daminello-Raimundo R, et al. Epsilon wave: a review of historical aspects. <em>Indian Pacing Electrophysiol J</em>. 2019;19(2):63-67. doi:10.1016/j.ipej.2019.02.003 (PMC6450822)'),
 'MARU': ('s37', 'Maruyama M, Kobayashi Y, Kodani E, et al. Osborn waves: history and significance. <em>Indian Pacing Electrophysiol J</em>. 2004;4(1):33-39. PMID 16943886 (PMC1501063)'),
}
OLD = {'SURA': ('s22', 'Surawicz B, Childers R, Deal BJ, Gettes LS.')}

# ---- content: (h3 id, element that starts with, [items]); items go in right after that element ----
P = lambda t: ('p', t)
T = lambda t: ('tiny', t)
F = lambda n, cap: ('fig', n, cap)
ED = [
 ('x22-1', 'Standard paper speed is 25 mm/sec', [F('normal-sinus-rhythm', 'Normal sinus rhythm with 1 beat enlarged and its intervals measured')]),
 ('x22-2', 'Rhythm recognition is the highest-yield', [T('More rhythm strips, each next to its explanation: SVT and pre-excited AF, 22.34; atrial fibrillation, 22.35; atrial flutter, focal atrial tachycardia, and MAT, 22.36; WPW and junctional rhythm, 22.37; PVCs, VT, torsades, and AIVR, 22.38; AV blocks and tachy-brady, 22.39; pacing, 22.40; synchronized cardioversion, 33.4.')]),
 ('x22-2', 'Abbreviations: ACLS, Advanced Cardiovascular Life Support; CCB', [F('sinus-rhythms', 'Sinus bradycardia, sinus tachycardia, and sinus arrhythmia')]),
 ('x22-2', 'Abbreviations: AF, atrial fibrillation; AV, atrioventricular; AVNRT', [F('pac', 'A premature atrial contraction (PAC): early, with a different P wave and a normal QRS')]),
 ('x22-2', 'Abbreviations: ACLS, Advanced Cardiovascular Life Support; AIVR', [F('arrest-rhythms', 'The 4 cardiac arrest rhythms. Check the patient and the pulse first')]),
 ('x22-10', 'Abbreviations: LAD, left anterior descending', [F('mi-leads', 'Which leads look at which wall')]),
 ('x22-12', 'A pathologic Q wave is', [F('st-t-q-changes', 'ST segment, T wave, and Q wave changes beside a normal beat')]),
 ('x22-28', 'Beck triad', [F('electrical-alternans', 'Electrical alternans: the QRS height changes from beat to beat')]),
 ('x22-29', 'Presentation: sudden dyspnea', [
    P('S1Q3T3 means an S wave in lead I with a Q wave and an inverted T wave in lead III. One study counted it when the S and Q waves were each over 1.5 mm.{JANK} It is one sign of right ventricular strain.{HARV}'),
    F('s1q3t3', 'The S1Q3T3 pattern. It is uncommon, and its absence does not rule out PE')]),
 ('x22-33', 'The T wave is the vulnerable period', [F('r-on-t', 'R-on-T: a premature ventricular beat lands on the T wave and starts VF')]),
 ('x22-33', 'Abbreviations: AV, atrioventricular.', [
    P('A bundle branch block widens the QRS into one of 2 typical shapes. In a complete right bundle branch block, the QRS is 0.12 s or longer, V1 or V2 shows a second, usually wider R wave (rSR&prime;), and leads I and V6 show a wide S wave. In a complete left bundle branch block, the QRS is 0.12 s or longer, leads I, aVL, V5, and V6 show a broad, notched or slurred R wave, there is no Q wave in I, V5, or V6, and the ST segment and T wave usually point the opposite way from the QRS.{SURA}'),
    F('bundle-branch-blocks', 'Right and left bundle branch block in V1 and V6')]),
 ('x22-34', 'The 2015 ACC/AHA/HRS guideline sorts regular narrow', [F('svt', 'Supraventricular tachycardia (AVNRT) starting in 1 beat, and where the P wave hides')]),
 ('x22-34', 'Pre-excited AF is irregular', [F('pre-excited-af', 'Pre-excited AF: fast, wide, and irregular, with a QRS that changes from beat to beat')]),
 ('x22-35', 'Irregularity: march out', [F('atrial-fibrillation', 'Atrial fibrillation: irregularly irregular, no P waves')]),
 ('x22-36', 'In the common counterclockwise form', [F('atrial-flutter', 'Atrial flutter with 4:1 and 2:1 block')]),
 ('x22-36', 'The P wave is a different shape', [F('focal-atrial-tachycardia', 'Focal atrial tachycardia, conducted 1:1 and with AV block')]),
 ('x22-36', 'It is easily called AF', [F('mat', 'Multifocal atrial tachycardia: at least 3 P wave shapes, each before a QRS')]),
 ('x22-37', 'When a pathway conducts forward', [F('wpw', 'The WPW pattern beside a normal beat: short PR and delta wave')]),
 ('x22-37', 'A narrow QRS (unless there is a bundle', [F('junctional-rhythm', 'Junctional rhythm and the 3 places its P wave can be')]),
 ('x22-38', 'Usually not by themselves', [F('pvcs', 'Premature ventricular contractions (PVCs): a single PVC, bigeminy, trigeminy, and a couplet')]),
 ('x22-38', '@Kind', [F('monomorphic-vt', 'Monomorphic ventricular tachycardia: regular, wide, every beat the same shape')]),
 ('x22-38', 'The QRS twists around', [F('torsades', 'Torsades de pointes starting after a pause in a patient with a long QT')]),
 ('x22-38', 'A wide, regular ventricular rh', [F('idioventricular-aivr', 'Idioventricular rhythm and accelerated idioventricular rhythm (AIVR): the rate tells them apart')]),
 ('x22-39', 'The typical story', [F('tachy-brady-pause', 'Tachy-brady: AF stops, then a pause before the sinus node recovers')]),
 ('x22-39', 'Abbreviations: AV, atrioventricular; ECG, electrocardiogram.', [F('av-blocks', 'First-degree, Mobitz I, Mobitz II, and third-degree AV block')]),
 ('x22-39', 'In 2:1 block the level', [F('av-block-2to1-high-grade', '2:1 and high-grade AV block')]),
 ('x22-40', '@Problem', [F('pacing', 'Paced strips: capture, failure to capture, undersensing, and oversensing')]),
 ('x22-43', 'Because some complete occlusions', [F('stemi-equivalents', 'STEMI equivalents and the Wellens pattern')]),
 ('x22-43', '@Criterion', [F('sgarbossa', 'Left bundle branch block: the expected ST change and the Sgarbossa criteria')]),
 ('x22-54', 'The 2018 ESC guideline lists as high-risk', [
    P('In the type 1 Brugada pattern, the ST segment in V1 or V2 starts at least 2 mm high,{ANTZ} then slopes down into an inverted T wave.{MITB} Fever and sodium channel blockers can bring it out.{ANTZ}'),
    F('brugada', 'The type 1 Brugada pattern beside a normal beat')]),
 ('x23-11', 'The ECG may show T wave inversion in V1 to V3', [
    P('The epsilon wave is a small extra signal after the QRS and before the T wave in V1 to V3. It is specific for ARVC but not sensitive.{PERE}'),
    F('epsilon-wave', 'An epsilon wave beside a normal beat in V1')]),
 ('x23-19', '@Feature', [F('pericarditis-stemi', 'One beat of pericarditis beside 1 beat of STEMI')]),
 ('x27-7', 'Reference ranges in this table', [F('potassium-ecg', 'How a low and a rising potassium level can change the ECG. The changes do not have to come in this order')]),
 ('x41-4', 'Synchronized cardioversion (direct-current', [F('synchronized-cardioversion', 'Sync markers belong on every QRS, never on the T wave')]),
 ('x37-6', '@State', [
    P('The Osborn (J) wave is a dome or hump where the QRS meets the ST segment (the J point), usually seen best in the inferior and lateral chest leads. High calcium and brain injury can also cause it.{MARU}'),
    F('osborn-wave', 'The Osborn (J) wave of hypothermia')]),
]
REV = [   # also added to revisions.json and revisions_gen.json (first block) by add_rev.py
 {'sec': '22, 23, 27, 33, 46', 'type': 'Added', 'what': 'Thirty-four original ECG figures next to the text they explain: rhythm strips at 25 mm/s and 10 mm/mV, single beats, and lead maps. A line in 22.2 lists where each strip is. The IABP timing figure is now Figure 22-7, and the CRRT circuit figure is now Figure 27-2.'},
 {'sec': '22.29, 22.33, 22.54, 23.11, 46.6', 'type': 'Added', 'what': 'Short, cited descriptions of the S1Q3T3 pattern, right and left bundle branch block, the type 1 Brugada pattern, the epsilon wave, and the Osborn (J) wave. Six sources added; later source numbers in Sections 22, 23, and 46 move up.'},
 {'sec': '22.2', 'type': 'Corrected', 'what': 'In the note under the atrial rhythm table, PAC now reads premature atrial contraction (it read pulmonary artery catheter).'},
]

# ---- helpers ----
def h3span(t, hid):
    m = re.search(r'<h3[^>]*\bid="%s"[^>]*>.*?</h3>' % re.escape(hid), t, re.S); assert m, hid
    e = re.compile(r'<h[23][\s>]').search(t, m.end())
    return m.end(), e.start()
def elend(t, i, tag):
    d = 0
    for n in re.compile(r'<(/?)%s\b[^>]*>' % tag).finditer(t, i):
        d += -1 if n.group(1) else 1
        if d == 0: return n.end()
    raise AssertionError(tag)
def after(t, hid, start):
    a, b = h3span(t, hid); hits = []
    if start[0] == '@':                                   # the table whose first header cell is this word, with its wrapper and note
        for m in re.compile(r'<table\b[^>]*>').finditer(t, a, b):
            e = elend(t, m.start(), 'table'); th = re.search(r'<th[^>]*>(.*?)</th>', t[m.start():e], re.S)
            if th and pl(th.group(1)) == start[1:]:
                if t.startswith('</div>', e) and t[:m.start()].endswith('<div class="tw">'): e += 6
                n = re.compile(r'\s*<p class="tabnote">').match(t, e)
                hits.append(elend(t, n.end() - len('<p class="tabnote">'), 'p') if n else e)
    else:
        for m in re.compile(r'<(p|ul|ol)\b[^>]*>').finditer(t, a, b):
            e = elend(t, m.start(), m.group(1))
            if pl(t[m.start():e]).startswith(start): hits.append(e)
    if (hid, start) == ('x22-33', 'Abbreviations: AV, atrioventricular.'):   # the note under the ECG interval table
        k = t.index('What lengthens or widens it', a); hits = [h for h in hits if h > k][:1]
    assert len(hits) == 1, (hid, start, len(hits))
    return hits[0]
NUMID = {}
for m in re.finditer(r'<h3[^>]*\bid="(x[^"]+)"[^>]*>\s*(?:<span class="h3num">)?(\d+\.\d+)', s): NUMID.setdefault(m.group(2), m.group(1))
def xr(t):
    if KIND != 'index': return t                          # linkify.py adds the links when the app is built from source
    return re.sub(r'(?<![\d.])(\d\d\.\d+)(?![\d])', lambda m: '<a class="xr" href="#%s">%s</a>' % (NUMID[m.group(1)], m.group(1)), t)
def secof(hid): return {'x22': 's22', 'x23': 's23', 'x27': 's27', 'x41': 's41', 'x37': 's37'}[hid.split('-')[0]]

def shift_refs(t, sec, pos):
    """pos = old numbers after which one new source goes in (repeat for more than one); move every reference in this section"""
    mv = lambda n: n + sum(1 for q in pos if n > q)
    def cite(m):
        a = int(m.group(2)); lab = m.group(4); hi = m.group(5)
        assert int(lab) == a, m.group(0)
        out = m.group(1) + str(mv(a)) + m.group(3) + str(mv(a))
        if hi:
            b = int(hi[1:]); assert not any(a <= q < b for q in pos), ('new source inside a range', m.group(0)); out += '-' + str(mv(b))
        return out
    t = re.sub(r'(href=\\?"#r-%s-)(\d+)(\\?">)(\d+)(-\d+)?' % sec, cite, t)
    return re.sub(r'("|id=")(r-%s-)(\d+)(?=")' % sec, lambda m: m.group(1) + m.group(2) + str(mv(int(m.group(3)))), t)

if KIND == 'appjs':
    for sec, pos in json.load(open(SHIFT_FILE)).items(): s = shift_refs(s, sec, pos)
    open(OUT, 'w', encoding='utf-8', newline='').write(s); print('appjs ok'); sys.exit()

# ---- insert ----
for hid, start, items in ED:
    e = after(s, hid, start); out = ''
    for it in items:
        if it[0] == 'fig':
            svg = open(os.path.join(HERE, 'svg', it[1] + '.svg'), encoding='utf-8').read()
            svg = re.sub(r'<metadata.*?</metadata>', '', svg, flags=re.S).replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
            out += '\n<div class="fig">%s<p class="figcap">Figure @@-0. %s. Original drawing.</p></div>' % (svg, it[2])
        else:
            t = re.sub(r'\{(\w+)\}', lambda m: '<sup class="cite">@%s@</sup>' % m.group(1), it[1])
            out += '\n<p%s>%s</p>' % (' class="tiny"' if it[0] == 'tiny' else '', xr(t))
    s = s[:e] + out + s[e:]

# ---- PAC abbreviation in 22.2 ----
a = 'MAT, multifocal atrial tachycardia; PAC, pulmonary artery catheter; '
i0, i1 = h3span(s, 'x22-2'); assert s.count(a, i0, i1) == 1
s = s[:i0] + s[i0:i1].replace(a, a.replace('pulmonary artery catheter', 'premature atrial contraction')) + s[i1:]

# ---- citations: number each new source by where it is first cited ----
shifts = {}
for sec in ('s22', 's23', 's37'):
    h = re.search(r'<h2[^>]*\bid="%s"' % sec, s).start(); L = s.index('id="r-%s-1"' % sec, h)
    keys = []
    for m in re.compile(r'@([A-Z]{4})@').finditer(s, h, L):
        if m.group(1) in SRC and m.group(1) not in keys: keys.append(m.group(1))
    pos, new = [], {}
    for j, k in enumerate(keys):
        p = s.index('@%s@' % k, h)
        hi = max([int(x[1] or x[0]) for x in re.findall(r'href="#r-%s-(\d+)">\d+(?:-(\d+))?' % sec, s[h:p])])
        pos.append(hi); new[k] = hi + j + 1
    s = shift_refs(s, sec, pos); shifts[sec] = pos
    for k, n in new.items():
        li = [x for x in re.finditer(r'<li id="r-%s-(\d+)">' % sec, s) if int(x.group(1)) > n]
        at = li[0].start() if li else s.index('</ol>', s.index('id="r-%s-%d"' % (sec, n - 1)))
        s = s[:at] + '<li id="r-%s-%d">%s</li>\n' % (sec, n, SRC[k][1]) + s[at:]
        s = s.replace('@%s@' % k, '<a href="#r-%s-%d">%d</a>' % (sec, n, n))
    for k, (sc, txt) in OLD.items():
        if sc == sec:
            n = re.search(r'<li id="r-%s-(\d+)">%s' % (sec, re.escape(txt)), s).group(1)
            s = s.replace('@%s@' % k, '<a href="#r-%s-%s">%s</a>' % (sec, n, n))
    n = len(set(re.findall(r'<li id="r-%s-(\d+)"' % sec, s))); ids = [int(x) for x in re.findall(r'<li id="r-%s-(\d+)"' % sec, s)]
    assert ids == list(range(1, n + 1)), (sec, 'list is not 1..n')
    print(sec, 'new sources', new, 'total', n)
assert not re.search(r'@[A-Z]{4}@', s)
s = s.replace(',</sup>', '</sup>')
json.dump(shifts, open(SHIFT_FILE, 'w'))

# ---- figure numbers in order, by section (22.19's IABP figure and 27.x's CRRT figure move) ----
for sec, num in (('s22', '22'), ('s23', '23'), ('s27', '27'), ('s41', '33'), ('s37', '46')):
    h = re.search(r'<h2[^>]*\bid="%s"' % sec, s); e = re.compile(r'<h2[\s>]').search(s, h.end()).start(); part = s[h.start():e]; k = [0]
    def fig(m):
        b = m.group(0)
        if not re.search(r'Figure (?:@@|%s)-\d+' % num, b): return b
        k[0] += 1; return re.sub(r'Figure (?:@@|%s)-\d+' % num, 'Figure %s-%d' % (num, k[0]), b)
    part = re.sub(r'<div class="fig">.*?</svg>\s*<p class="figcap">.*?</p>', fig, part, flags=re.S)
    s = s[:h.start()] + part + s[e:]; print('figures', num, k[0])
assert 'Figure @@' not in s

if KIND == 'index':       # the lookup of ids to chapters needs the new source ids; the revision page gets its rows (source builds use revisions_gen.json)
    m = re.search(r'"idmap":(\{[^{}]*\})', s); d = json.loads(m.group(1))
    for sec in ('s22', 's23', 's37'):
        for r in re.findall(r'<li id="(r-%s-\d+)"' % sec, s): d.setdefault(r, d[sec])
    raw = json.dumps(d, ensure_ascii=False, separators=(',', ':') if '": ' not in m.group(1)[:60] else (', ', ': '))
    s = s[:m.start(1)] + raw + s[m.end(1):]
    i = s.index('<h4 class="revdate">'); e = s.index('</table>', i)
    rows = ''.join('<tr><td>%s</td><td><strong>%s</strong></td><td>%s</td></tr>\n' % (xr(r['sec']), r['type'], xr(r['what'])) for r in REV)
    s = s[:e] + rows + s[e:]
    m = re.search(r'"revsec":(\{.*?\]\})', s); d = json.loads(m.group(1))
    for r in REV:
        n = re.match(r'(\d+)(?:\.\d+)?$', r['sec'])     # like build_app.py: only rows about one section count
        if n: d[n.group(1)] = [0, d.get(n.group(1), [0, 0])[1] + 1]
    s = s[:m.start(1)] + json.dumps(d, separators=(',', ':')) + s[m.end(1):]
open(OUT, 'w', encoding='utf-8', newline='').write(s); print('edits_ecg', KIND, 'ok', len(s))
