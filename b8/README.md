# Build 8 (Dec 16, 2026): Text size sheet, Search history + back arrow, Atkinson Hyperlegible everywhere

Hanniel's typed go: Dec 16 14:49:15Z ("Go", right after the ship ask for build 8).
- pkg/ applies to the build 2026-12-16.0554 app-src (Mac md5s: app.js efe80df0, app.css 58cc4016, shell.html 20fac7d4, whatsnew.py 8a594a15):
  python3 apply_b8.py <app-src>; python3 add_news.py <app-src>. Edits in b8_edits.py (uses ts1_shell.py, ts1_js.py, sh1_parts.py, font1.py; b8.css appended to app.css).
- After: app.js 158ad332b202a92e9c8f3e3bbdc0951a, app.css aad96b84401007719aa4d9a5de90a535, shell.html 0af144336c505cdc4304142c152d0535, whatsnew.py e6e5e2d2c77b7f591e4b07be7f8c6673.
- tools/test_n1.py: FONTS list 'legible' -> 'nunito' (the picker's Atkinson button is now Default; Nunito is a choice).
- cloud/build_b8.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR rebuilds index.html + sw.js from the live 0554 page.
- final/ = shipped files.
