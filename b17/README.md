# Build 17: checklist gaps (base: build 16, 2026-12-22.1150)
Version 2026-12-29.1609. New text in Sections 11 (Email, Secure Chat, and Text), 27.14, 33.5, 35.4, 38.2, 43.5; 32.4 pointers; 17 source entries.
Shipped page: index.html and sw.js on bedside-ref main (68d8d43).
- edits_s4.py: the content edit (source, index, appjs, pas). Run LAST in build.sh, after ecg/edits_ecg.py, 2_current first and 3_general second (cite_shift.json must be the General one, because app.js uses it).
- app-src/app.js (only Quick Guide cite numbers moved) and app-src/whatsnew.py replace the Mac copies. app.css and shell.html are unchanged.
- add_rev.py: rows for revisions.json and revisions_gen.json (keep the file's own ASCII escaping).
- Cite numbers moved: Section 27 +1 after 41; Section 38 +3 after 7; Section 43 +3 after 20.
build.sh lines to add after the edits_ecg.py lines:
  python3 s4/edits_s4.py 2_current_source.html 2_current_source.html source
  python3 s4/edits_s4.py 3_general_source.html 3_general_source.html source
md5:
1f4ceb8f8a47ca23884d3b066c36f0c8  index.html
b7a16a2759de532916d99241e790cd23  sw.js
db6799a57a6fa5c9887671f5ef6a8c56  app-src/app.js
e820d6294010302e72dab7088f9dc467  app-src/whatsnew.py
e70bd2d296f8651db50ba751b0e8aa55  app-src/app.css
df901e06268bbfa72ceb065869737dc9  app-src/shell.html
8b58ed6a2278b25f8b4cbab4ef946600  edits_s4.py
eee5a53ff476a967a5c1192f659acaa3  cite_shift.json
