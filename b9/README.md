# Build 9 (Dec 16, 2026): reading toolbar, round top buttons, ••• menu, Find in page, glass look, Exam page fixes

Hanniel's typed go: Dec 16 21:20:08Z ("Yes, ship build 9, copy the files into OneDrive with backups, and upload build 9 to TestFlight").
Build 8 was skipped on TestFlight (never uploaded); build 9 includes all of it. Version 2026-12-16.1621.
Base = build 8 app-src (app.js 67c07576, app.css aad96b84, shell.html 0af14433, whatsnew.py e6e5e2d2).

- app.css = build 8 + pkg/rb1.css (as previewed, plus ship fixes) + FX9 rules.
- app.js = build 8 + Exam page Source list class "secreflist cites" + pkg/rb1.js (without the preview-only rbFindDemo).
- shell.html unchanged. whatsnew.py: pkg/add_news.py adds the entry since 2026-12-16.0958.
- Ship fixes found by the suite: the new look is phones only (max-width 760px, or touch with a short side <= 500px; iPads keep
  the build 8 bars); table corner fix only on the Exam readiness table (book tables are clipped by their .tw wrapper; test_n1b
  forbids rounded cells); light/sepia search glyph #a65300 for 4.5:1; Night glass icons #ecd0a2, search #f0a976; Low vision
  round buttons look like the old header icons; pill button ids rbToc/rbFindBtn/rbNotes/rbTs/rbMoreBtn, rbToc mirrors the
  menu's aria-expanded, focus returns to the ••• and Find buttons; the ••• menu sits in a nav landmark (axe "region").
- tools/: 11 tests updated for the new toolbar (tools_b8/ = the build 8 versions they replace).
- cloud/build_b9.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR rebuilds index.html + sw.js from the live 0958 page.
- final/ = shipped files; md5s.txt lists everything.
