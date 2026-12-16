# QG batch 1 content. Row = (html text, [cite numbers as shown in that subsection], phrase in the paragraph/cell the arrow opens)
# Rule: each row restates a sentence of the same subsection that carries those citation numbers. No uncited book lines.
GROUPS = [('dx', 'Recognize It'), ('rf', 'Red Flags'), ('do', 'Bedside Checklist')]
QG = {
  'x27-9': {
    'dx': [
      ('Diagnosis takes 2 of 3: typical pain, a lipase or amylase level over 3 times the upper limit of normal, or typical imaging.', [28], 'Diagnosis needs 2 of 3 findings'),
      ('Lipase is preferred. It does not track severity, so there is no need to trend it.', [28], 'Diagnosis needs 2 of 3 findings'),
      ('Pain intensity does not show how severe it is.', [28], 'Pain intensity and location do not correlate'),
      ('Early CT only for an unclear diagnosis or no improvement in 48 to 72 hours.', [28], 'Pain intensity and location do not correlate'),
    ],
    'rf': [
      ('Organ failure: systolic pressure under 90 mm Hg, Pao<sub>2</sub> under 60 mm Hg, creatinine over 2 mg/dL after fluids, or GI bleeding over 500 mL in 24 hours.', [28], 'Organ failure means shock'),
      ('Organ failure lasting over 48 hours means severe disease.', [28], 'In the revised Atlanta classification'),
      ('BUN 20 mg/dL or more, hematocrit 44% or more, or either one rising.', [28], 'Risk factors for severe disease'),
      ('SIRS or organ failure: monitored bed. Watch even mild disease closely for 48 hours.', [28], 'Risk factors for severe disease'),
      ('Flank or periumbilical bruising (Grey Turner or Cullen sign): poor prognosis.', [27], 'Flank bruising (Grey Turner sign)'),
    ],
    'do': [
      ('Moderate fluids, lactated Ringer preferred: up to 1.5 mL/kg per hour, or a 10 mL/kg bolus if hypovolemic.', [28], 'moderately aggressive fluid resuscitation'),
      ('Reassess volume often in the first 6 hours, then over 24 to 48 hours. Aim for a falling BUN.', [28], 'Most patients may need about 3 to 4 L'),
      ('Aggressive fluids after 24 hours, or once disease turns severe, may be harmful.', [28], 'Most patients may need about 3 to 4 L'),
      ('Pain: parenteral opioids.', [27], 'pain relief requires parenteral opioids'),
      ('Feed early: by mouth within 24 to 48 hours if mild; enteral over parenteral if severe (nasogastric is safe).', [28], 'In mild disease the ACG suggests early oral feeding'),
      ('No prophylactic antibiotics, even in severe disease.', [28], 'suggests against prophylactic antibiotics'),
      ('Check glucose and calcium.', [27], 'Hyperglycemia and hypocalcemia may occur'),
    ],
  },
  'x20-1': {
    'dx': [
      ('Sepsis: organ dysfunction (SOFA up 2 or more points) from a dysregulated response to infection.', [1], 'Sepsis is life-threatening organ dysfunction'),
      ('Septic shock: pressors needed for a MAP of 65 mm Hg or more, plus lactate over 2 mmol/L despite fluids.', [1], 'Sepsis is life-threatening organ dysfunction'),
      ('Do not screen with qSOFA alone; use NEWS2, MEWS or SIRS.', [2, 3], 'proposed as a bedside prompt'),
      ('No alert never rules sepsis out: one common model missed about two-thirds of cases.', [4], 'Treat any alert as a prompt to look'),
    ],
    'rf': [
      ('Hypotension or lactate 4 mmol/L or more: at least 30 mL/kg crystalloid within 3 hours.', [3, 7], 'At least 30 mL/kg crystalloid within the first 3 hours'),
      ('MAP under 65 mm Hg (60 to 65 is suggested for age 65 and older).', [3], 'initial target 65 mm Hg'),
      ('Norepinephrine climbing: vasopressin is added, then epinephrine if the MAP is still low.', [3], 'norepinephrine first; add vasopressin'),
      ('Shock or probable sepsis: antibiotics now, ideally within 1 hour.', [3], 'immediately, ideally within 1 hour'),
    ],
    'do': [
      ('Lactate drawn; repeat if high.', [3, 7], 'Measure lactate; remeasure if elevated'),
      ('At least 2 blood culture sets from different sites, before antibiotics if that causes no delay.', [3, 5], 'at least 2 sets from different sites'),
      ('Antibiotics on time; beta-lactams as prolonged infusions after the loading dose.', [3], 'Prolonged infusions of beta-lactams'),
      ('Balanced crystalloid over saline; adjusted or ideal weight if BMI is over 30.', [3], 'crystalloids alone over adding albumin'),
      ('Norepinephrine first; start it peripherally rather than wait for a central line.', [3], 'norepinephrine first; add vasopressin'),
      ('Trend lactate and capillary refill time.', [3], 'Serial lactate and capillary refill time'),
    ],
  },
  'x20-5': {
    'dx': [
      ('Hypotension, bronchospasm or laryngeal involvement after a likely allergen counts, even with no rash.', [14], 'Skin findings can be absent'),
    ],
    'rf': [
      ('Never sit or stand the patient up suddenly: death can follow within seconds.', [14], 'fatality can occur within seconds'),
      ('Antihistamines and steroids are adjuncts; they never replace or delay epinephrine.', [15], 'Antihistamines and corticosteroids are adjuncts'),
      ('Severe reaction or more than 1 dose of epinephrine: higher risk of a biphasic return.', [15], 'Observe for biphasic reactions'),
    ],
    'do': [
      ('Epinephrine first; no absolute contraindication.', [15, 16], 'Epinephrine is first-line, and there is no absolute contraindication'),
      ('0.01 mg/kg of 1 mg/mL IM in the mid-anterolateral thigh, up to 0.5 mg in adults; repeat every 5 to 15 minutes as needed.', [14], '0.01 mg/kg of 1 mg/mL'),
      ('IM, not subcutaneous: subcutaneous absorption is less reliable.', [16], '0.01 mg/kg of 1 mg/mL'),
      ('Supine with legs up, or position of comfort if short of breath.', [14], 'Position supine with legs elevated'),
      ('Wide-bore IV (14 to 16 gauge); 1 to 2 L of 0.9% saline fast, 5 to 10 mL/kg in the first 5 to 10 minutes.', [14], 'wide-bore IV (14 to 16 gauge)'),
      ('Observe until symptoms fully resolve; the team sets how long.', [15], 'Observe for biphasic reactions'),
    ],
  },  'x22-14': {
    'dx': [
      ('Sustained hypotension (systolic under 90 mm Hg for 30 minutes or more, or needing support) with signs of poor perfusion and adequate or raised filling pressures.', [39], 'Working definition'),
      ('Poor perfusion: cool extremities, mottling, urine under 30 mL/h, altered mentation, rising lactate.', [39], 'Working definition'),
      ('Acute MI, usually a large anterior infarction, is the most common cause.', [39], 'Acute MI (typically a large'),
    ],
    'rf': [
      ('A lactate that does not clear is linked to higher mortality.', [39], 'Serial lactate is checked'),
      ('Warm hands and a low SVR do not rule it out: warm patients carry a higher risk of sepsis and death.', [39], 'Some patients present warm and wet'),
    ],
    'do': [
      ('Serial lactate every 1 to 4 hours.', [39], 'Serial lactate is checked'),
      ('Urine output hourly.', [39], 'Serial lactate is checked'),
      ('A PA catheter is suggested when the diagnosis or management is unclear, or the shock does not respond.', [39], 'A pulmonary artery (PA) catheter is suggested'),
    ],
  },
  'x22-27': {
    'rf': [
      ('A MAP under 65 mm Hg or a systolic pressure under 90 mm Hg.', [78], 'Avoid hypotension'),
    ],
    'do': [
      ('Titrate Fio<sub>2</sub> to a saturation of 90% to 98%.', [78], 'Titrate Fio2'),
      ('Comatose survivors: a constant temperature of 32 to 37.5 °C for at least 36 hours, then active fever prevention.', [78, 79], 'Current AHA guidance supports'),
      ('Fever prevention still matters: hypothermia was no better than normothermia in TTM2.', [80], 'The TTM2 trial found no benefit'),
      ('Score shivering hourly with the Bedside Shivering Assessment Scale (0 to 3).', [81], 'Bedside Shivering Assessment Scale hourly'),
      ('Shivering, per order: acetaminophen, buspirone, IV magnesium and skin counterwarming first.', [82], 'Columbia anti-shivering protocol'),
    ],
  },
  'x22-28': {
    'dx': [
      ('The rate of accumulation matters more than the volume.', [38], 'the rate of accumulation'),
      ('Pulsus paradoxus over 10 mm Hg.', [38], 'Pulsus paradoxus over 10'),
      ('Echo is the diagnostic test: effusion with diastolic chamber collapse.', [38], 'Echocardiography is the diagnostic test'),
    ],
    'rf': [
      ('Diuretics, nitrates and aggressive sedation can precipitate arrest.', [38], 'Avoid anything that drops preload'),
    ],
    'do': [
      ('Definitive treatment is drainage: pericardiocentesis or a surgical window.', [38], 'Definitive treatment is drainage'),
    ],
  },
  'x29-3': {
    'dx': [
      ('HIT: platelets fall 30% or more from baseline (over 50% is typical).', [6], 'Fall of 30% or more from baseline'),
      ('DIC over weeks or months causes mainly clots; DIC over hours or days causes mainly bleeding.', [8], 'DIC that evolves slowly'),
    ],
    'rf': [
      ('Suspected HIT: every heparin source stops, flushes and heparin-coated lines included.', [7], 'In suspected heparin-induced thrombocytopenia'),
      ('HIT: warfarin waits until the platelets recover.', [7], 'In suspected heparin-induced thrombocytopenia'),
    ],
    'do': [
      ('HIT: start a non-heparin anticoagulant (argatroban, bivalirudin, fondaparinux or a DOAC).', [7], 'start a non-heparin'),
      ('DIC with severe bleeding: platelets when the count is falling fast or below 10 000 to 20 000/µL.', [8], 'With severe bleeding, platelets are given'),
      ('Cryoprecipitate when fibrinogen is below 100 mg/dL or falling fast.', [8], 'With severe bleeding, platelets are given'),
      ('Heparin for slow DIC with clots; usually not for fast DIC with bleeding.', [8], 'Heparin is used for slowly evolving DIC'),
    ],
  },
  'x37-5': {
    'dx': [
      ('Neutropenic fever: one temperature of 38.3 °C or more, or 38.0 °C or more for an hour.', [14], 'A single temperature of 38.3'),
      ('Inflammation may be absent, and fever may be the only warning before septic shock.', [14], 'The inflammatory response is absent'),
      ('Tumor lysis: high potassium, phosphate and uric acid, with low calcium and acute kidney injury.', [16], 'The laboratory triad'),
    ],
    'rf': [
      ('Tumor lysis can cause arrhythmia, tetany, seizure and death.', [16], 'The laboratory triad'),
      ('Calcium in tumor lysis only for symptoms: it precipitates with the high phosphate.', [16], 'treat hypocalcemia only'),
    ],
    'do': [
      ('Neutropenic fever: cultures and broad-spectrum antibiotics within 1 hour; do not wait for a source.', [15], 'Draw cultures and give broad-spectrum'),
      ('Tumor lysis: aggressive IV hydration is the mainstay.', [16], 'aggressive IV hydration is the mainstay'),
      ('Allopurinol to prevent; rasburicase for established or high-risk disease.', [16], 'aggressive IV hydration is the mainstay'),
      ('Dialysis for refractory derangement.', [16], 'aggressive IV hydration is the mainstay'),
    ],
  },
  'x30-5': {
    'rf': [
      ('Never give a calcium channel blocker with dantrolene: hyperkalemia and collapse can follow.', [45], 'Avoid calcium channel blockers with dantrolene'),
    ],
    'do': [
      ('Call the MHAUS hotline, 1-800-644-9737, staffed 24/7.', [45], 'MHAUS) hotline'),
      ('Dantrolene 2.5 mg/kg IV, repeated until the episode resolves.', [45], 'Initial dosing is commonly'),
      ('Classic dantrolene: each 20-mg vial needs 60 mL of sterile water and vigorous shaking.', [45], 'each 20-mg vial requires 60 mL'),
    ],
  },
  'x26-34': {
    'dx': [
      ('GCS 13 or more points to mild injury, 9 to 12 moderate, 8 or less severe.', [13], 'A GCS of 13 or more points'),
      ('Frequent, serial GCS checks, with changes noted.', [13], 'A GCS of 13 or more points'),
      ('ICP monitoring for salvageable patients with a GCS of 3 to 8 after resuscitation and an abnormal CT.', [10], 'ICP should be monitored in salvageable'),
    ],
    'rf': [
      ('Systolic pressure under 100 mm Hg (ages 50 to 69) or under 110 mm Hg (ages 15 to 49, or over 70).', [10], 'BTF fourth edition'),
      ('ICP above 22 mm Hg is treated.', [10], 'Treat ICP above 22'),
      ('No prophylactic hyperventilation to a Paco<sub>2</sub> of 25 mm Hg or less, and none in the first 24 hours.', [10], 'prolonged prophylactic hyperventilation'),
    ],
    'do': [
      ('Spo<sub>2</sub> 94% or more; Pao<sub>2</sub> 80 to 100 mm Hg.', [13], 'ACS 2024 initial targets'),
      ('CPP 60 to 70 mm Hg.', [10], 'Treat ICP above 22'),
      ('Paco<sub>2</sub> 35 to 45 mm Hg to start.', [13], 'ACS 2024 starts at a Paco2'),
      ('Head of bed 30 to 45 degrees; temperature 36 to 37.9 °C, with fever treated aggressively.', [13], 'raising the head of the bed'),
      ('Sodium 135 to 145 mEq/L to start.', [13], 'ACS 2024 starts with sodium'),
      ('No steroids: high-dose methylprednisolone raised mortality.', [10], 'Steroids are not recommended'),
    ],
  },
  'x27-16': {
    'dx': [
      ('DKA: glucose 200 mg/dL or more (or known diabetes), pH below 7.30 or bicarbonate below 18 mmol/L, and beta-hydroxybutyrate 3.0 mmol/L or more.', [43, 44], '200 mg/dL or more, or known diabetes'),
      ('HHS: glucose 600 mg/dL or more, pH 7.30 or higher, bicarbonate 15 mmol/L or more, effective osmolality above 300 mOsm/kg.', [44], '600 mg/dL or more (2024 criteria)'),
      ('Correct the sodium: add 1.6 mmol/L for every 100 mg/dL of glucose above 100.', [43], 'adds 1.6 mmol/L'),
    ],
    'rf': [
      ('Potassium below 3.5 mmol/L: insulin is held and potassium replaced first.', [43], 'holds insulin while K+'),
      ('HHS: glucose should fall no faster than 90 to 120 mg/dL per hour, and sodium no more than 10 mmol/L in 24 hours.', [43], 'Watch for cerebral edema'),
      ('Infection triggers 30% to 60% of HHS.', [43], 'look hard for infection'),
      ('Stopping the drip without overlap can send the patient back into DKA.', [43], 'subcutaneous basal insulin at least 1 to 2 hours'),
    ],
    'do': [
      ('Isotonic fluid 500 to 1,000 mL/h for the first 2 to 4 hours; smaller boluses in older adults or with heart or kidney failure.', [43], 'Fluids first in both'),
      ('Insulin 0.1 units/kg/h for DKA; 0.05 units/kg/h for HHS without acidosis.', [43], 'a fixed rate of 0.1 units/kg/h'),
      ('Replace potassium once it is below 5.0 mmol/L.', [43], 'holds insulin while K+'),
      ('Add dextrose when glucose falls below 250 mg/dL (about 300 in HHS).', [43], 'Add dextrose to the fluids'),
      ('DKA ends when the ketoacidosis resolves: beta-hydroxybutyrate under 0.6 mmol/L with pH 7.3 or more or bicarbonate 18 or more.', [43], 'The endpoint in DKA'),
      ('Basal insulin at least 1 to 2 hours before the drip stops.', [43], 'subcutaneous basal insulin at least 1 to 2 hours'),
    ],
  },
  'x22-50': {
    'dx': [
      ('4Ts score: 0 to 3 low, 4 to 5 intermediate, 6 to 8 high probability.', [265], 'the 4Ts total puts the probability'),
      ('Use the 4Ts, not gestalt; no testing or empiric treatment with a low score.', [266], 'strongly recommends using the 4Ts score'),
      ('PF4 immunoassay first; an optical density above 2.0 is strongly positive.', [265], 'optical density above 2.0'),
      ('On heparin, platelet counts from day 4 to day 14 (from day 0 if heparin in the last 30 days).', [266], 'suggests monitoring the platelet count from day 4'),
    ],
    'rf': [
      ('No platelet transfusion for the count alone at average bleeding risk.', [265], 'suggests against routine platelet transfusion'),
      ('No warfarin before the platelets recover.', [265], 'recommends against starting warfarin'),
    ],
    'do': [
      ('High-probability score or acute HIT: stop heparin and start a non-heparin anticoagulant at therapeutic intensity.', [266], 'For patients with a high-probability 4Ts score'),
      ('Argatroban 2 mcg/kg/min (0.5 in moderate or severe liver impairment); aPTT 1.5 to 3 times baseline, not over 100 seconds.', [267], 'The recommended initial argatroban dose'),
      ('Check the aPTT 2 hours after starting and after every change.', [267], 'advises checking the aPTT 2 hours'),
      ('Warfarin only after platelets reach about 150 × 10<sup>9</sup>/L, overlapped at least 5 days; a DOAC is suggested instead.', [265], 'recommends against starting warfarin'),
    ],
  },
  'x22-35': {
    'dx': [
      ('ECG: irregularly irregular rhythm with no distinct, repeating P waves.', [4], 'The diagnosis rests on an ECG'),
      ('New AF in sepsis was linked to more in-hospital strokes and deaths.', [126], 'Compared with septic patients who stayed out of AF'),
      ('AF that starts during an acute illness often comes back and needs follow-up.', [123], 'New AF that starts during an acute illness'),
    ],
    'rf': [
      ('Unstable from AF: immediate cardioversion is the treatment of choice.', [123], 'For a patient made unstable by AF'),
      ('No diltiazem or verapamil when the ejection fraction is under 40%.', [4], 'avoids diltiazem and verapamil when the ejection fraction'),
      ('AF for 48 hours or more: 3 weeks of anticoagulation, or imaging that excludes clot, before an elective cardioversion.', [4], 'recommends that AF lasting 48 hours or more'),
    ],
    'do': [
      ('Acute rate control: a beta blocker or a nondihydropyridine calcium channel blocker.', [4], 'recommends a beta blocker or a nondihydropyridine'),
      ('Stable without heart failure: resting rate under 100 to 110, guided by symptoms.', [4], 'guides the rate target by symptoms'),
      ('Esmolol half-life is about 9 minutes, so it wears off quickly if not tolerated.', [4], 'elimination half-life is about 9 minutes'),
      ('Digoxin or IV magnesium can be added; IV amiodarone in critical illness or decompensated heart failure.', [4], 'Digoxin can be considered when beta blockers'),
      ('Every shock: confirm it is synchronized to the QRS; start biphasic at 200 J or more.', [4], 'Confirm that the energy delivery is synchronized'),
    ],
  },
  'x22-38': {
    'dx': [
      ('Sustained VT: more than 30 seconds, or ended sooner because of instability.', [11], 'VT is called sustained when'),
      ('Polymorphic VT with a normal QT is most often acute ischemia.', [11, 13], 'Polymorphic VT with a normal QT is most often'),
      ('Torsades risk: QTc over 500 ms or up more than 60 ms, pauses, low potassium or magnesium, 2 or more QT-prolonging drugs.', [3], 'Risk climbs with a QTc over 500'),
    ],
    'rf': [
      ('QT lengthening after a pause, T-wave alternans, or new couplets: torsades warning signs.', [3], 'Warning signs on the monitor include'),
      ('Electrical storm: 3 or more episodes of sustained VT or VF, or appropriate ICD shocks, in 24 hours.', [13], 'Electrical storm is three or more'),
      ('Do not chase PVCs with drugs: suppressing them after MI increased deaths in CAST.', [10], 'In CAST, suppressing PVCs'),
    ],
    'do': [
      ('Pulseless VT: defibrillate as VF. Unstable VT with a pulse: synchronized cardioversion.', [12], 'Pulseless VT is treated as VF'),
      ('Torsades: magnesium sulfate 2 g IV, even with a normal magnesium level.', [105], 'Magnesium sulfate 2 g IV ended torsades'),
      ('Torsades: keep potassium about 4.5 to 5.0 mmol/L.', [3], 'Potassium is kept in the upper part'),
      ('Storm: look for ischemia, heart failure, low potassium or magnesium, QT-prolonging drugs, thyroid disease, infection, fever.', [13], 'Look for the trigger: acute ischemia'),
      ('Storm: beta blockade, usually with IV amiodarone, is the backbone.', [11, 13], 'Sympathetic blockade with beta blockers'),
    ],
  },
  'x22-44': {
    'dx': [
      ('A GRACE score over 140 marks high risk.', [18], 'GRACE estimates the risk of death'),
      ('Very high risk (shock, refractory pain, life-threatening arrhythmia, acute heart failure, recurrent dynamic ST changes): immediate angiography.', [18], 'The ESC lists the very high-risk features'),
      ('Accelerated idioventricular rhythm after reperfusion is common and usually needs no treatment.', [14], 'accelerated idioventricular rhythm is common after reperfusion'),
    ],
    'rf': [
      ('ST elevation down by less than half on the ECG 60 to 90 minutes after fibrinolysis: failed lysis, rescue PCI.', [18], 'An ECG 60 to 90 minutes after the bolus'),
      ('Pain returning after PCI: stent thrombosis is a recognized type of MI.', [19], 'stent thrombosis is a recognized type'),
    ],
    'do': [
      ('Primary PCI within 90 minutes of first medical contact, or 120 minutes with transfer.', [17], 'Primary PCI is preferred when it can be done within 90'),
      ('Fibrinolysis: door to needle in 30 minutes or less.', [29], 'the door-to-needle goal is 30 minutes'),
      ('DAPT with aspirin and an oral P2Y12 inhibitor for at least 12 months unless bleeding risk is high.', [17], 'Aspirin is loaded at 162 to 325 mg'),
      ('Oral beta blocker within 24 hours if no heart failure, low output or shock risk; high-intensity statin for all.', [17], 'An oral beta blocker within the first 24 hours'),
      ('Radial access over femoral, to cut bleeding and death.', [17], 'Radial access is recommended over femoral'),
    ],
  },
  'x22-47': {
    'dx': [
      ('Bedside profiles: warm or cold, wet or dry; the wet profiles carry a higher risk of death or urgent transplant.', [229], 'Nohria and Stevenson showed'),
      ('Look for the cause: ACS, hypertensive emergency, arrhythmia, an acute mechanical cause, PE, infection, tamponade.', [69], 'The ESC guideline lists the acute causes'),
    ],
    'rf': [
      ('Poor diuretic response: urine sodium under 50 to 70 mEq/L at 2 hours, or urine under 100 to 150 mL/h over 6 hours.', [69, 234], 'Diuretic response should be checked early'),
      ('Systolic under 90 mm Hg for 30 minutes or more with poor perfusion: cardiogenic shock.', [39], 'Cardiogenic shock is commonly defined'),
      ('High-dose IV furosemide no faster than 4 mg/min: rapid injection is linked to ototoxicity.', [237], 'at a rate not greater than 4 mg per minute'),
    ],
    'do': [
      ('Oxygen when Spo<sub>2</sub> is under 90% or Pao<sub>2</sub> under 60 mm Hg; NIV for respiratory distress, started early.', [69], 'Oxygen is recommended in acute heart failure'),
      ('IV furosemide 20 to 40 mg if new; 1 to 2 times the daily oral dose if already on a loop diuretic.', [69], 'an IV furosemide dose of 20 to 40 mg'),
      ('Vasodilators may be considered for symptoms when systolic pressure is above 110 mm Hg.', [69], 'IV vasodilators may be considered'),
      ('Mild kidney worsening during effective decongestion is not, by itself, a reason to stop.', [74], 'A mild to moderate worsening of kidney function'),
      ('Before discharge: follow-up within about 7 days, and kidney function and electrolytes checked.', [65], 'For patients hospitalized with heart failure, the 2022 guideline'),
    ],
  },
  'x22-48': {
    'dx': [
      ('Wells: 3 points each for DVT signs and PE as the likeliest diagnosis; 1.5 for heart rate over 100, recent immobilization or surgery, prior DVT or PE; 1 for hemoptysis and cancer.', [246], 'The Wells score for pulmonary embolism'),
      ('Proximal DVT on compression ultrasound with suspected PE is enough to start treatment.', [83], 'finding proximal DVT on compression ultrasound'),
      ('No shock, but RV dysfunction plus a raised troponin: intermediate-high risk, which can decompensate in the first days.', [83], 'patients without shock who have both RV dysfunction'),
    ],
    'rf': [
      ('RV failure: only a modest fluid challenge (500 mL or less over 15 to 30 minutes) if CVP is low; more volume can lower output.', [83], 'when the central venous pressure is low'),
      ('RV failure is prone to severe hypotension, so induction drugs that drop pressure are avoided.', [83], 'when the central venous pressure is low'),
      ('Lysis is contraindicated with any hemorrhagic stroke, ischemic stroke in 6 months, CNS tumor, major trauma, surgery or head injury in 3 weeks, or active bleeding.', [83, 255], 'lists these as absolute contraindications to fibrinolysis'),
    ],
    'do': [
      ('Intermediate or high probability: start parenteral anticoagulation (LMWH or fondaparinux preferred) while confirming.', [83, 247], 'recommends starting parenteral anticoagulation'),
      ('Heparin infusion: 80 units/kg bolus, then 18 units/kg/h, adjusted to the laboratory target.', [248], '80 units/kg bolus, then 18 units/kg/h'),
      ('Alteplase: 100 mg over 2 hours, or 0.6 mg/kg over 15 minutes (maximum 50 mg).', [83], 'lists the usual alteplase regimens'),
      ('High-risk PE with lysis contraindicated or failed: surgical embolectomy.', [83, 247], 'recommends surgical pulmonary embolectomy'),
      ('No routine IVC filter; consider one only with an absolute contraindication to anticoagulation or recurrence on it.', [83, 247], 'advises against routine IVC filters'),
    ],
  },
  'x22-52': {
    'dx': [
      ('Severe hypertension: above 180/120 mm Hg without acute target organ damage.', [273], 'retires the term hypertensive urgency'),
      ('Hypertensive emergency: severe hypertension with acute organ damage; ICU, continuous monitoring, staged lowering.', [273], 'For hypertensive emergency (severe hypertension'),
    ],
    'rf': [
      ('No intermittent IV or oral doses to drop a number fast when there is no organ damage.', [273], 'recommends against intermittent IV or oral'),
      ('Treating high inpatient pressures without symptoms was linked to more kidney and heart injury.', [281], 'In a propensity-matched cohort'),
      ('ICH: lowering systolic pressure below 130 mm Hg may be harmful.', [276], 'For spontaneous intracerebral hemorrhage of mild'),
    ],
    'do': [
      ('Emergency: systolic down no more than 25% in the first hour, then under 160/100 mm Hg over 2 to 6 hours, then 130 to 140 over 24 to 48 hours.', [273], 'The 2025 AHA/ACC guideline keeps these steps'),
      ('Aortic dissection: systolic under 120 mm Hg, IV beta blocker before any vasodilator.', [273, 275], 'recommends IV beta blockers for acute aortic dissection'),
      ('ICH: aim for 140 mm Hg, kept within 130 to 150, with smooth control.', [276], 'For spontaneous intracerebral hemorrhage of mild'),
      ('Stroke with thrombolysis: under 185/110 before and under 180/105 for 24 hours after.', [277], 'keeps blood pressure below 185/110'),
      ('Pregnancy or postpartum, 160/110 or more for 15 minutes: first-line drug within 30 to 60 minutes.', [278], 'American College of Obstetricians and Gynecologists (ACOG) advises'),
    ],
  },
  'x23-18': {
    'dx': [
      ('<i>Staphylococcus aureus</i> is the most common cause (31% in a large cohort).', [65], 'Staphylococcus aureus was the most common cause'),
      ('Transthoracic echo first; TEE if it is negative and suspicion remains, with a prosthetic valve or device, or before an oral switch.', [67], 'Transthoracic echocardiography is the first imaging test'),
      ('Echo is recommended in <i>S aureus</i> bacteremia.', [67], 'Echocardiography is recommended in patients with Staphylococcus'),
    ],
    'rf': [
      ('Aortic valve endocarditis with a new AV block or lengthening PR: think abscess.', [68], 'a new AV block or a prolonging PR interval'),
      ('Emboli (brain, spleen, lungs) are most likely before and in the first 2 weeks of antibiotics.', [67], 'Embolic events are a frequent complication'),
      ('Severe headache, seizure or new deficit: think mycotic aneurysm; imaging should include the vessels.', [68], 'Intracranial infectious (mycotic) aneurysms'),
      ('Heart failure or uncontrolled infection (abscess, enlarging vegetation, new AV block): surgery is recommended.', [67], 'recommends surgery for aortic or mitral'),
    ],
    'do': [
      ('At least 3 blood culture sets, 30 minutes apart, from separate venipunctures, before antibiotics.', [67], 'at least 3 sets of blood cultures drawn at 30-minute'),
      ('Empirical antibiotics after the cultures, then narrowed with infectious diseases guidance.', [67, 68], 'Empirical therapy for suspected endocarditis'),
      ('Antibiotics usually 2 to 6 weeks for a native valve, at least 6 weeks for a prosthetic valve.', [67], 'Antibiotic treatment of native valve endocarditis'),
      ('People who inject drugs: treat the substance use disorder too, including opioid use disorder medicines started in the hospital.', [72], 'emphasizes treating the substance use disorder'),
    ],
  },
  'x25-26': {
    'dx': [
      ('Hypoactive delirium is the most common type in ICU patients, and easy to miss.', [79], 'The most common type in adult ICU patients'),
      ('Hyperactive delirium is the least common: about 4% of adult ICU patients.', [79], 'Easily recognized, and the least common'),
      ('Drugs are a leading cause, especially anticholinergics and opioids; risk rises with 3 or more new drugs.', [80], 'Drugs are a leading precipitating cause'),
    ],
    'rf': [
      ('Longer delirium was linked to worse cognition at 3 and 12 months.', [81], 'A longer duration of delirium in the hospital'),
      ('30% to 50% of hospitalized patients with delirium die within 1 year.', [80], 'Among hospitalized patients with delirium, 30% to 50%'),
      ('Avoid benzodiazepines outside alcohol or benzodiazepine withdrawal.', [80], 'Outside alcohol or benzodiazepine withdrawal'),
    ],
    'do': [
      ('Analgesia first, with as little sedation as possible.', [52], 'Minimize sedation, especially benzodiazepines'),
      ('Enhanced mobilization or rehabilitation over usual care.', [62], 'suggests enhanced mobilization or rehabilitation'),
      ('Melatonin is suggested (conditional, low certainty).', [62], 'giving melatonin over no melatonin'),
      ('Antipsychotics only for distress or danger: in MIND-USA, haloperidol and ziprasidone did not reduce days with delirium.', [82], 'The median number of days alive without delirium'),
    ],
  },
  'x26-19': {
    'dx': [
      ('ICH: sudden headache, often during activity, with sudden, progressive deficits; small bleeds can mimic ischemic stroke.', [49], 'Symptoms typically begin with a sudden headache'),
      ('SAH: severe headache that peaks within seconds; a ruptured berry aneurysm causes about 85% of spontaneous SAH.', [48], 'The headache is usually severe and peaks within seconds'),
      ('A chronic subdural can build over weeks; contusions can enlarge over hours and days.', [32], 'A chronic subdural hematoma may appear'),
    ],
    'rf': [
      ('Blood in the ventricles can cause acute hydrocephalus, which predicts a worse outcome.', [49], 'When the blood ruptures into the ventricles'),
      ('Cerebellar hematoma over 3 cm: risk of midline shift or herniation.', [49], 'Posterior fossa hemorrhages cause cerebellar'),
      ('SAH: rebleeding is most common within 7 days; vasospasm risk peaks from 72 hours to 10 days.', [48], 'Rebleeding occurs most often within 7 days'),
      ('Cerebellar ICH with decline, brainstem compression, hydrocephalus or 15 mL or more: immediate surgical removal.', [21], 'For a cerebellar ICH with neurologic deterioration'),
    ],
    'do': [
      ('Frequent neuro checks for up to 72 hours after admission.', [21], 'It calls frequent neurologic assessments'),
      ('Treat low glucose; treat high glucose above 180 to 200 mg/dL.', [21], 'Glucose monitoring and treating hypoglycemia'),
      ('Continuous EEG for at least 24 hours is reasonable; no prophylactic antiseizure drugs.', [21], 'Continuous electroencephalogram (EEG) for at least 24 hours'),
      ('No corticosteroids for raised ICP.', [21], 'Corticosteroids should not be given for raised ICP'),
      ('With a DNAR order, limiting other treatment unasked is linked to higher mortality.', [21], 'Limiting other medical and surgical treatment'),
    ],
  },
  'x26-28': {
    'dx': [
      ('Status epilepticus: seizure activity for 5 minutes or more, or repeated seizures without return to baseline.', [58], 'Status epilepticus is seizure activity lasting 5'),
    ],
    'do': [
      ('First line at 5 to 20 minutes: lorazepam 0.1 mg/kg IV (max 4 mg, may repeat once), midazolam 10 mg IM (over 40 kg), or diazepam 0.15 to 0.2 mg/kg IV (max 10 mg).', [58], 'Lorazepam 0.1 mg/kg IV'),
      ('Second line at 20 to 40 minutes: fosphenytoin, valproate or levetiracetam, equally effective in ESETT.', [58, 74], 'Fosphenytoin 20 mg PE/kg'),
    ],
  },
  'x26-30': {
    'rf': [
      ('ICH: avoid dropping systolic pressure below 130 mm Hg, and avoid large swings.', [21], 'lowering to a target of 140'),
      ('SAH: do not fluid-restrict; it worsens delayed cerebral ischemia.', [43], 'Do not fluid-restrict after SAH'),
    ],
    'do': [
      ('ICH with systolic 150 to 220 mm Hg: target 140 (range 130 to 150), started within 2 hours.', [21], 'lowering to a target of 140'),
      ('Reverse anticoagulants fast: vitamin K plus 4-factor PCC for warfarin, 4-factor PCC for factor Xa inhibitors, idarucizumab for dabigatran, protamine for heparin.', [77], 'Reverse anticoagulants fast'),
      ('SAH: the aneurysm is secured within 24 hours.', [43], 'Secure the aneurysm within 24 hours'),
      ('Nimodipine 60 mg every 4 hours for 21 days, by mouth or tube only, never IV.', [43, 78], 'Nimodipine 60 mg every 4 hours'),
    ],
  },
  'x27-22': {
    'dx': [
      ('Hypernatremia: sodium above 145 mEq/L, in the ICU usually a shortage of free water.', [57, 58], 'Hypernatremia is a serum sodium level above 145'),
      ('Risk factors: invasive ventilation, fever, a diuretic, and more crystalloid.', [58], 'Risk factors for moderate or severe ICU-acquired'),
      ('Central DI: 3 to 30 L of urine a day, osmolality usually under 200 mOsm/kg, specific gravity under 1.005.', [63], 'Central DI makes 3 to 30 L'),
    ],
    'rf': [
      ('Brain injury: a high sodium may be the plan (155 to 160 mEq/L may be reasonable); ask the target first.', [65], 'The Neurocritical Care Society guideline says'),
      ('0.9% saline carries 154 mmol/L of chloride; large loads cause a normal-gap acidosis.', [61], '0.9% saline carries 154 mmol/L of chloride'),
      ('Chronic or unknown duration: correct over 48 hours, osmolality falling no faster than 0.5 mOsm/L an hour.', [57], 'When it is chronic or its duration is unknown'),
    ],
    'do': [
      ('Water deficit (L) = total body water × (sodium − target) ÷ target; recalculate with each new sodium.', [66, 67], 'Water deficit in liters'),
      ('Shock first: restore volume before free water.', [59], 'Shock comes first'),
      ('Euvolemic: free water as D5W or 0.45% saline.', [57], 'Euvolemic: free water as D5W'),
      ('Correct the sodium for hyperglycemia before judging it.', [59], 'Measure sodium, potassium, and glucose often'),
      ('Neuro checks: thirst, confusion, hyperreflexia, seizures.', [57], 'Neuro checks: thirst'),
    ],
  },
  'x30-1': {
    'dx': [
      ('PAWSS of 4 or more: high risk of seizures or DTs.', [2], 'A score of 4 or more means high risk'),
      ('CIWA-Ar measures severity and response; it does not diagnose withdrawal.', [1], 'It measures how severe withdrawal is'),
      ('CIWA-Ar: under 10 mild, 10 to 18 moderate, 19 or more severe.', [1], 'Medication now and closer monitoring'),
    ],
    'rf': [
      ('Severe withdrawal with seizures or delirium is complicated withdrawal.', [1], 'Medication now and closer monitoring'),
      ('Never hold glucose for thiamine: give them in any order or together.', [1], 'thiamine and glucose can be given in any order'),
      ('Dexmedetomidine is an adjunct for autonomic signs, not for withdrawal delirium.', [1], 'Alpha-2 agonists are adjuncts'),
    ],
    'do': [
      ('Score every 1 to 4 hours for the first 24 hours in moderate or severe withdrawal, then every 4 to 8 hours.', [1], 'ASAM suggests every 1 to 4 hours'),
      ('Benzodiazepines first line: they reduce seizures and delirium.', [1], 'Benzodiazepines are first-line because'),
      ('Thiamine for every ICU withdrawal patient, typically 100 mg IV or IM daily for 3 to 5 days.', [1], 'Prophylaxis is typically 100 mg'),
      ('Suspected Wernicke encephalopathy: thiamine 200 mg 3 times daily, preferably IV.', [5], 'Suspected Wernicke encephalopathy gets 200 mg'),
      ('Withdrawal seizure: a fast-acting IV benzodiazepine.', [1], 'A fast-acting IV benzodiazepine'),
      ('A quiet, evenly lit room.', [1], 'quiet, evenly lit room'),
    ],
  },
}
