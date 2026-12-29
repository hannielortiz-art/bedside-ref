# "What's new" release notes for the Bedside Ref app (build G1, Nov 25, 2026).
#
# Newest first. Each entry is shown once, as a short sheet, to anyone whose last-seen app version is older than its
# 'since', and every entry is listed on the What's new page (#/news, menu). Changes to the book's own text are not
# listed here; they are in the Revision History at the end of the book.
#
# 'since' is a build version in the form YYYY-MM-DD.HHMM (New York time). Set it to the version of the first build
# that has the change. When the last published build is from an earlier day, the build date at .0000 works
# (for example '2026-12-02.0000'). build_app.py checks the form, the order (newest first) and that no 'since' is
# later than the version being built.
#
# Write items about what the app does, in plain words. No clinical claims here: a clinical number or recommendation
# belongs in the book, with its source. No hospital or state names (General edition).
NEWS = [
    {'date': 'December 29, 2026', 'since': '2026-12-29.1609', 'items': [
        '49.4 now ends with ICU Bolus Doses: adult bolus ranges, push rates, and repeat times for 11 drugs, how to give a bolus step by step, and when to call.',
        'The Dose row of each pain and sedation drug in 49.4 now has a bolus line, and 25.21, 25.23, 31.14, and 50.5 link to it.',
    ]},
    {'date': 'December 29, 2026', 'since': '2026-12-22.1150', 'items': [
        'Section 11 has a new subsection, Email, Secure Chat, and Text, with examples you can copy.',
        '38.2 now has words you can use to teach the patient and family, and 35.4 (the prone turn) and 27.14 (bladder irrigation set-up) now go step by step.',
        '43.5 now shows what belongs in an event report and how to write one. 33.5 lists what to find out about pacing on your unit before you need it.',
    ]},
    {'date': 'December 22, 2026', 'since': '2026-12-21.1825', 'items': [
        'In the Light look, note cards, the buttons under chapter titles, scenario cards, the Quick lookup tabs and other light buttons are now white with a clear edge, so they stand out from the gray page.',
    ]},
    {'date': 'December 21, 2026', 'since': '2026-12-21.1621', 'items': [
        '34 new ECG figures, drawn to scale, sit next to the text they explain: rhythm strips, heart blocks, paced rhythms, MI leads, potassium changes and more. Tap a figure to enlarge it. The line at the top of 22.2 shows where to find each strip.',
    ]},
    {'date': 'December 21, 2026', 'since': '2026-12-21.1505', 'items': [
        'A new cool gray page color in the Light look, so cards, tables and the floating tab bar stand out. The floating bars also have a crisper edge and shadow.',
    ]},
    {'date': 'December 21, 2026', 'since': '2026-12-21.1340', 'items': [
        'Ready for iPhone Duo. On the outer screen, the tab bar and reading toolbar sit in a slim rail on the side, clear of the camera. Half open, the page and its controls stay clear of the fold.',
    ]},
    {'date': 'December 21, 2026', 'since': '2026-12-17.0345', 'items': [
        'Made for iPad, from iPad mini to the 13-inch iPad Pro: the floating tab bar and reading toolbar from the iPhone, centered on the larger screen. In landscape, Contents stays open beside the page; in portrait it slides in when you need it. Works in Split View and Stage Manager windows too.',
    ]},
    {'date': 'December 16, 2026', 'since': '2026-12-16.1621', 'items': [
        'Quick Guide cards sit at the top of 25 key subsections, such as Sepsis, Pulmonary Embolism and DKA vs HHS: Recognize It, Red Flags and a Bedside Checklist, each line with its source number. Tap the arrow to read the full paragraph. Checks clear after 12 hours.',
    ]},
    {'date': 'December 16, 2026', 'since': '2026-12-16.0958', 'items': [
        'On a phone, reading screens have a new look: a round back button at the top left, the section title in the middle, and a round search button at the top right.',
        'A floating toolbar at the bottom of each section holds Contents, Find in page, Highlights and notes, Text size, and a More button with the rest.',
        'Find in page searches the section you are reading, shows how many matches it found, and steps through them with the up and down arrows.',
        "Toolbars and buttons have a frosted glass look in light and dark mode. For solid ones, turn on Reduce Transparency or Increase Contrast in your phone's accessibility settings.",
        'Fixed: the source number on the Exam page sits inside its circle, and rounded tables have rounded inside corners.',
    ]},
    {'date': 'December 16, 2026', 'since': '2026-12-16.0554', 'items': [
        'Text size has its own screen. In Reading settings, tap Text size, then drag the slider and watch the text you were reading change size.',
        'Search keeps a history of up to 40 searches. Tap the clock button at the top right of Search to run one again, remove one, or turn history off.',
        'Search has a back arrow at the top left in place of Close.',
        'The whole app now uses Atkinson Hyperlegible, a font made to be easy to read. Nunito is still in Reading settings under Font.',
    ]},
    {'date': 'December 16, 2026', 'since': '2026-12-16.0530', 'items': [
        'Every section now always shows its full text. The Quick and Deep switch and the Show text buttons are gone.',
    ]},
    {'date': 'December 16, 2026', 'since': '2026-12-16.0300', 'items': [
        'Contents is now a grouped list: each Part is one group, with a thin line between chapters, and subsections lined up under their chapter.',
        'Only the chapter you are reading is marked in color.',
        'New chapter icons: one picture for each topic, all drawn in one style.',
        'The icon on the Continue reading card is centered.',
    ]},
    {'date': 'December 16, 2026', 'since': '2026-12-16.0000', 'items': [
        'A fresh look: lighter top and bottom bars, and one color and icon for each body system in Contents, search, Quick lookup, and chapter banners.',
        'Home now shows the days to your CCRN examination, the test-plan sections you have read, and the Review questions due today.',
        "In the iPhone app, Bedside Ref opens where you left off and keeps a second copy of your notes, highlights, and progress in the app's own storage on your phone.",
        'Leaving the app pauses a timed quiz or mock examination; tap Resume to carry on.',
        'While you type, the bottom bar steps aside, and a back swipe no longer loses a flashcard you are writing.',
        'Larger buttons, small print no smaller than 11 points at the standard text size, and citation numbers you can see in colored table headers.',
        'In the iPhone app, Settings has a Haptics switch.',
    ]},
    {'date': 'December 15, 2026', 'since': '2026-12-15.1700', 'items': [
        'On an iPhone or iPad, tapping a search box or another text field no longer zooms the page when the text size is below 100%.',
    ]},
    {'date': 'December 15, 2026', 'since': '2026-12-15.1600', 'items': [
        'Quick lookup has a new look. Each drug, infusion, and laboratory card has a colored title band like the drug monographs, and the watch-for and report lines stand apart. Abbreviations are grouped A to Z.',
        'Tap to define: the first time a subsection uses an abbreviation from the Glossary, it has a dotted underline. Tap it to see what it means. Section numbers in Quick lookup cards open that section.',
        'The Text size setting now changes every screen (Home, search, Quick lookup, calculators, quizzes, and menus), not only the book. On an iPhone or iPad, the app also follows the device text size and the Increase Contrast setting.',
        'Buttons are easier to tap, citation numbers are a little larger, and search highlights are easier to read in the Dark theme.',
    ]},
    {'date': 'December 15, 2026', 'since': '2026-12-15.1130', 'items': [
        'Contact the author and Report now open an email to admin@vantageinfusions.com, the publisher\u2019s address. The privacy policy is now online at vantageinfusions.com, and Recommend this app and printed pages give the new web address, app.vantageinfusions.com.',
    ]},
    {'date': 'December 14, 2026', 'since': '2026-12-14.1200', 'items': [
        'The book, the mock exams, and the app screens now follow the AMA Manual of Style: citation numbers after the period, serial commas, numerals, abbreviations spelled out the first time each section uses them, an abbreviation note under each table, and preferred medical terms. Terms you see on labels and orders stay as they are (BUN, NPO, PRN, PO, EtCO2, provider, 24-hour times).',
        'Number ranges read "to" everywhere. Some screen names changed: Examination countdown, Mock examination, and the Laboratory tab in Quick lookup. Search still finds the old words.',
        'Easier reading at large text sizes, with tighter spacing for OpenDyslexic and for citation numbers.',
        'Terms now include a full privacy policy and a clearer note on emergencies, and About and the Q&A list all 53 sections and every calculator. The not-official notice now asks you to check with the physician or other licensed provider responsible for the patient, so it shows once more.',
    ]},
    {'date': 'December 14, 2026', 'since': '2026-12-14.1100', 'items': [
        'All seven mock exams were rewritten so the right answer no longer stands out by being the longest or most detailed option. Questions now ask what the nurse should do, the answer choices are written alike, and the source is named in the explanation. Answers and facts are unchanged.',
    ]},
    {'date': 'December 14, 2026', 'since': '2026-12-14.0040', 'items': [
        'Careful line edit of the rest of the guide, from the front matter through the core clinical chapters: clearer sentences and symbols written out. The post-arrest oxygen target now matches the 2025 AHA guideline (90 to 98%).',
        'Part I no longer assumes a 13-week orientation: the week-by-week plan is now an example you can fit to your own program.',
    ]},
    {'date': 'December 14, 2026', 'since': '2026-12-13.2350', 'items': [
        'Careful line edit of the high-risk sections (priority interventions, drips, sepsis, codes, toxicology, drug monographs, infusions, labs and the quick reference card): clearer sentences, no absolute claims, and symbols written out. Doses were checked and are unchanged.',
    ]},
    {'date': 'December 14, 2026', 'since': '2026-12-13.2300', 'items': [
        'A mock exam question on calcitonin now writes the dose in units instead of IU, following medication-safety writing rules.',
        'Drawn figures now have labels that screen readers such as VoiceOver can read aloud.',
    ]},
    {'date': 'December 13, 2026', 'since': '2026-12-13.2019', 'items': [
        'Updated 28 mock exam questions to match the book, including the 2026 sepsis and stroke guidelines and a corrected answer on reversing apixaban.',
        'The MAP calculator note now cites the 2026 sepsis guideline.',
    ]},
    {'date': 'December 9, 2026', 'since': '2026-12-09.0130', 'items': ['The mock exam now has 1,050 questions, enough for seven different full practice exams. The 150 newest are hard ones, with new linked cases on endocarditis, severe flu, cholangitis, spinal epidural abscess, a car crash with chest and belly injuries, and a safe move from the ICU to home, plus items on thinking traps in diagnosis, never events and checklists.']},
    {'date': 'December 9, 2026', 'since': '2026-12-09.0105', 'items': [
        'The mock exam now has 900 questions, enough for six different full practice exams. The 150 newest are hard ones, with new topics such as encephalitis, snakebite, iron poisoning, frostbite, toxic shock, rapid response and failure to rescue, and six more linked cases.',
    ]},
    {'date': 'December 9, 2026', 'since': '2026-12-09.0045', 'items': [
        'The mock exam now has 750 questions, enough for five different full practice exams. The 150 newest are hard ones, with new topics such as toxic alcohols, drowning, electrical injury, comfort care and error disclosure, and six more linked cases.',
    ]},
    {'date': 'December 9, 2026', 'since': '2026-12-09.0015', 'items': [
        'The mock exam now has 600 questions, enough for four different full practice exams. The 150 newest are hard ones, with more rhythm strips, pressure waveforms and trend charts, and six more linked cases.',
    ]},
    {'date': 'December 9, 2026', 'since': '2026-12-08.2345', 'items': [
        'The multiple-choice mock exam now has 450 questions, enough for three different full practice exams. The 150 new ones are harder: most ask you to weigh several findings and choose the priority or next step.',
        'New kinds of questions: heart rhythm strips and other waveforms to read (arterial line, capnography, ventilator flow, ICP), linked cases where 3 or 4 questions follow the same patient in order, and bedside math with every number in the question.',
        'A new Level choice on the mock exam page: All levels, Levels 2 and 3, or Level 3 only. It applies to the full exam and the short sets.',
    ]},
    {'date': 'December 8, 2026', 'since': '2026-12-08.2045', 'items': [
        'The multiple-choice mock exam now has 300 questions, enough for two different full practice exams. Questions you have not seen come first, so your second full exam gives you the other 150.',
    ]},
    {'date': 'December 6, 2026', 'since': '2026-12-06.0000', 'items': [
        'Fixed: the \u201cUndo\u201d message (for example after clearing Recently viewed) could stay on screen on iPhone. It now goes away after 3 seconds, and you can tap it to close it at once.',
    ]},
    {'date': 'December 4, 2026', 'since': '2026-12-04.2100', 'items': [
        'The menu is in three groups now: At the bedside (Quick lookup, Bedside calculators, My unit, Annotations), Study (Review, Quiz, Scenario self-checks, Exam countdown) and About and help.',
        'The About and help rows (What\u2019s new, Quick tour, Questions and answers, About this app, Recommend this app, Contact the author, Disclaimer and terms of use) are now short text rows, so the menu is less busy. The Bedside calculators line is shorter; the full list is on the calculators page.',
    ]},
    {'date': 'December 1, 2026', 'since': '2026-12-01.0000', 'items': [
        'Fixed: on some iPhones, Section 49 (Drug Monographs) could stop loading, with Safari showing "A problem repeatedly occurred". Two-column tables, such as the drug monograph tables, now fit the phone screen and wrap, instead of scrolling sideways with a pinned first column.',
        'Wider tables with three or more columns are unchanged: cards on a phone, or sideways scrolling with the first column pinned if you chose that in Settings.',
    ]},
    {'date': 'November 30, 2026, second update', 'since': '2026-11-30.0605', 'items': [
        'In the Low vision theme, the numbers inside the yellow list circles are now black, so they are easier to read.',
    ]},
    {'date': 'November 30, 2026', 'since': '2026-11-30.0000', 'items': [
        'Printing a subsection now asks first. Each subsection has one Print button, and it opens a short choice: the full subsection (all the text, tables and open Advanced sections, with their sources) or a one-page topic sheet (just the headings, tables, boxes and lists). Full subsection is selected each time, so you always see which one you are printing before the print screen opens.',
        'The separate topic sheet button is gone; the section Print button at the top of a section still prints the whole section.',
        'On tablets, and on phones turned sideways, the bottom toolbar now shows as well. On short landscape screens it is a little lower, so more of the page fits, and the top bar, the toolbar and the menu stay clear of rounded corners and the camera notch. When the contents list is pinned beside the page on a tablet, it now ends above the toolbar.',
        'A new look: the top bar and the bottom toolbar are deep red with white icons and labels, and the button for where you are shows as a pale block. In the Contents menu, Home and each Part are solid bands again (Front and Back matter in navy), and the open Part is a darker shade.',
        'Numbered lists, Sources lists included, now use navy number circles, and each chapter banner shows its number in a white circle. In the Light theme the pale pink boxes, buttons and table tints are now a pale blue-gray, and tables have plain white cells with firmer lines. Sepia and Night keep their tan tints, Low vision is unchanged, and the Home screen cards keep their colors.',
        'The revision note on each section is gone. Every change to the chapters is still listed in the Revision History.',
    ]},
    {'date': 'November 29, 2026', 'since': '2026-11-29.2217', 'items': [
        'New app icon: an open book with a waveform across its pages, gold on deep red. The app picks it up the next time it updates. On some phones the home-screen icon changes only after you remove the app from the home screen and add it again.',
    ]},
    {'date': 'November 28, 2026, third update', 'since': '2026-11-28.2029', 'items': [
        'Tap any photo or drawn figure in a chapter to see it full screen. Pinch, double tap or use the + and \u2212 buttons to zoom in, and drag to move around. Fit sets it back, and Close, Escape or a tap outside the figure takes you back to the page. The caption shows under the figure.',
        'Each figure also has a small Enlarge button in its corner, so a keyboard or screen reader can open it too.',
    ]},
    {'date': 'November 28, 2026, second update', 'since': '2026-11-28.1959', 'items': [
        'New icons across the app: the Home tiles, the top bar, the bottom toolbar, the menu and the small buttons now share one rounded, matching style. The Infusions tile is now an IV bag with a drip, and the reading settings button (Aa) is drawn to match the rest.',
        'Every icon was checked in the Light, Dark, Sepia and Low vision themes. Nothing moved: each button is in the same place and does the same thing.',
    ]},
    {'date': 'November 28, 2026', 'since': '2026-11-28.0040', 'items': [
        'Quick lookup Labs now has 83 lab values in ten groups. Two new groups: Toxicology (acetaminophen, salicylate, ethanol, the osmolar gap for toxic alcohols, carboxyhemoglobin, methemoglobin, lithium, and what a urine drug screen can and cannot show) and Trauma and OB (base deficit, myoglobin, magnesium on a preeclampsia infusion, and HELLP labs).',
        'Search and the Specialty filter cover the new rows, so acetaminophen, methemoglobin or HELLP go straight to them. The lithium line in Therapeutic drug levels (30.4) now shows its sources and links to the new Lithium row.',
    ]},
    {'date': 'November 27, 2026, fifth update', 'since': '2026-11-27.2330', 'items': [
        'More room around the numbers in circles: section numbers beside each section title, numbered steps in the chapters, and the calculator source list.',
        'The last button on the bottom toolbar now reads Settings (it opens the same reading settings as Aa).',
    ]},
    {'date': 'November 27, 2026, fourth update', 'since': '2026-11-27.2230', 'items': [
        'A new Home: search right at the top, a Continue reading card that shows how far you are in the section, and tiles for Quick lookup, Calculators, Labs, Infusions, Review (with how many are due), Quiz, Scenarios and My unit. The book cover now opens the About page.',
        'Search answers in the results: type a lab, a drip or a calculator, such as potassium, norepinephrine or MAP, and its range and action threshold, label dosing line or calculator shows first. Tap it to open the row with its sources. The empty search screen also lists the places you opened lately.',
        'A lighter look: the top bar and the menu are now light, with the same high-contrast Low vision theme as before. On phones the bottom toolbar is on and marks where you are, and wide tables show as cards. You can switch either back in Aa; a choice you already made is kept.',
        'Short, gentle motion when pages and panels open. It turns off when your device is set to reduce motion.',
    ]},
    {'date': 'November 27, 2026, third update', 'since': '2026-11-27.2130', 'items': [
        'Quick lookup Labs now has 71 lab values in eight groups. Glucose and metabolic adds beta-hydroxybutyrate, HbA1c, cortisol, TSH and free T4, triglycerides and uric acid with the tumor lysis panel. Two new groups: Neuro (sodium in SAH and TBI, osmolality and the osmolar gap, phenytoin, valproate and CSF basics) and Drug levels (vancomycin, aminoglycosides, digoxin, tacrolimus, argatroban and DOAC levels).',
        'A Transplant chip joins the Specialty filter, and search finds the new rows, so a search for tacrolimus, osmolar gap or valproate goes straight to them. Drug level rows link to the draw-time table instead of repeating it.',
    ]},
    {'date': 'November 27, 2026, second update', 'since': '2026-11-27.0625', 'items': [
        'Quick lookup Labs now has 54 lab values in six groups. Blood count and coagulation adds hematocrit, neutrophil count, aPTT, anti-Xa, ACT, fibrinogen, D-dimer, the DIC score, TEG and ROTEM, reticulocytes, haptoglobin, LDH, schistocytes, ADAMTS13 and HIT testing. A new Liver and GI group has AST, ALT, alkaline phosphatase, bilirubin, albumin, ammonia and lipase, and cystatin C joins the kidney group.',
        'The Specialty filter and search cover the new rows, so GI and liver, Heme and oncology, or a search for ADAMTS13 or lipase find them.',
    ]},
    {'date': 'November 27, 2026', 'since': '2026-11-27.0000', 'items': [
        'Quick lookup Labs is rebuilt: 31 lab values in five groups (electrolytes, kidney and acid-base; perfusion and sepsis; cardiac; blood count and coagulation; glucose and metabolic). Each row shows the usual adult range, the action threshold and what to report. Tap a row to open it in Section 51, with the reason ICU nurses trend it and its sources.',
        'New Specialty filter on the Labs tab: tap Core, Sepsis, Cardiac, Neuro, Renal and the other chips to see only the labs tagged for that area. The filter box also searches the new fields, so ScvO2, NT-proBNP or refeeding find their rows.',
    ]},
    {'date': 'November 26, 2026, 15th update', 'since': '2026-11-26.2235', 'items': [
        'New in Bedside calculators: the SOFA score for organ dysfunction. Tap the band that fits each of six organ systems and it adds the total out of 24, with each system\u2019s points. Choose the original SOFA (the version the Sepsis-3 definition uses) or SOFA-2, the 2025 update. Enter a known baseline to see the change. Nothing you tap is saved.',
        'CIWA-Ar now shows the published wording at every score for the tactile, hearing and seeing items, adds the form\u2019s question about anything disturbing the patient is seeing, and lists which items are still unscored.',
    ]},
    {'date': 'November 26, 2026, 14th update', 'since': '2026-11-26.2130', 'items': [
        'Advanced sections are ready: some topics will get an Advanced block under the main text, with the technical depth (full terminology, trial details, hemodynamic and drug detail, CCRN-level nuance). Each block starts collapsed; tap Show Advanced to open it. The blocks arrive with the depth updates, topic by topic.',
        'New setting in Aa: Show Advanced sections open. Follow my level opens them for My level Experienced and CCRN prep; you can also choose On or Off. Quick hides Advanced blocks, search finds text inside them, and a printout includes a block only if it is open.',
    ]},
    {'date': 'November 26, 2026, 13th update', 'since': '2026-11-26.1800', 'items': [
        'Timed practice: in Quiz, choose 10, 25 or 50 questions at the exam\u2019s pace of 72 seconds an item. Questions come from every test-plan area in proportion to its exam weight, you can pause or turn the clock off, and the result shows your score by test-plan area and your time. Your last timed sets are listed in Quiz.',
        'A multiple-choice mock exam is built and waiting for its questions (Quiz, then Multiple-choice mock exam). It has a 3-hour clock for a full 150-item exam, shorter sets, a flag for review, a review screen before you submit, a score by test-plan area, and the reasoning and source for every item. Misses go to Review. Questions arrive in later updates.',
        'Backup and restore now include your timed and mock exam results.',
    ]},
    {'date': 'November 26, 2026, 12th update', 'since': '2026-11-26.1730', 'items': [
        'Back up now saves everything of yours in one file: highlights and notes, pins, Review items, flashcards, My unit notes, your quiz and reading progress, your exam date and your reading settings. It works offline, from Annotations or from Settings (Aa).',
        'Restore from backup shows what the file holds beside what your device holds, then asks how: Merge adds what is new and keeps what you have, and Replace makes the device match the file. Replace says what it will remove, and you can save a copy of the device first.',
        'After a restore, an Undo button brings your device back as it was. Backup files from earlier versions still restore.',
    ]},
    {'date': 'November 26, 2026, 11th update', 'since': '2026-11-26.1700', 'items': [
        'Flashcards: select any passage in the book and tap Flashcard (or open a highlight and tap Make flashcard). Write the front, edit the back, and the card joins Review, which brings it back after 1, 3, 7, 14 and 30 days. Your cards stay on this device and are included in Back up.',
        'My unit has a new Unit type box. The name and type you enter show on Home and as a small link beside every Institutional variation tag in the book, as a reminder to check your own unit\u2019s policy.',
        'The first-run tour now describes what each My level choice puts first on Home, and lets you enter your unit name and type. Quick tour in the menu shows it again.',
    ]},
    {'date': 'November 26, 2026, 10th update', 'since': '2026-11-26.1611', 'items': [
        'Each section now says when the book last changed it and how many entries it has in the Revision History, with a link to the Revision History.',
        'New Topic sheet button beside every subsection: it prints just the headings, tables, boxes and lists, with the sources they cite, in black and white. Most subsections fit on one page.',
        'Fixed: printing one subsection in a long section no longer prints extra paragraphs from the rest of the section, and a print no longer ends with a blank page.',
    ]},
    {'date': 'November 26, 2026, ninth update', 'since': '2026-11-26.1521', 'items': [
        'The IV bag on the Home cover now has clean rounded corners.',
        'Every table and card has one continuous outer border in a single color, with no doubled lines or square corners poking out.',
        'The X on every close button is drawn at the exact center of its circle, whichever reading font you use.',
    ]},
    {'date': 'November 26, 2026, eighth update', 'since': '2026-11-26.1506', 'items': [
        'Every number, 0 to 9, is now drawn in Atkinson Hyperlegible whichever reading font you choose, in the book, the calculators, Quick lookup and print.',
        'New Print button on every section and subsection: a black and white copy of just that part, with the sources it cites.',
        'Section 49 has a Jump to a drug menu in every subsection, an overview of all the drugs, and a Back to the drug list link after each monograph. Other subsections with four or more topics have a Jump to a topic menu.',
        'The round up-arrow now shows on every long page, not only in the book, and each calculator has a Back to calculators link under its result.',
        'New Recommend this app button in the menu and on the About page: it shares the public link, or copies it.',
    ]},
    {'date': 'November 26, 2026, seventh update', 'since': '2026-11-26.1352', 'items': [
        'Sections 27 and 31: the bladder irrigation and the gastric and feeding tube notes are now cited, with corrections; local protocol details are marked as varying between hospitals. Section 28: the tube feeding and parenteral nutrition timing lines gained citations.',
        'Details are in the Revision History.',
    ]},
    {'date': 'November 26, 2026, sixth update', 'since': '2026-11-26.1319', 'items': [
        'Section 49: the insulin, nimodipine and antiseizure drug notes now match Section 50 and each drug\u2019s label, with corrections and citations. Sections 22 and 27: the heparin starting dose and the DKA insulin switch gained citations.',
        'Details are in the Revision History.',
    ]},
    {'date': 'November 26, 2026, fifth update', 'since': '2026-11-26.0423', 'items': [
        'Section 25: the RSI, analgesia, sedation, reversal and paralytic notes are now checked against each drug\u2019s label and cited, with corrections. Sections 27 and 50: the GI bleed transfusion threshold and the tube-feeding head-of-bed line gained citations.',
        'Details are in the Revision History.',
    ]},
    {'date': 'November 26, 2026, fourth update', 'since': '2026-11-26.0307', 'items': [
        'Section 28: the parenteral nutrition notes now match Section 50 and are cited, with corrections. Section 22: AF after cardiac surgery is now cited to the current guideline. Section 21: the lidocaine class note is cited.',
        'Details are in the Revision History.',
    ]},
    {'date': 'November 26, 2026, third update', 'since': '2026-11-26.0222', 'items': [
        'Section 50: the tube feeding, parenteral nutrition and bladder irrigation notes are now cited, with corrections. Section 27: the variceal bleeding steps are now cited.',
        'Details are in the Revision History.',
    ]},
    {'date': 'November 26, 2026, later update', 'since': '2026-11-26.0105', 'items': [
        'Quick lookup Infusions now also lists the other ICU infusions from Section 50 (insulin, heparin, the HIT anticoagulants, bicarbonate, electrolytes, octreotide, IV PPI, antiseizure drugs, nimodipine and desmopressin), each checked against the drug\u2019s label and cited.',
        'Details are in the Revision History.',
    ]},
    {'date': 'November 26, 2026', 'since': '2026-11-26.0000', 'items': [
        'Quick lookup Infusions now also lists the analgesics, sedatives, reversal agents and paralytics from Section 50, each checked against the drug\u2019s label and cited.',
        'Those Section 50 tables gain a label use and dosing column. Details are in the Revision History.',
    ]},
    {'date': 'November 25, 2026, near midnight', 'since': '2026-11-25.2224', 'items': [
        'Quick lookup: a new Infusions list with the vasopressor, inotrope, vasodilator and antiarrhythmic rows from Section 50. Each row has been checked against the drug\u2019s label and cited; the other Section 50 tables will join as they are checked.',
        'Section 50 doses now follow each drug\u2019s label. Details are in the Revision History.',
        'The CIWA-Ar scorer\u2019s prompts now match the published form.',
    ]},
    {'date': 'November 25, 2026, late night', 'since': '2026-11-25.2030', 'items': [
        'Bedside calculators: a CIWA-Ar alcohol withdrawal scorer, using the book\u2019s item anchors and severity bands.',
        'Quick lookup: the Labs list now shows typical adult blood gas ranges from 25.2.',
        'Corrections on the anion gap in DKA, CRRT filtration fraction, burn fluid timing and the CCRN exam format. Details are in the Revision History.',
    ]},
    {'date': 'November 25, 2026, night', 'since': '2026-11-25.1955', 'items': [
        'Sections read: under each section title, when you last opened it and when you finished it, with a Mark as read button. The Exam countdown counts the sections read in each test-plan area.',
        'My unit: your own notes about your unit (phone numbers, where things are, policies to look up), saved on this device and in your backup.',
        'Wide tables keep their first column in place as you scroll sideways, and Reading settings has a Cards view for phones.',
        'An optional bottom toolbar for phones (Reading settings), and a Quick tour in the menu.',
    ]},
    {'date': 'November 25, 2026, evening', 'since': '2026-11-25.1820', 'items': [
        'Four new bedside calculators: drip rate (dose to rate and back), cerebral perfusion pressure, an adult burn fluid starting rate, and albumin-corrected calcium.',
        'The GCS tool now marks an intubated verbal response as NT, not testable, to match the book.',
    ]},
    {'date': 'November 25, 2026, later update', 'since': '2026-11-25.1743', 'items': [
        'Easier with a keyboard or a screen reader: a Skip to content button, a clear focus ring, Tab stays inside an open panel, and focus returns to where you were when it closes.',
        'Wide tables can be scrolled sideways from the keyboard, and button rows and the menu button announce what they do.',
        'Motion is reduced when your device asks for less motion, and a few low-contrast labels are easier to read.',
    ]},
    {'date': 'November 25, 2026', 'since': '2026-11-25.0000', 'items': [
        "What's new: this page, a short summary after each update, an Update button at the top when a new version is ready, and the offline status in Reading settings.",
        'Scenario self-checks: every bedside case in one list, each opening in its section with the answer hidden, plus a scenario-only quiz.',
        '12 new bedside cases: sepsis and septic shock, the ventilated patient, and DKA and HHS.',
        'Exam countdown: set your CCRN exam date and see a readiness estimate by test-plan area. It tracks study progress; it does not predict passing.',
        "Quiz: 10 of the book's own questions at a time, from your weak areas, one section or the whole book. Misses go to Review.",
        'Review: mark the questions you missed, and they come back on a spaced schedule until you know them.',
        'My level: New grad, Experienced or CCRN prep changes what Home shows first.',
        'Tap-through GCS, RASS and CAM-ICU on the Bedside calculators page.',
        'Quick or Deep: Quick folds the running prose away and keeps the headings, tables, boxes, lists and self-checks.',
        'Quick lookup: drug monographs, lab values, order of draw, draw timing and abbreviations in one place.',
        'Pearl of the day on Home, and calculators for MAP, P/F ratio, anion gap and ideal body weight.',
        'Night schedule from 19:00 to 07:00, Keep screen on, and Show sections, which groups search results by section.',
    ]},
    {'date': 'November 23 to 24, 2026', 'since': '2026-11-23.0000', 'items': [
        'Pin sections and subsections to Home, and reopen the last six sections you read.',
        'Smarter search: abbreviations and bedside nicknames, words in any order, spelling suggestions and recent searches.',
        'Search tools: quote marks for an exact phrase, a minus to leave a word out, OR for either, and filter buttons.',
        'Night theme: dim and warm, with no blue, for night shifts.',
        'On this page: a list of the subsections with a You are here marker, and a Back to top button.',
    ]},
]
