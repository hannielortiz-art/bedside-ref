# Build 13: iPhone Duo, Mac steps (iOS project ~/Developer/bedside-ref-ios)

Do these only after Hanniel's typed go for build 13. Web side: `pkg/apply_duo.py` on the 1340 app-src (adds `duo.css` to app.css and `duo.js` to app.js; app.css c07aa763c303f2177a9a8c0ee0c92eba, app.js e78cde817e3e6b8fa80c7bf6e8a04d5b).

## 1. What the page needs from iOS

`duo.js` defines `window.BRDuo(state)`. The app calls it whenever size, rotation, display or fold pose changes:

```
BRDuo({ vbar: "leading" | "trailing" | "",          // UITraitCollection.verticalBarEdge
        cam:  { x, y, w, h } | null,                 // ACTIVE occlusion reserved region (outer camera)
        fold: { x, y, w, h } | null })               // ACTIVE division reserved region (fold, partly open)
```

Rects are in the web view's coordinate space in points, which equal CSS pixels at page zoom 1. Off iPhone Duo send nothing; the page then behaves exactly as build 12.

## 2. CapacitorView.swift (sketch; check every symbol against the iOS 27.x SDK headers in Xcode 27.3 first)

Apple names: `UITraitCollection.verticalBarEdge`, `UIView.reservedRegions(kind:options:)`, `UIView.ReservedRegion` (has an active state; kinds include division and occlusion). Source: developer.apple.com/documentation/technologyoverviews/preparing-your-app-for-iphone-duo. Exact Swift case names below are guesses; fix them to match the headers.

```swift
// DUO1 (build 13): tell the page where iOS puts vertical bars, the outer camera and an active fold.
private var lastDuo = ""

override func viewDidLoad() {
    super.viewDidLoad()
    // existing code stays
    registerForTraitChanges([UITraitVerticalBarEdge.self]) { (vc: Self, _) in vc.sendDuoState(force: false) }
    loadObs = webView?.observe(\.isLoading) { [weak self] wv, _ in if !wv.isLoading { self?.sendDuoState(force: true) } }
}
private var loadObs: NSKeyValueObservation?

override func viewDidLayoutSubviews() {
    super.viewDidLayoutSubviews()
    sendDuoState(force: false)            // size, rotation, open/close, fold pose
}

private func sendDuoState(force: Bool) {
    guard let wv = webView else { return }
    func r(_ f: CGRect) -> [String: Double] { ["x": f.minX, "y": f.minY, "w": f.width, "h": f.height] }
    var s: [String: Any] = ["vbar": ""]
    switch traitCollection.verticalBarEdge {          // check the enum; "none" means bars stay horizontal
    case .leading:  s["vbar"] = "leading"
    case .trailing: s["vbar"] = "trailing"
    default: break
    }
    if let c = wv.reservedRegions(kind: .occlusion, options: []).first(where: { $0.isActive }) { s["cam"] = r(c.frame) }
    if let f = wv.reservedRegions(kind: .division,  options: []).first(where: { $0.isActive }) { s["fold"] = r(f.frame) }
    guard let data = try? JSONSerialization.data(withJSONObject: s), let json = String(data: data, encoding: .utf8) else { return }
    if json == lastDuo && !force { return }
    lastDuo = json
    wv.evaluateJavaScript("window.BRDuo ? BRDuo(\(json)) : (window.__brDuoPending = \(json))")
}
```

Checks while writing it:
- The web view must not be inset by the system (Capacitor default `ios.contentInset` "never"), so the web view's origin is the page's (0, 0). If it is inset, subtract the web view's frame origin.
- If `verticalBarEdge` stays "none" on the outer display because this view controller has no bars of its own, log it in the simulator and report back. Do not guess a fallback.
- Reserved region frames must be in `wv` coordinates (ask the web view, not the window).

## 3. Build and check

- Build number 13 (version 1.0). Xcode 27.3 already meets Apple's "Xcode 27.1 or later" rule for iPhone Duo.
- iPhone Duo simulator (needs Hanniel's OK in the simulator panel). For each case, take a screenshot and log the JSON sent:
  1. Closed, outer screen upright: tab bar is a side rail on the side iOS says; no button under the camera; Home, a chapter, the ••• menu, Find in page.
  2. Closed, sideways: same.
  3. Open flat, upright and sideways: looks like build 12 (bottom capsule), nothing sent but `vbar: ""`.
  4. Partly open like a laptop: Reading settings sheet sits below the fold.
  5. Partly open like a book: page, tab bar and reading toolbar in the right-hand half; sheets in the right-hand half.
  6. Text size at 70% in app settings: search field still 16px or larger (house rule).
- Compare with the previews in /mnt/project-files/bedside-ref-b13/previews/.
- App Store: iPhone Duo screenshots become required for submissions from April 2027. Take them from the simulator at submission time.
