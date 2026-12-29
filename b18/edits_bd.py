"""Build 18 (Dec 29, 2026): ICU bolus doses for pain and sedation (new block at the end of 49.4), a bolus line in each 49.4 Dose row, and
pointers from the Sedation and Analgesia part of Section 18, 25.21, 25.23, 31.14, and 50.5.

usage: python3 edits_bd.py IN OUT source    source HTML, run LAST in build.sh, after s4/edits_s4.py
       python3 edits_bd.py IN OUT index     a built index.html (cloud rebuilds); also the drug lists, id lookup, and Revision History
New sources take the number of their first citation, so later numbers in Section 49 move up (cite_shift_bd.json is the record).
app.js has no Section 49 cite numbers, so it does not change."""
import re, sys, html, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT, KIND = sys.argv[1:4]; assert KIND in ('source', 'index')
s = open(IN, encoding='utf-8', newline='').read()
SHIFT_FILE = os.path.join(HERE, 'cite_shift_bd.json')
def pl(x): return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))).strip()
ACC = 'Accessed December 29, 2026.'
SRC = {
 'BARR': 'Barr J, Fraser GL, Puntillo K, et al. Clinical practice guidelines for the management of pain, agitation, and delirium in adult patients in the intensive care unit. <em>Crit Care Med</em>. 2013;41(1):263-306. doi:10.1097/CCM.0b013e3182783b72',
 'AUGU': 'Augusta University Medical Center. <em>Guidelines for the Management of Pain, Agitation/Anxiety and Delirium in Mechanically Ventilated Adult ICU Patients</em> (document 3877, version 4). Last revised March 10, 2022. %s https://web1.augusta.edu/colleges/medicine/mcg-center-for-telehealth/padis.pdf' % ACC,
 'DIAZ': 'Hospira, Inc. Diazepam injection: prescribing information. DailyMed set ID 41044928-dd1f-40bf-1fa6-709dff559124. Revised April 2023. %s https://labeling.pfizer.com/ShowLabeling.aspx?id=4460' % ACC,
 'KETO': 'Fresenius Kabi USA, LLC. Ketorolac tromethamine injection: prescribing information (packaged by Cardinal Health 107, LLC). DailyMed set ID 6758cb38-dec8-468f-94e2-613772e39b9a. Revised April 2024. %s https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6758cb38-dec8-468f-94e2-613772e39b9a' % ACC,
 'ISMC': 'Institute for Safe Medication Practices Canada. Multiple IV infusions: risks and recommendations. <em>Ontario Critical Incident Learning</em>. December 2014;(11). %s https://www.ismp-canada.org/download/ocil/ISMPCONCIL2014-11_MultipleIV-Infusions.pdf' % ACC,
}
OLD = {'FENT': 'Hikma Pharmaceuticals USA Inc. Fentanyl', 'PADI': 'Devlin JW, Skrobik Y', 'HYDR': 'Fresenius Kabi USA, LLC. DILAUDID', 'MORP': 'Hospira, Inc. Morphine',
       'PROP': 'Fresenius Kabi USA, LLC. DIPRIVAN', 'DEXM': 'Hospira, Inc. PRECEDEX', 'FOCU': 'Lewis K, Balas MC', 'MIDA': 'Fresenius Kabi USA, LLC. Midazolam',
       'LORA': 'Hikma Pharmaceuticals USA Inc. ATIVAN', 'KETA': 'Par Health USA, LLC. KETALAR', 'REMI': 'Mylan Institutional LLC. ULTIVA'}
O2 = '<span class="smcp">o</span><sub>2</sub>'
IV = ' <span class="ivatag">Institutional variation</span>'
P = lambda t: '<p>%s</p>' % t
S18 = '<a href="#s18" class="xr">Section 18</a>' if KIND == 'index' else 'Section 18'
LI = lambda tag, items, c='': '<%s%s>\n%s</%s>' % (tag, c, ''.join('<li>%s</li>\n' % i for i in items), tag)
D = lambda mid, n: '<strong>' + ('<a href="#%s" class="drug">%s</a>' % (mid, n) if KIND == 'index' and mid else n) + '</strong>'
def table(w, head, rows, note):
    h = ''.join('<th style="width:%d%%">%s</th>' % x for x in zip(w, head))
    b = ''.join('<tr>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>\n' for r in rows)
    return '<div class="tw"><table data-kt="1">\n<tr>%s</tr>\n%s</table></div><p class="tabnote">Abbreviations: %s</p>' % (h, b, note)
HEADS = ('Drug', 'Published bolus dose (adult)', 'How fast, how often', 'Before you push')
W = (15, 31, 28, 26)
OPI = [
 (D('m-fentanyl', 'Fentanyl'), '<strong>0.35 to 0.5 mcg/kg</strong>{BARR} (about 25 to 35 mcg at 70 kg). Many order sets use a flat dose: one hospital’s default is 50 mcg.{AUGU}',
  'Slowly, over 1 to 2 minutes.{FENT} Works in 1 to 2 minutes. The guideline lists a repeat every 30 to 60 minutes{BARR}; that hospital allows every 5 minutes until pain is controlled, and after 3 boluses in an hour the infusion goes up.{AUGU}',
  'Muscle rigidity depends on the dose and the speed,{FENT} so push it slowly.'),
 (D('m-hydromorphone', 'Hydromorphone'), '<strong>0.2 to 0.6 mg</strong>{BARR}; the label starts at 0.2 to 1 mg.{HYDR}',
  'Over at least 2 to 3 minutes.{HYDR} Works in 5 to 15 minutes. Every 1 to 2 hours in the guideline,{BARR} every 2 to 3 hours on the label.{HYDR}',
  'Start at one-fourth to one-half the usual dose in kidney or liver impairment.{HYDR} It is not morphine: read the label twice.'),
 (D('m-hydromorphone', 'Morphine'), '<strong>2 to 4 mg</strong>{BARR}',
  'Slowly.{MORP} Works in 5 to 10 minutes. Every 1 to 2 hours, or 4 to 8 mg every 3 to 4 hours.{BARR}',
  'The label’s 0.1 to 0.2 mg/kg every 4 hours{MORP} is 7 to 14 mg at 70 kg, well above the ICU range: clarify an order that large in an unstable patient. Avoid it in kidney failure.'),
 (D('m-ketamine', 'Ketamine') + ' (pain dose)', '<strong>0.1 to 0.5 mg/kg</strong>{BARR} (7 to 35 mg at 70 kg). PADIS suggests 0.5 mg/kg once, then an infusion, as an adjunct to opioids after surgery.{PADI}',
  'The label gives its much larger anesthesia dose over 60 seconds; faster can depress breathing.{KETA} Works in 30 to 40 seconds. It leads into an infusion; the guideline gives no repeat time.{BARR}',
  'Dilute the 100 mg/mL strength first.{KETA} Many hospitals limit who may push it.' + IV),
 (D('m-remifentanil', 'Remifentanil'), '<strong>Do not bolus in the ICU.</strong> The label keeps boluses for anesthesia care and does not recommend them for pain after surgery.{REMI} The 2013 guideline table lists a 1.5-mcg/kg loading dose{BARR}; the label is the safer guide.',
  'Titrate the infusion.', 'Drug left in the tubing is a hidden bolus: clear the line when you stop it.{REMI}'),
 ('<strong>Ketorolac</strong> (NSAID, not an opioid)', '<strong>15 or 30 mg.</strong> Use 15 mg at age 65 or older, under 50 kg, or with kidney impairment.{KETO}',
  'Over at least 15 seconds. Every 6 hours, up to 60 mg a day on the lower dose or 120 mg on the higher one, for no more than 5 days.{KETO}',
  'Not with bleeding or a high risk of it, in advanced kidney impairment, or around coronary bypass surgery.{KETO} It is a scheduled dose, not one to titrate.'),
]
SED = [
 (D('m-propofol', 'Propofol'), '<strong>10 or 20 mg</strong> (1 or 2 mL of the 10-mg/mL emulsion), only to deepen sedation quickly, and only when hypotension is unlikely.{PROP}',
  'Works in 1 to 2 minutes.{BARR} The label gives no ICU repeat time. The guideline’s “loading dose” is not a push: it is 5 mcg/kg/min for 5 minutes, and only when hypotension is unlikely.{BARR}',
  'Ventilated patients only. Expect a pressure drop, more so with a weak heart, low volume, or sepsis.{PROP} Some hospitals do not allow it at all,{AUGU} and state rules on nurses pushing it differ.' + IV),
 (D('m-dexmedetomidine', 'Dexmedetomidine'), '<strong>Never push it.</strong> A loading dose is a 10-minute infusion of 1 mcg/kg{DEXM} (70 mcg at 70 kg), and it is often left out.',
  'Works in 5 to 10 minutes. Raise the infusion in the ordered steps instead.',
  'Rapid or bolus dosing has caused bradycardia and sinus arrest.{DEXM} No loading dose in an unstable patient.{BARR}'),
 (D('m-midazolam', 'Midazolam'), '<strong>0.01 to 0.05 mg/kg</strong>{MIDA} (0.7 to 3.5 mg at 70 kg). One hospital uses 2 mg.{AUGU}',
  'Slowly, over several minutes; may repeat every 10 to 15 minutes until sedation is adequate.{MIDA} Works in 2 to 5 minutes.{BARR} That hospital allows every 5 minutes, and starts an infusion if more than 3 are needed in an hour.{AUGU}',
  'Hypotension is more likely when it is given fast or with fentanyl.{MIDA} Linked with delirium, so not a first choice.{PADI}'),
 (D('m-midazolam', 'Lorazepam'), '<strong>0.02 to 0.04 mg/kg, no more than 2 mg</strong> (1.4 to 2 mg at 70 kg); then 0.02 to 0.06 mg/kg as needed.{BARR}',
  'Dilute with an equal volume, and give no faster than 2 mg/min.{LORA} As-needed doses every 2 to 6 hours.{BARR}',
  '<strong>Slow to work: 15 to 20 minutes.</strong>{BARR} A second dose at 5 minutes stacks on a first one that has not peaked.'),
 ('<strong>Diazepam</strong>', '<strong>5 to 10 mg</strong>; then 0.03 to 0.1 mg/kg (about 2 to 7 mg at 70 kg) as needed.{BARR}',
  'At least 1 minute for each 5 mg.{DIAZ} Works in 2 to 5 minutes. As-needed doses every 30 minutes to 6 hours.{BARR}',
  'Avoid small veins, such as those on the back of the hand.{DIAZ} Half-life of 20 to 120 hours, longer than the others here.{BARR}'),
]
BLOCK = [
 ('<h4 id="m-bolus" class="pill c2">%s</h4>' if KIND == 'index' else '<h4 id="m-bolus">%s</h4>') % 'ICU Bolus Doses: Pain and Sedation',
 P('<strong>Your order sets the dose. These ranges are for checking it.</strong> Most come from the dose tables in the 2013 Society of Critical Care Medicine guideline{BARR} and the US labels. They are for adults in the ICU, mostly on a ventilator. Expect smaller doses in patients who are older, frail, or unstable, or who are breathing on their own. For a procedure, use 31.14. For seizures and alcohol withdrawal, doses differ: see 26.28 and 30.1.'),
 P('<strong>Pain first.</strong>'),
 table(W, HEADS, OPI, 'ICU, intensive care unit; NSAID, nonsteroidal anti-inflammatory drug; PADIS, Pain, Agitation/Sedation, Delirium, Immobility, and Sleep Disruption.'),
 P('<strong>Sedation, once pain is treated.</strong>'),
 table(W, HEADS, SED, 'ICU, intensive care unit.'),
 P('<strong>Not used this way:</strong> etomidate is an intubation drug (25.9), and intravenous methadone is a scheduled dose, 2.5 to 10 mg every 8 to 12 hours,{BARR} not a rescue dose.'),
 P('<strong>Why do two orders give different repeat times?</strong> They answer different questions. A long interval, such as fentanyl every 30 to 60 minutes, keeps a settled patient comfortable. A short one, such as every 5 to 15 minutes, is for getting control now, and it needs a limit on how many doses you may give before the infusion goes up or you call. If your order has a short interval and no limit, ask for one. (Working practice.)'),
 P('<strong>Giving a bolus, step by step</strong> (working practice, except where cited):'),
 LI('ol', [
  '<strong>Score first.</strong> CPOT or self-reported pain, then RASS. Pain gets an opioid. Agitation with pain controlled gets a sedative. Check the tube, the ventilator, the bladder, and the Sp' + O2 + ' before either.',
  '<strong>Read the whole order:</strong> drug, dose and unit, the weight it uses, how often, how many in an hour, the goal score, and when to call. If a piece is missing, clarify it.',
  '<strong>Look at the blood pressure and heart rate.</strong> If either is already low, call before you push. An opioid and a benzodiazepine together depress breathing far more than either alone (31.14). If the patient has no breathing tube, have capnography, oxygen, and a bag-valve mask ready, and know where the naloxone is.',
  '<strong>Give it from the pump’s bolus feature when you have one.</strong> Do not speed up the infusion to make a bolus: a nurse did that with fentanyl, could not get back in time, and the patient was overdosed.{ISMC} If the pump has no bolus feature, set a volume limit.{ISMC}',
  '<strong>Pushing from a syringe?</strong> Check the concentration, trace the line, and stay off any line carrying a pressor. The push would send the pressor in with it (' + S18 + ').',
  '<strong>Stay for the peak.</strong> Watch breathing, blood pressure, and heart rate, and score again when the drug should be working.',
  '<strong>Repeat only after the peak has passed</strong> and the order allows it. At the limit, raise the infusion as ordered or call.',
  '<strong>Chart it:</strong> the dose, the time, the reason, and the score before and after. Hand off how many boluses the patient needed. A rising count means the plan needs to change.'], ' class="steps"'),
 P('<strong>Before a turn, a dressing change, or a line:</strong> give the ordered opioid early enough to work. That is a few minutes for fentanyl and about 15 minutes for hydromorphone.'),
 '<div class="box"><strong>Don’t miss.</strong> Call the provider for a blood pressure or heart rate below the ordered limit, slow or shallow breathing without a ventilator, a chest that is suddenly hard to ventilate after fentanyl, or pain or agitation that is still there at the bolus limit. New agitation can be hypoxemia, withdrawal, or a new neurologic problem, and more sedation hides all three.</div>',
 '<div class="iva"><strong>Institutional Variation Alert.</strong> Bolus doses, repeat times, hourly limits, and who may push ketamine or propofol differ by hospital and state. Follow your order set and your hospital’s IV medication guide, and confirm them with your preceptor or pharmacist.</div>',
]
SEE = lambda: 'see <a href="#m-bolus" class="xr">ICU Bolus Doses</a>, at the end of 49.4' if KIND == 'index' else 'see ICU Bolus Doses, at the end of 49.4'
SEE4 = lambda: SEE().replace(', at the end of 49.4', ' at the end of this subsection')
# 49.4 Dose rows: (monograph id, old text, new text)
ROWS = [
 ('m-fentanyl', ' ICU bolus and infusion rates come from your order set.', ' ICU bolus: 0.35 to 0.5 mcg/kg,{BARR} or the flat dose in your order (%s). Infusion rates come from your order set.'),
 ('m-hydromorphone', ' ICU infusion rates come from your order set.', ' ICU bolus: hydromorphone 0.2 to 0.6 mg, morphine 2 to 4 mg{BARR} (%s). ICU infusion rates come from your order set.'),
 ('m-propofol', None, ' ICU bolus: 10 or 20 mg, only when hypotension is unlikely{PROP} (%s).'),
 ('m-dexmedetomidine', 'because of hemodynamic effects.', 'because of hemodynamic effects. Never give it as a push (%s).'),
 ('m-midazolam', ' Bolus doses come from the order.', ' ICU bolus: midazolam 0.01 to 0.05 mg/kg,{MIDA} lorazepam 0.02 to 0.04 mg/kg up to 2 mg{BARR} (%s).'),
 ('m-ketamine', ' Lower-dose analgesic and sedation infusions are off-label and come from your order set.', ' ICU pain bolus: 0.1 to 0.5 mg/kg{BARR} (%s). Lower-dose analgesic and sedation infusions are off-label and come from your order set.'),
]
# pointers elsewhere: (h3 id, table header or text start that it follows, new paragraph)
PTR = [
 ('s18-h3', '@Drug', 'Breakthrough pain or agitation usually gets a bolus before a higher rate, because a rate change takes time to work. For doses, push rates, and repeat times, %s.'),
 ('x25-21', '@Agent', '<strong>Boluses.</strong> For breakthrough pain or before a painful procedure, a bolus works within minutes, while a rate change takes much longer. For ICU bolus doses, push rates, and repeat times, %s.'),
 ('x25-23', 'Target the ordered', '<strong>Boluses.</strong> Treat pain first. For propofol, midazolam, and lorazepam bolus doses and their limits, %s. Dexmedetomidine is never pushed.'),
 ('x31-14', 'How to give them.', 'These doses are for a patient having a procedure. For breakthrough pain or agitation in a ventilated ICU patient, %s.'),
 ('x33-5', 'Full discussion:', 'For ICU bolus doses, %s.'),
]
REV = [
 {'sec': '49.4', 'type': 'Added', 'what': 'ICU Bolus Doses: adult bolus ranges, push rates, onset, and repeat times for 11 pain and sedation drugs, how to give a bolus step by step, and when to call. A bolus line added to the Dose row of 6 monographs. Five sources added; later source numbers in Section 49 move up.'},
] + [{'sec': n, 'type': 'Added', 'what': 'A pointer to the ICU bolus doses in 49.4.'} for n in ('18', '25.21', '25.23', '31.14', '50.5')]

# ---- helpers (from ecg/edits_ecg.py) ----
def h3span(t, hid):
    if hid == 's18-h3' and 'id="s18-h3"' not in t:   # the source has no id on this heading
        q = re.compile(r'<h3[^>]*>Sedation and Analgesia</h3>').search(t, t.index('id="s18"')); e = re.compile(r'<h[23][\s>]').search(t, q.end()); return q.end(), e.start()
    m = re.search(r'<h3[^>]*\bid="%s"[^>]*>.*?</h3>' % re.escape(hid), t, re.S); assert m, hid
    e = re.compile(r'<h[23][\s>]|</template>').search(t, m.end()); return m.end(), e.start()
def elend(t, i, tag):
    d = 0
    for n in re.compile(r'<(/?)%s\b[^>]*>' % tag).finditer(t, i):
        d += -1 if n.group(1) else 1
        if d == 0: return n.end()
    raise AssertionError(tag)
def after(t, hid, start):
    a, b = h3span(t, hid); hits = []
    if start[0] == '@':
        for m in re.compile(r'<table\b[^>]*>').finditer(t, a, b):
            e = elend(t, m.start(), 'table'); th = re.search(r'<th[^>]*>(.*?)</th>', t[m.start():e], re.S)
            if th and pl(th.group(1)) == start[1:]:
                if t.startswith('</div>', e) and t[:m.start()].endswith('<div class="tw">'): e += 6
                n = re.compile(r'\s*<p class="tabnote">').match(t, e)
                hits.append(elend(t, n.end() - len('<p class="tabnote">'), 'p') if n else e)
    else:
        for m in re.compile(r'<(p|ul|ol|div)\b[^>]*>').finditer(t, a, b):
            e = elend(t, m.start(), m.group(1))
            if pl(t[m.start():e]).startswith(start): hits.append(e)
    assert len(hits) == 1, (hid, start, len(hits)); return hits[0]
NUMID = {}
for m in re.finditer(r'<h3[^>]*\bid="(x[^"]+)"[^>]*>\s*(?:<span class="h3num">)?(\d+\.\d+)', s): NUMID.setdefault(m.group(2), m.group(1))
def xr(t):
    if KIND != 'index': return t
    return re.sub(r'(?<![\d.])(\d\d\.\d+)(?![\d%])', lambda m: '<a class="xr" href="#%s">%s</a>' % (NUMID[m.group(1)], m.group(1)), t)
def shift_refs(t, sec, pos):
    mv = lambda n: n + sum(1 for q in pos if n > q)
    def cite(m):
        a = int(m.group(2)); lab = m.group(4); hi = m.group(5); assert int(lab) == a, m.group(0)
        out = m.group(1) + str(mv(a)) + m.group(3) + str(mv(a))
        if hi:
            b = int(hi[1:]); assert not any(a <= q < b for q in pos), ('new source inside a range', m.group(0)); out += '-' + str(mv(b))
        return out
    t = re.sub(r'(href=\\?"#r-%s-)(\d+)(\\?">)(\d+)(-\d+)?' % sec, cite, t)
    return re.sub(r'("|id=")(r-%s-)(\d+)(?=")' % sec, lambda m: m.group(1) + m.group(2) + str(mv(int(m.group(3)))), t)

def fmt(t):
    t = re.sub(r'((?:\{\w+\})+)', lambda m: '<sup class="cite">' + ','.join('@%s@' % k for k in re.findall(r'\{(\w+)\}', m.group(1))) + '</sup>', t)
    return re.sub(r'(>[^<]*)', lambda m: xr(m.group(1)), '>' + t)[1:]
assert 'm-bolus' not in s, 'already applied'
# 1. the block goes at the end of 49.4
a, b = h3span(s, 'x32-4'); e = len(s[:b].rstrip()); s = s[:e] + '\n\n' + fmt('\n'.join(BLOCK)) + s[e:]
# 2. a bolus line in each Dose row
for mid, old, new in ROWS:
    a, b = h3span(s, 'x32-4'); i = s.index('id="%s"' % mid, a, b); i = re.compile(r'<td[^>]*><strong>Dose</strong></td>').search(s, i, b).start(); j = s.index('</td></tr>', i)
    row = s[i:j]; add = fmt(new % SEE4())
    if old is None: row += add
    else: assert row.count(old) == 1, (mid, old); row = row.replace(old, add)
    s = s[:i] + row + s[j:]
# 3. pointers
for hid, start, t in PTR: e = after(s, hid, start); s = s[:e] + '\n' + fmt(P(t % SEE())) + s[e:]
# 4. the back-of-book Index
n = 'Bolus doses, pain and sedation, <strong>49.4</strong><br>\n'; k = [m.start() for m in re.finditer(r'(?<=\n)Braden Scale in the ICU, accuracy, ', s)]; assert len(k) == 1, len(k)
s = s[:k[0]] + xr(n) + s[k[0]:]

# ---- citations (Section 49 only)
sec = 's32'; h = re.search(r'<h2[^>]*\bid="%s"' % sec, s).start(); Lp = s.index('id="r-%s-1"' % sec, h)
keys = []
for m in re.compile(r'@([A-Z]{4})@').finditer(s, h, Lp):
    if m.group(1) in SRC and m.group(1) not in keys: keys.append(m.group(1))
assert set(keys) == set(SRC), keys
pos, new = [], {}
for j, k in enumerate(keys):
    p = s.index('@%s@' % k, h)
    hi = max([int(x[1] or x[0]) for x in re.findall(r'href="#r-%s-(\d+)">\d+(?:-(\d+))?' % sec, s[h:p])]); pos.append(hi); new[k] = hi + j + 1
s = shift_refs(s, sec, pos)
for k, n in new.items():
    li = [x for x in re.finditer(r'<li id="r-%s-(\d+)">' % sec, s) if int(x.group(1)) > n]
    at = li[0].start() if li else s.index('</ol>', s.index('id="r-%s-%d"' % (sec, n - 1)))
    s = s[:at] + '<li id="r-%s-%d">%s</li>\n' % (sec, n, SRC[k]) + s[at:]
    s = s.replace('@%s@' % k, '<a href="#r-%s-%d">%d</a>' % (sec, n, n))
for k, t in OLD.items():
    if '@%s@' % k in s:
        n = [x.group(1) for x in re.finditer(r'<li id="r-%s-(\d+)">(.*?)</li>' % sec, s, re.S) if pl(x.group(2)).startswith(t)]; assert len(n) == 1, (k, n)
        s = s.replace('@%s@' % k, '<a href="#r-%s-%s">%s</a>' % (sec, n[0], n[0]))
# AMA: several numbers in one citation go in ascending order
s = re.sub(r'(<sup class="cite">)((?:<a href="#r-s32-\d+">\d+</a>,?){2,})(</sup>)', lambda m: m.group(1) + ','.join(sorted(m.group(2).split(','), key=lambda x: int(re.search(r'>(\d+)', x).group(1)))) + m.group(3), s)
ids = [int(x) for x in re.findall(r'<li id="r-%s-(\d+)"' % sec, s)]; assert ids == list(range(1, len(ids) + 1)), ids
assert not re.search(r'@[A-Z]{4}@', s); print(sec, 'new sources', new, 'total', len(ids)); json.dump({sec: pos}, open(SHIFT_FILE, 'w'))

if KIND == 'index':
    t = 'ICU Bolus Doses: Pain and Sedation'
    m = re.search(r'\{"id":"m-remifentanil","t":"Remifentanil","ci":(\d+)\}', s); ci = m.group(1); s = s[:m.end()] + ',{"id":"m-bolus","t":"%s","ci":%s}' % (t, ci) + s[m.end():]
    a = '{"id":"m-remifentanil","t":"Remifentanil","g":"Analgesics and Sedatives","gn":"49.4","dd":null}'; assert s.count(a) == 1
    s = s.replace(a, a + ',{"id":"m-bolus","t":"%s","g":"Analgesics and Sedatives","gn":"49.4","dd":null}' % t)
    m = re.search(r'"idmap":(\{[^{}]*\})', s); d = json.loads(m.group(1)); d2 = {}
    for k, v in d.items():
        d2[k] = v
        if k == 'm-remifentanil': d2['m-bolus'] = v
    for r in re.findall(r'<li id="(r-%s-\d+)"' % sec, s): d2.setdefault(r, d[sec])
    raw = json.dumps(d2, ensure_ascii=False, separators=(',', ':') if '": ' not in m.group(1)[:60] else (', ', ': ')); s = s[:m.start(1)] + raw + s[m.end(1):]
    i = s.index('<h4 class="revdate">'); e = s.index('</table>', i)
    s = s[:e] + ''.join('<tr><td>%s</td><td><strong>%s</strong></td><td>%s</td></tr>\n' % (xr(r['sec']), r['type'], xr(r['what'])) for r in REV) + s[e:]
    m = re.search(r'"revsec":(\{.*?\]\})', s); d = json.loads(m.group(1))
    for r in REV:
        for n in (r['sec'].split('.')[0],): d[n] = [0, d.get(n, [0, 0])[1] + 1]
    s = s[:m.start(1)] + json.dumps(d, separators=(',', ':')) + s[m.end(1):]
open(OUT, 'w', encoding='utf-8', newline='').write(s); print('edits_bd', KIND, 'ok', len(s))
