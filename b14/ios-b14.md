# Build 14 (2026-12-21.1621): Mac steps
1. OneDrive app-src: app.css, app.js, shell.html, whatsnew.py from b14/final/ (backups _bak_1621/*.pre1621). Upload folder: index.html + sw.js from main once main sw VERSION is 2026-12-21.1621 (backups _bak_1621). Check md5s.txt.
2. iOS: the Light page color changed from #fbf7f2 (251,247,242) to #eceef2 (236,238,242). Search the iOS project (CapacitorView.swift web view/scroll view background, LaunchScreen / launch colorsets, Info.plist, capacitor.config) for the old cream and switch the Light value to the new gray. Leave dark values alone. Build number 14, make_ios from the new page, commit.
3. Simulator (iPhone): Light look, Home and a chapter; pull past the top of the page (overscroll) to confirm the gray shows, not cream; Dark look unchanged.
4. Upload TestFlight 1.0 (14).
