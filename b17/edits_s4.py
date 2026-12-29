"""Build 17 (Dec 29, 2026): fills the gaps a new ICU nurse met in a competency checklist: epidural teaching (38.2), the prone turn step by
step (35.4), continuous bladder irrigation set-up (27.14), writing an event report (43.5), email, secure chat, and text (Section 11), and
what to know about pacing before you need it (33.5).

usage: python3 edits_s4.py IN OUT source    General source HTML, run LAST in build.sh, after ecg/edits_ecg.py
       python3 edits_s4.py IN OUT index     a built index.html (cloud rebuilds); also the Contents list, id lookup, Revision History, app.js cites
       python3 edits_s4.py IN OUT appjs     app-src/app.js alone (Quick Guide rows carry cite numbers)
       python3 edits_s4.py IN OUT pas       Reston's s11_pas.html (its own Section 11): only the Section 11 part
New sources take the number of their first citation, so later numbers in Sections 27, 38, and 43 move up (cite_shift.json is the record)."""
import re, sys, html, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT, KIND = sys.argv[1:4]
s = open(IN, encoding='utf-8', newline='').read()
SHIFT_FILE = os.path.join(HERE, 'cite_shift.json')
def pl(x): return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))).strip()
ACC = 'Accessed December 29, 2026.'
SRC = {
 'RCOA': ('s46', 'Royal College of Anaesthetists. <em>Epidural Pain Relief</em> [patient leaflet]. 5th ed. February 2020. %s https://www.rcoa.ac.uk/sites/default/files/documents/2020-03/05-EpiduralPainRelief2020web.pdf' % ACC),
 'HULL': ('s46', 'Hull University Teaching Hospitals NHS Trust. <em>Patient Controlled Epidural Analgesia (PCEA)</em> [patient leaflet HEY384/2025]. Updated April 30, 2025. %s https://www.hey.nhs.uk/patient-leaflet/patient-controlled-epidural-analgesia-pcea/' % ACC),
 'EKHL': ('s46', 'East Kent Hospitals University NHS Foundation Trust. <em>Patient Advice Following Epidural Analgesia</em> [patient leaflet EKH075]. Last reviewed October 2024. %s https://leaflets.ekhuft.nhs.uk/patient-advice-following-epidural-analgesia/html' % ACC),
 'ICSP': ('s43', 'Intensive Care Society and Faculty of Intensive Care Medicine. <em>Guidance For: Prone Positioning in Adult Critical Care</em>. November 2019. Accessed December 5, 2026. https://ics.ac.uk/asset/98E5C496-E36E-4E5D-9039DD23BB1363C2'),
 'ISLE': ('s43', 'Island Health. <em>Prone Positioning for Ventilated Patients</em> (Guideline 26.66G). Last revised December 12, 2025. %s https://www.phsa.ca/health-professionals-site/PublishingImages/health-professionals/clinical-resources/critical-care/Island%%20Health%%20Guideline%%20Prone%%20Positioning%%20for%%20vented%%20patients.pdf' % ACC),
 'BAUS': ('s27', 'British Association of Urological Surgeons. Bladder washout and irrigation [trainee resource]. BAUS. %s https://www.baus.org.uk/trainees/bladder_washout_irrigation.aspx' % ACC),
 'NPSD': ('sPRO', 'Agency for Healthcare Research and Quality. Network of Patient Safety Databases: dashboard information. AHRQ. %s https://www.ahrq.gov/npsd/data/dashboard/info.html' % ACC),
 'CMSE': ('sPRO', 'Centers for Medicare &amp; Medicaid Services. AHRQ Common Formats: information for hospitals and state survey agencies. S&amp;C 13-19-Hospitals. March 15, 2013. %s' % ACC),
 'NSOS': ('sPRO', 'Saver C. Incident reports: a safety tool. Nurses Service Organization. %s https://nso.com/Learning/Artifacts/Articles/Incident-reports-A-safety-tool' % ACC),
 'SMAL': ('s11', 'Small W, Iturrate E, Austrian J, Genes N. Electronic health record messaging patterns of health care professionals in inpatient medicine. <em>JAMA Netw Open</em>. 2023;6(12):e2349136. doi:10.1001/jamanetworkopen.2023.49136'),
 'WVUC': ('s11', 'West Virginia University Health Sciences. Secure Chat [electronic medical record resources]. %s https://hsc.wvu.edu/hub/medicine/faculty-staff/wellbeing-for-school-of-medicine-physician-faculty/electronic-medical-record-resources/secure-chat/' % ACC),
 'LEEJ': ('s11', 'Lee JL, Kara A, Huffman M, et al. Qualitative analysis of team communication with a clinical texting system at a midwestern academic hospital. <em>Appl Clin Inform</em>. 2022;13(2):391-397. doi:10.1055/s-0042-1744389'),
 'CMST': ('s11', 'Centers for Medicare &amp; Medicaid Services. Texting of patient information and orders for hospitals and CAHs. QSO-24-05-Hospital/CAH. February 8, 2024. %s' % ACC),
 'HHSE': ('s11', 'US Department of Health and Human Services, Office for Civil Rights. Does the Security Rule allow for sending electronic PHI (e-PHI) in an email or over the internet? HIPAA FAQ 2006. Content last reviewed July 26, 2013. %s' % ACC),
 'PAGT': ('s11', 'Pagana KD. How to keep your communications professional. <em>Am Nurse Today</em>. 2012;7(9). %s https://www.myamericannurse.com/how-to-keep-your-communications-professional/' % ACC),
 'PAGE': ('s11', 'Pagana KD. E-mail etiquette. <em>Am Nurse Today</em>. 2007;2(7). %s https://www.myamericannurse.com/e-mail-etiquette/' % ACC),
}
OLD = {'JCPX': ('s46', 'The Joint Commission. Patient controlled analgesia by proxy.'), 'INSQ': ('s46', 'Nickel B, Gorski L'), 'LAST': ('s46', 'Neal JM, Neal EJ'),
       'ACIB': ('s27', 'Agency for Clinical Innovation, Urology Network.'), 'PRSV': ('s43', 'Gu&eacute;rin C'), 'MINN': ('sPRO', 'US Department of Health and Human Services, Office for Civil Rights. Minimum necessary')}
O2 = lambda a: a + '<span class="smcp">o</span><sub>2</sub>'
IVA = lambda t: '<div class="iva"><strong>Institutional Variation Alert.</strong> %s Follow your unit’s policy and confirm it with your preceptor or educator.</div>' % t
def table(w, head, rows, note=''):
    h = ''.join('<th style="width:%d%%">%s</th>' % x for x in zip(w, head))
    b = ''.join('<tr>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>\n' for r in rows)
    return '<div class="tw"><table data-kt="1">\n<tr>%s</tr>\n%s</table></div>' % (h, b) + ('<p class="tabnote">Abbreviations: %s</p>' % note if note else '')
L = lambda tag, items, c='': '<%s%s>\n%s</%s>' % (tag, c, ''.join('<li>%s</li>\n' % i for i in items), tag)
STEPS = lambda items: L('ol', items, ' class="steps"')
H = lambda n, t: '<h4 class="pill c%d">%s</h4>' % (n, t)
P = lambda t: '<p>%s</p>' % t

EPI = [H(1, 'Teaching the Patient and Family'),
 P('Teach when the patient is awake and comfortable, use your hospital’s handout, and repeat it after any change to the infusion. (Working practice.)'),
 table((24, 76), ('What to cover', 'Plain words you can use'), [
  ('What it is', '"A thin, soft tube in your back gives pain medicine through a pump, close to the nerves that carry the pain."{RCOA}'),
  ('What to expect', '"Your legs may feel heavy or numb. Feeling comes back within a few hours after the pump stops."{RCOA} Low blood pressure, itching, nausea, and trouble passing urine are common.{RCOA}'),
  ('The button, if there is one', '"Press it when you start to hurt. The pump has a lockout, so it will not give a dose too soon."{HULL}'),
  ('Only the patient presses it', 'Say this to every visitor: "Please do not press the button for them, even if they look uncomfortable. Call me instead." The Joint Commission warns that dosing by proxy can cause serious harm.{JCPX}'),
  ('Checks', '"I will ask you to bend your knees and lift your legs, and I will test where you feel cold, day and night." Explain that waking them for a check is part of keeping them safe. (Working practice.)'),
  ('Moving', '"Do not get up alone. Call first, every time." Ask the patient not to pull on the tubing or the tape. (Working practice.)'),
  ('Before placement or removal', 'Ask about every medicine, blood thinners by name, and alcohol.{INSQ}')]),
 P('<strong>Call me right away if you notice:</strong>'),
 L('ul', ['pain that changes or is not controlled, or a new or worse side effect or a fever{INSQ}',
  'legs that become weaker, heavier, or more numb than before, new back pain, or a change in bladder or bowel control (see the emergencies above)',
  'numbness around the mouth, a metallic taste, or ringing in the ears{LAST}',
  'a headache that is worse sitting up and better lying flat{RCOA}',
  'unusual sleepiness or slow breathing: teach the family to call for these, because the patient may not notice (working practice)']),
 H(2, 'After the Catheter Comes Out'),
 P('Teaching does not stop at removal. A United Kingdom hospital leaflet tells patients that nerve damage from an infection or a hematoma can appear up to 2 weeks later.{EKHL} It asks them to report these at once: tell the nurse if still in the hospital, or go to the nearest emergency department if at home.{EKHL}'),
 L('ul', ['numb or weak legs, or being unable to bear weight{EKHL}', 'redness, pus, tenderness, or pain where the catheter was{EKHL}', 'a high temperature or a stiff neck{EKHL}', 'trouble passing urine, or loss of bowel control{EKHL}']),
 P('<strong>Check that it landed.</strong> Ask the patient and one family member to tell you, in their own words, who may press the button, what they would call you about, and why the patient should not get up alone. Document what you taught, to whom, and what they said back. (Working practice.)'),
 IVA('Who manages the epidural and answers calls at night, the assessment schedule, who may give boluses or remove the catheter, the walking rules, and the patient handout vary.')]

PRO = [H(0, 'The Turn, Step by Step'),
 P('This sequence follows the United Kingdom intensive care guidance for turning a patient with sheets.{ICSP} The indications, contraindications, swimmer position, and the plan for an arrest while prone are in 25.18. Read it before you are needed at the bedside, then follow your own unit’s checklist.'),
 STEPS([
  '<strong>Huddle.</strong> Hold one before every episode to review the indication, the airway plan, and the equipment.{ISLE} Have at least 5 people, with the airway lead at the head calling the turn.{ICSP} Say out loud who holds which side, which way the patient turns, and what you will do if the tube comes out. (Working practice.)',
  '<strong>Check the airway.</strong> Tube secured, depth noted, last laryngoscopy grade known, suction and difficult airway equipment ready, and 100% oxygen.{ICSP}',
  '<strong>Check the patient.</strong> Arterial blood gas (ABG) done, deep sedation (RASS &minus;5) with paralysis considered, and vasopressors ready.{ICSP}',
  '<strong>Clear the lines.</strong> Stop nonessential infusions, stop the feed and aspirate the gastric tube, and place chest drains below the patient.{ICSP}',
  '<strong>Set up the sheets.</strong> Patient flat on a clean sheet over a slide sheet, with the arm nearest the ventilator tucked under the buttock. Take off the front ECG electrodes. Place pillows over the chest, the iliac crests, and the knees.{ICSP}',
  '<strong>Wrap.</strong> Lay a second clean sheet on top, leaving the head and neck uncovered, and roll the edges of both sheets tightly together so that the patient and the pillows move as one.{ICSP}',
  '<strong>Slide, then turn.</strong> On the airway lead’s call, slide the patient to the edge of the bed away from the ventilator. On the next call, turn 90 degrees onto the side and change grips. On the next, finish the turn to prone, with the face toward the ventilator.{ICSP}',
  '<strong>Airway first.</strong> Before anyone lets go, check that the tube is not kinked and that there is a capnography trace. Then reattach the ECG.{ICSP}',
  '<strong>Position.</strong> Center the patient, put an absorbent pad under the head, set the swimmer position, and tilt the bed to 30 degrees reverse Trendelenburg.{ICSP}',
  '<strong>Skin and lines, head to toe.</strong> Eyes, ears, endotracheal tube, gastric tube, genitals, urinary catheter, and every line, so that nothing is pressed or lain on.{ICSP}',
  '<strong>Recheck.</strong> This guidance repeats the ABG 20 to 30 minutes after the turn.{ICSP} Restart what you stopped, and write down the time prone.']),
 H(1, 'Moving the Head, and Turning Back Supine'),
 L('ul', ['Changing the side the head faces takes at least 3 people, one of them on the airway.{ICSP}',
  'Turn back with the same preparation as the first turn, ideally in the morning with senior staff present.{ICSP}',
  '<strong>When:</strong> one Canadian guideline turns the patient back when the P/F ratio stays above 150 for at least 4 hours, or if a contraindication develops.{ISLE} PROSEVA used its own stopping rule (25.18).',
  '<strong>Stop early:</strong> sustained desaturation, hypotension, or an arrhythmia can end a session early.{ISLE} Call for help and tell the airway lead first. (Working practice.)',
  '<strong>Document:</strong> the indication, how the patient tolerated it, and the response,{ISLE} plus the times, the tube depth before and after, and the skin front and back. (Working practice.)',
  '<strong>Prepare the family.</strong> Before they walk in, tell them that the patient is face down, that the face may be swollen, and why it is being done. (Working practice.)']),
 IVA('The checklist, team size, who holds the head, sheet or lift method, ABG timing, and the rule for turning back vary.')]

CBI = [H(1, 'Setting It Up'),
 STEPS([
  '<strong>Read the order:</strong> the solution, the rate or the color to aim for, and when to stop. The usual solution is 0.9% sodium chloride.{ACIB} Ask who to call at night. (Working practice.)',
  '<strong>Check the catheter.</strong> It must be a 3-way catheter, preferably 20 to 22 French.{BAUS} Confirm that it is in place and draining before you start.{BAUS} If it is not draining, do not start: call.',
  '<strong>Hang and prime.</strong> Hang two 3 L bags on a Y-type irrigation set, and prime the tubing to remove the air.{BAUS}',
  '<strong>Connect.</strong> Use aseptic technique, clean the irrigation port, and connect the set to it.{ACIB} Then trace the line by hand from the bag to that port and label it as bladder irrigation: a bag on a pole looks like an intravenous (IV) bag. (Working practice.)',
  '<strong>Start.</strong> Open one bag at a time{BAUS} and set the rate with the roller clamp.{ACIB} Stay and watch: what goes in should come out.',
  '<strong>Write it down.</strong> The start time, each bag, the volumes in and out, the color, clots, and pain.{ACIB}']),
 P('<strong>Teach the patient:</strong> "You may feel that you need to go, even with the catheter in. Tell me right away if your belly feels full or hurts, or if you leak around the catheter. Please do not pull on the tubing." (Working practice.)'),
 H(2, 'When to Call, and When It Stops'),
 L('ul', ['<strong>Call urology</strong> if the urine is not clearing, the irrigation is not running, or the patient looks unwell.{BAUS} Have the volumes, the color, the vital signs, and the last hemoglobin ready. (Working practice.)',
  '<strong>Stopping takes an order.</strong> The usual test is to turn the irrigation off and watch: the urine stays light pink or clear, there are no clots in the bag, and the hemoglobin is stable.{BAUS}']),
 IVA('The solution and bag size, the irrigation set, who may irrigate by hand, the color scale, and the stopping steps vary.')]

EVT = [H(1, 'What Belongs in an Event Report'),
 P('A 2012 federal review found that hospital staff had not reported 86% of adverse events to their own hospital’s system, largely because they were not sure what to report.{CMSE} The national definitions help. All 3 types belong in the system:'),
 table((22, 40, 38), ('Type', 'What it means', 'ICU example'), [
  ('Incident', 'It reached the patient, with or without harm{NPSD}', 'An infusion ran at the wrong rate for an hour and the patient was fine'),
  ('Near miss', 'It did not reach the patient{NPSD}', 'The scanner caught the wrong drug before you gave it'),
  ('Unsafe condition', 'Anything that makes an event more likely{NPSD}', 'Two look-alike vials stocked side by side; a bed alarm that does not sound')]),
 P('You do not have to decide whether it could have been prevented. CMS says that staff should not be expected to.{CMSE} When you are not sure, report it. (Working practice.)'),
 H(2, 'Writing the Report'),
 STEPS([
  '<strong>Patient first, then write.</strong> Do it as soon as the patient is safe, and within 24 hours.{NSOS} The same shift is best, while you still remember the times.',
  '<strong>Gather the facts:</strong> date, time, place, who was affected, who saw it, who was told, the patient’s condition, and what was done.{NSOS} For a device, add its asset number, and keep the device, the tubing, and the packaging. (Working practice.)',
  '<strong>Tell it in time order.</strong> Write only what you saw or know for certain, and put other people’s words in quotation marks.{NSOS}',
  '<strong>Leave out</strong> guesses, opinions, blame, and ideas for preventing the next one.{NSOS} Write "found on the floor next to the bed," not "fell out of bed."{NSOS}',
  '<strong>Keep the 2 records apart.</strong> The medical record gets the clinical facts and the care you gave. It never mentions the report.{NSOS}',
  '<strong>Close the loop.</strong> Tell your charge nurse that you filed it, and ask your manager later what came of it. (Working practice.)']),
 table((50, 50), ('Weak', 'Better'), [
  ('"Previous shift was careless and let the norepinephrine run dry. Patient almost coded."',
   '"0710: norepinephrine bag empty, pump alarming. MAP 54 at 0711. New bag running at 0713. MAP 68 at 0720. Charge nurse and Dr. Lee told at 0714. The last bag change on record was 0130."')],
  'MAP, mean arterial pressure.')]

MSG_BODY = [
 P('Pick the channel by how fast you need an answer, not by what is easiest to send.'),
 table((38, 24, 38), ('What you need', 'Use', 'Why'), [
  ('The patient is unstable or changing', 'Rapid response, or a phone call', 'Secure chat should not be used for urgent or emergent issues.{SMAL}'),
  ('An answer this shift; the patient is stable', 'Secure chat or a page', 'If nobody answers, call. A sent message does not mean that it was read.{WVUC}'),
  ('Something the team should know, with nothing to do', 'Rounds, or a note', 'Hospitalists and nurses in one study found "FYI" messages disruptive.{LEEJ}'),
  ('Schedules, classes, forms, thanks', 'Work email', 'It can wait until the reader has time.')],
  'FYI, for your information.'),
 P('The "use" column is working practice; your hospital may set its own rules.'),
 H(1, 'Patient Information'),
 L('ul', ['The Centers for Medicare &amp; Medicaid Services (CMS) allows a care team to text patient information, and orders, only through a secure platform that complies with the Health Insurance Portability and Accountability Act (HIPAA). It still prefers orders to be entered in the computer.{CMST} Your hospital can be stricter.',
  'Never use your own phone’s text messages, a group chat app, or a personal email account for anything about a patient, including a room number with a story or a photo of a screen. (Working practice; more in 43.4.)',
  'HIPAA does not ban email, but the hospital must protect patient information that is sent that way.{HHSE} Leave it out of email unless your policy tells you how to send it. Never put it in the subject line. (Working practice.)',
  'Chat does not replace the medical record. Document the change, who you told, and the plan.{WVUC}']),
 H(2, 'A Secure Chat That Gets an Answer'),
 STEPS(['Check that you have the right person, and that they are on now.{WVUC}',
  'Attach the right patient, and include the patient’s name and your callback number.{LEEJ}',
  'Put what you need, and by when, in the first line. Then give the numbers that support it. One topic per message. (Working practice.)',
  'If there is no answer in the time you gave, call. (Working practice.)']),
 table((36, 64), ('Weak', 'Better'), [
  ('"hey, K is low in 7"', '"Mr. Reyes, room 7: need potassium replacement orders by 0500. K 3.1 at 0405 (3.8 yesterday), creatinine 0.9, on furosemide, a few new PVCs, BP 118/64. Central line in place. [Your name], RN, ext. [number]."')],
  'BP, blood pressure; K, potassium; PVC, premature ventricular contraction; RN, registered nurse.'),
 H(3, 'Professional Email and Text'),
 L('ul', ['Make the subject line specific: "Shift swap request, March 14," not "Hi" or "Question."{PAGE}',
  'Open with a greeting and end with a closing and your contact information. Keep it short and polite.{PAGT}',
  'Put the request in the first 2 lines, with the date you need an answer. (Working practice.)',
  'Do not write in all capitals, and use "reply all" only when everyone needs it.{PAGE}',
  'Assume that any message could be forwarded. Never answer while you are angry.{PAGE} Write it, wait, and read it again, or go and talk in person. (Working practice.)',
  'Before you text a coworker, think about the hour: it may wake someone. Do not expect an instant answer, and call if it is time-sensitive.{PAGT}']),
 '<div class="box"><p><strong>An email you can copy.</strong></p><p><strong>Subject:</strong> Request to reschedule check-in, week of March 9</p><p>Good morning, [name]. I am scheduled to work on Tuesday, March 10, so I cannot make our 1000 check-in. Could we meet on Wednesday or Thursday that week, any time before 1400? I will bring my updated competency list. Please let me know by Friday which day works. Thank you, [your name], RN, ICU, [phone]</p></div>',
 IVA('The approved messaging platform, whether texted orders are allowed, who answers after hours, how fast an answer is expected, and email and phone rules vary.')]
MSG = ['<h3 id="x11-msg"><span class="h3ttl">Email, Secure Chat, and Text</span></h3>'] + MSG_BODY

PAC = [H(0, 'Know These Before You Need Them'),
 P('Find the answers on a quiet shift, because a patient who needs pacing will not give you time to look. (Working practice.)'),
 L('ul', ['Which defibrillators on your unit can pace, and where the pacing pads and a spare set are.',
  'Where the temporary pacing generator (the box for transvenous and epicardial wires), its cables, and its spare battery are kept, and who signs them out.',
  'Which safety margin your policy uses once you have capture. The sources above differ, so do not guess at the bedside.',
  'Whether a nurse may start transcutaneous pacing before the provider arrives, and at what rate.',
  'What you will ask for to treat the pain, and who can order it fast.'])]

# (h3 id, element that starts with, items): items go in right after that element
ED = [('x27-14', 'Titrate the rate', CBI), ('x41-5', 'Suboptimal electrode placement', None), ('x43-4', '@Before turning', PRO),
      ('x46-2', 'Only preservative-free drugs', EPI), ('xPRO-5', 'The second victim.', EVT)]
REV = [
 {'sec': '11', 'type': 'Added', 'what': 'A new subsection, Email, Secure Chat, and Text: which channel to use, what may be sent about a patient, and examples. Seven sources added.'},
 {'sec': '27.14', 'type': 'Added', 'what': 'Setting up continuous bladder irrigation step by step, what to teach, when to call, and when it stops. One source added; later source numbers in Section 27 move up.'},
 {'sec': '33.5', 'type': 'Added', 'what': 'A short list of what to find out about pacing on your unit before you need it.'},
 {'sec': '35.4', 'type': 'Added', 'what': 'The prone turn step by step, moving the head, and turning back supine. Two sources added.'},
 {'sec': '38.2', 'type': 'Added', 'what': 'Epidural teaching for the patient and family, including who may press the button and what to watch for after the catheter comes out. Three sources added; later source numbers in Section 38 move up.'},
 {'sec': '43.5', 'type': 'Added', 'what': 'What belongs in an event report and how to write one. Three sources added; later source numbers in Section 43 move up.'},
]

# ---- helpers (from ecg/edits_ecg.py) ----
def h3span(t, hid):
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
        for m in re.compile(r'<(p|ul|ol)\b[^>]*>').finditer(t, a, b):
            e = elend(t, m.start(), m.group(1))
            if pl(t[m.start():e]).startswith(start): hits.append(e)
    assert len(hits) == 1, (hid, start, len(hits)); return hits[0]
NUMID = {}
for m in re.finditer(r'<h3[^>]*\bid="(x[^"]+)"[^>]*>\s*(?:<span class="h3num">)?(\d+\.\d+)', s): NUMID.setdefault(m.group(2), m.group(1))
NUMID.setdefault('43.4', 'xPRO-4')
def xr(t):
    if KIND not in ('index', 'pas'): return t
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
def write(): open(OUT, 'w', encoding='utf-8', newline='').write(s); print('edits_s4', KIND, 'ok', len(s))
if KIND == 'appjs':
    for sec, pos in json.load(open(SHIFT_FILE)).items():
        if pos: s = shift_refs(s, sec, pos)
    write(); sys.exit()
def block(items):
    out = '\n' + '\n'.join(items)
    out = re.sub(r'((?:\{\w+\})+)', lambda m: '<sup class="cite">' + ','.join('@%s@' % k for k in re.findall(r'\{(\w+)\}', m.group(1))) + '</sup>', out)
    return re.sub(r'(>[^<]*)', lambda m: xr(m.group(1)), out)

assert 'x11-msg' not in s, 'already applied'
if KIND != 'pas':
    # 33.5: the new list goes after the Institutional Variation box, before the Advanced box
    a, b = h3span(s, 'x41-5'); i = s.index('<div class="iva">', a, b); e = elend(s, i, 'div'); s = s[:e] + block(PAC) + s[e:]
    for hid, start, items in ED:
        if items: e = after(s, hid, start); s = s[:e] + block(items) + s[e:]
    # the behaviors table in 32.4 points to the new text
    a, b = h3span(s, 'x40-4'); seg = s[a:b]
    for lab, old, new in (('Communicate in SBAR', '<td>11</td>', '<td>11 (calls; email, secure chat, and text)</td>'), ('Quality and safety', '<td>14</td>', '<td>14; %s (event reports)</td>' % xr('43.5'))):
        j = seg.index('<tr><td>' + lab); k = seg.index(old, j); assert k < seg.index('</tr>', j), lab
        seg = seg[:k] + new + seg[k + len(old):]
    s = s[:a] + seg + s[b:]
m = [x for x in re.finditer(r'<h3[^>]*>(?:(?!</h3>).)*Your Other Essential Relationships(?:(?!</h3>).)*</h3>', s, re.S)]; assert len(m) == 1, len(m)
head = block(MSG).lstrip('\n')
if 'h3ttl' not in m[0].group(0): head = re.sub(r'<h3 id="x11-msg"><span class="h3ttl">(.*?)</span></h3>', r'<h3 id="x11-msg">\1</h3>', head)
s = s[:m[0].start()] + head + '\n\n' + s[m[0].start():]

# ---- citations: number each new source by where it is first cited ----
shifts = {}
SECS = ('s11',) if KIND == 'pas' else ('s11', 's27', 's43', 's46', 'sPRO')
for sec in SECS:
    h = re.search(r'<h2[^>]*\bid="%s"' % sec, s).start(); Lp = s.index('id="r-%s-1"' % sec, h)
    keys = []
    for m in re.compile(r'@([A-Z]{4})@').finditer(s, h, Lp):
        if m.group(1) in SRC and m.group(1) not in keys: keys.append(m.group(1))
    pos, new = [], {}
    for j, k in enumerate(keys):
        assert SRC[k][0] == sec, k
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
        if sc == sec and '@%s@' % k in s:
            n = re.search(r'<li id="r-%s-(\d+)">%s' % (sec, re.escape(txt)), s).group(1)
            s = s.replace('@%s@' % k, '<a href="#r-%s-%s">%s</a>' % (sec, n, n))
    ids = [int(x) for x in re.findall(r'<li id="r-%s-(\d+)"' % sec, s)]
    assert ids == list(range(1, len(ids) + 1)), (sec, ids[:80])
    print(sec, 'new sources', new, 'total', len(ids))
assert not re.search(r'@[A-Z]{4}@', s), re.search(r'@[A-Z]{4}@', s).group(0)
if KIND != 'pas': json.dump(shifts, open(SHIFT_FILE, 'w'))

if KIND == 'index':
    a = '{"id":"s11-h3","num":"","t":"Your Other Essential Relationships"}'; assert s.count(a) == 1
    s = s.replace(a, '{"id":"x11-msg","num":"","t":"Email, Secure Chat, and Text"},' + a)
    m = re.search(r'"idmap":(\{[^{}]*\})', s); d = json.loads(m.group(1)); d2 = {}
    for k, v in d.items():
        if k == 's11-h3': d2['x11-msg'] = v
        d2[k] = v
    for sec in SECS:
        for r in re.findall(r'<li id="(r-%s-\d+)"' % sec, s): d2.setdefault(r, d[sec])
    raw = json.dumps(d2, ensure_ascii=False, separators=(',', ':') if '": ' not in m.group(1)[:60] else (', ', ': '))
    s = s[:m.start(1)] + raw + s[m.end(1):]
    i = s.index('<h4 class="revdate">'); e = s.index('</table>', i)
    rows = ''.join('<tr><td>%s</td><td><strong>%s</strong></td><td>%s</td></tr>\n' % (xr(r['sec']), r['type'], r['what']) for r in REV)
    s = s[:e] + rows + s[e:]
    m = re.search(r'"revsec":(\{.*?\]\})', s); d = json.loads(m.group(1))
    for r in REV:
        n = re.match(r'(\d+)(?:\.\d+)?$', r['sec'])
        if n: d[n.group(1)] = [0, d.get(n.group(1), [0, 0])[1] + 1]
    s = s[:m.start(1)] + json.dumps(d, separators=(',', ':')) + s[m.end(1):]
write()
