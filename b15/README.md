# Build 15: 34 ECG figures (base: build 14, 2026-12-21.1621, main bb1e35c)
Go: Hanniel typed "Ship" Dec 21 2026 22:59Z (web build with the 34 figures, cited sentences and the PAC fix).
- edits_ecg.py: the content edit. Works on the source HTML (run LAST in build.sh, after edits_ed6, both editions), on a built index.html, and on app.js (Quick Guide cite numbers).
- svg/: figures reduced for the app by minify.py from ../*.svg. ../SOURCES.md: where each new shape description comes from.
- add_rev.py (revisions.json, revisions_gen.json), add_news.py (app-src/whatsnew.py).
- build_b15.py: rebuild index.html and sw.js from the live build 14 page.
- app.css and shell.html unchanged. app.js: only cite numbers in the Quick Guide rows moved.
- Cite numbers moved: Section 22 (+2 after 83, +2 more after 300), Section 23 (+1 after 25), Section 46 (+1 after 22). Figure 22-1 (IABP) is now 22-7; Figure 27-1 (CRRT) is now 27-2.
build.sh lines to add after the edits_ed6 lines:
  python3 ecg/edits_ecg.py 2_current_source.html 2_current_source.html source
  python3 ecg/edits_ecg.py 3_general_source.html 3_general_source.html source
