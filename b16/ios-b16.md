# Build 16 (2026-12-22.1150): Mac steps
Base on the Mac: build 15 (2026-12-21.1825) sources, OneDrive backups _bak_1825 already exist.
1. OneDrive app-src: app.css and whatsnew.py from b16/final/ (backups _bak_1150/*.pre1150). app.js and shell.html are unchanged from build 15 (check md5s). Upload folder: index.html + sw.js from main once main sw VERSION is 2026-12-22.1150 (backups _bak_1150). Check md5s.txt.
2. iOS: no native change (Light page color stays #eceef2). Build number 16, make_ios from the new page, commit.
3. Simulator (iPhone): Light look, open a chapter: note cards and the On this page / Print / Share / Pin buttons are white with an edge on the gray page; Dark look unchanged.
4. Upload TestFlight 1.0 (16). Do NOT add it to the Colleagues group.
