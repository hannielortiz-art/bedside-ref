# Build 10 (QG1 Quick Guide cards, 25 subsections), based on live build 9 (2026-12-16.1621, main d8ad881)
NOT SHIPPED. Ship only after Hanniel's typed go: "Yes, ship build 10, copy the files into OneDrive with backups, and upload build 10 to TestFlight".
- pkg/apply_b10.py <app-src>: needs build 9 app-src app.js 50a8785f, app.css d07460ed; inserts qg_block.js before "  function mountSection(sec, i) {", adds addQG(sec) after the addJumps line; appends qg.css.
- pkg/add_news.py <app-src>: What's new entry since 2026-12-16.1621.
- After: app.js d57f9f9c857fadda9230ed8a55d77f0a, app.css 6e26131ce6f6df91dc64ce642651341f, whatsnew.py f938bfe1fc3d3b244cf09a223f2f0383, shell.html unchanged 0af14433.
- cloud/build_b10.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR (live = build 9 index 47a8daa5, sw 598a5674).
- pkg/qgb1.py = content; pkg/qg_gen.py validates every row's cite numbers and jump phrase against the built page and writes qg_block.js (identical on build 8 and build 9 pages).
- trial/ = trial build at version 2026-12-16.1900 (index 2a208c7a, sw 398fda88). trial-on-b8/ = the earlier trial on build 8 (31/32).
- Tests: no test file changes needed for this build.
