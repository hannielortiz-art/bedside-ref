# Build 9 (Dec 16, 2026): reading toolbar, round top buttons, ••• menu, Find in page, Liquid Glass look, Exam page fixes

Hanniel's typed go: Dec 16 21:20:08Z ("Yes, ship build 9, copy the files into OneDrive with backups, and upload build 9 to TestFlight").
Build 8 was skipped on TestFlight (never uploaded); build 9 includes all of it.
- Version 2026-12-16.1621. Base = build 8 app-src (app.js 67c07576, app.css aad96b84, shell.html 0af14433, whatsnew.py e6e5e2d2).
- app.css = build 8 + pkg/rb1.css (verbatim, as previewed) + FX9 rules (numbered circle text-indent, rounded corner cells on tables).
- app.js = build 8 + Exam page Source list class "secreflist cites" + pkg/rb1.js (without the preview-only rbFindDemo helper).
- shell.html unchanged. whatsnew.py: pkg/add_news.py adds the entry since 2026-12-16.0958.
- cloud/build_b9.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR rebuilds index.html + sw.js from the live 0958 page.
- final/ = shipped files; md5s.txt lists them.
