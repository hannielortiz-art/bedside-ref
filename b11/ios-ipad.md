# Build 11 iOS steps: make the App Store app run natively on iPad (iPad mini and iPad Pro 13")

One app for iPhone and iPad (a "universal" app): same bundle ID, same TestFlight, same price. Do these in the iOS project
~/Developer/bedside-ref-ios on the Mac, only after Hanniel's typed go. Then the usual build 11 pipeline (www from the build 11
store copy, archive with CODE_SIGNING_ALLOWED=NO, exportArchive with ios/archive/UploadOptions.plist, TestFlight 1.0 (11)).

1. Xcode target App, Build Settings: TARGETED_DEVICE_FAMILY = "1,2" (Debug and Release) in ios/App/App.xcodeproj/project.pbxproj
   (it is "1" = iPhone only today). Exact replacement: every `TARGETED_DEVICE_FAMILY = 1;` -> `TARGETED_DEVICE_FAMILY = "1,2";`
   in the App target's two build configurations (check the count first; leave any other target alone).
2. ios/App/App/Info.plist: add UISupportedInterfaceOrientations~ipad with all four orientations (UIInterfaceOrientationPortrait,
   UIInterfaceOrientationPortraitUpsideDown, UIInterfaceOrientationLandscapeLeft, UIInterfaceOrientationLandscapeRight).
   Do NOT add UIRequiresFullScreen: the app should work in Split View, Slide Over and Stage Manager windows (Apple HIG,
   multitasking), and the web layout adapts to any width. Keep the iPhone orientation list as it is.
3. capacitor.config.json (or .ts): "ios": { "preferredContentMode": "mobile" } (Capacitor 4+; default "recommended" makes
   the iPad web view act like desktop Safari, with a Mac user agent and different text-field zoom rules). Then npx cap sync ios.
4. Launch screen and icon: nothing to add. The single 1024 px AppIcon and the storyboard launch screen with the LaunchBar
   color work on iPad. Check the launch screen in both orientations.
5. Simulator checks (Xcode 27 runtimes): "iPad mini (A17 Pro)" and the newest "iPad Pro 13-inch". In each: cold launch,
   Home, a Quick Guide subsection (20.1), Contents (portrait: slides in; landscape: stays open on the left), search (no zoom on
   focus), Settings sheet (centered), rotate both ways, Split View half and a third, Stage Manager window if offered,
   dark theme, text size 70 percent and 200 percent, status bar color in light and dark, Haptics row hidden on iPad.
6. App Store Connect (only at submission, not for TestFlight): iPad screenshots are required once the app runs on iPad:
   at least one 13-inch iPad screenshot, 2064 x 2752 (portrait) or 2752 x 2064 (landscape); 11-inch is scaled from 13-inch.
   Take them from the iPad Pro 13-inch simulator (native size matches). store/product-page.md gets an "iPad 13-inch" row.
7. Note before App Store release: once a version that supports iPad is live in the App Store, later versions cannot drop
   iPad support. TestFlight builds do not lock this in.
