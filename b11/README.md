# Build 11 (IP1): iPad (iPad mini, iPad Pro 13") + arterial line waveform on the Home "Start reading" card
Base: build 10 (2026-12-17.0345, main 29f4797). Version 2026-12-21.1251.
Hanniel's go: "Move forward with everything" 17:50:59Z Dec 21 (cmsg_01L3rS3WBH915Z1AE7kxgUusCaU4EtaywcMbKdrnw7SVcT), answering the
preview whose ship line was "Yes, ship build 11, copy the files into OneDrive with backups, and upload build 11 to TestFlight".

- pkg/apply_ipad.py APP_SRC: needs build 10 app.css 6e26131c, app.js d57f9f9c, shell.html 0af14433. Widens the 14 build 9 glass
  media queries to every touch screen, appends ipad.css and art.css (ALINE=0 skips art.css), applies ipad_text.py (Haptics row
  hidden on iPad; two Settings lines). pkg/add_news.py APP_SRC: What's new since 2026-12-17.0345.
- After: app.css efde6ba45be2b392a0ce1d201b98ef8a, app.js ef34abb058899f523ca95589447b8725, shell.html 8c62b2539924a7f3c5546d0928e54bd2,
  whatsnew.py 408dde0cf6f7951a7f7191faadaf95a5.
- cloud/build_b11.py VERSION LIVE_DIR OLD_SRC NEW_SRC OUT_DIR (live = build 10 index 65e55dd4, sw 6b8abb4e) ->
  index.html 6f4bc6bd98b88fc9f898b701e5824a98, sw.js c1c805b02ef9f65883ef088ebf9d4904.
- tools/test_pr1.py: part D rewritten for iPad (every touch screen reads with the glass reading toolbar; centered tab capsule).
- pkg/aline_gen.py writes pkg/art.css (arterial waveform tile).
- ios-ipad.md: the Xcode / Info.plist / Capacitor steps for a universal app, simulator checks, App Store screenshot note.
