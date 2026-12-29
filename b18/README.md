# Build 18: ICU bolus doses for pain and sedation (base: build 17, 2026-12-29.1609)
Version 2026-12-29.1740. New block at the end of 49.4 (h4 id m-bolus), a bolus line in 6 Dose rows, pointers in Section 18, 25.21, 25.23, 31.14, 50.5; 5 sources.
- edits_bd.py: the content edit (source, index). Run LAST in build.sh, after s4/edits_s4.py, 2_current and 3_general. Source kind tested on the ED6 sources + edits_ecg + edits_s4.
- app-src/app.js: one line (the Section 49 overview does not count the bolus table as a drug). whatsnew.py: new entry. app.css and shell.html unchanged.
- tools/test_n1.py and test_f3.py: one more drug-list entry; the 49.4 jump menu has 8 entries.
- add_rev.py: rows for revisions.json and revisions_gen.json (keep the file's own ASCII escaping: earlier builds added rows by hand).
- Cite numbers moved: Section 49 +1 after 57, +5 after 68.
build.sh lines to add after the edits_s4.py lines:
  python3 bd/edits_bd.py 2_current_source.html 2_current_source.html source
  python3 bd/edits_bd.py 3_general_source.html 3_general_source.html source
Mac steps still to do: OneDrive copies with backups _bak_1740, iOS app build 18, TestFlight 1.0 (18).
