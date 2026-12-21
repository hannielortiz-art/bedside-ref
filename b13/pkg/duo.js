/* DUO1 (build 13): iPhone Duo. The iOS app calls BRDuo({vbar, cam, fold}) whenever the pose, display or rotation changes:
   vbar = 'leading' | 'trailing' | '' (UITraitCollection.verticalBarEdge), cam = {x, y, w, h} of the outer camera occlusion,
   fold = {x, y, w, h} of an ACTIVE fold division; rects in CSS pixels of the page. Sets the attributes duo.css reads.
   If the page is not ready yet, the app leaves the state in window.__brDuoPending and this picks it up. */
(function () {
  var R = document.documentElement;
  var VARS = ['--duo-cam-w', '--duo-cam-h', '--duo-fold-a', '--duo-fold-b'];
  function safeTop() {
    var p = document.createElement('div');
    p.style.cssText = 'position:fixed;visibility:hidden;padding-top:env(safe-area-inset-top)';
    document.body.appendChild(p);
    var t = parseFloat(getComputedStyle(p).paddingTop) || 0;
    p.remove();
    return t;
  }
  function ok(r) { return r && isFinite(r.x) && isFinite(r.y) && r.w > 0 && r.h > 0; }
  window.BRDuo = function (s) {
    s = s || {};
    if (!document.body) { addEventListener('DOMContentLoaded', function () { BRDuo(s); }, { once: true }); return; }
    VARS.forEach(function (k) { R.style.removeProperty(k); });
    ['data-vbar', 'data-vside', 'data-cam', 'data-fold'].forEach(function (a) { R.removeAttribute(a); });
    var W = innerWidth, H = innerHeight;
    if (s.vbar === 'leading' || s.vbar === 'trailing') {
      var rtl = getComputedStyle(R).direction === 'rtl';
      R.setAttribute('data-vbar', s.vbar);
      R.setAttribute('data-vside', (s.vbar === 'leading') !== rtl ? 'left' : 'right');
    }
    var c = s.cam;
    if (ok(c)) {
      var top = c.y + c.h / 2 < H / 2, left = c.x + c.w / 2 < W / 2;
      /* a camera that sits wholly in the status bar is already handled by the safe area */
      if (!top || c.y + c.h > safeTop() + 1) {
        R.setAttribute('data-cam', (top ? 't' : 'b') + (left ? 'l' : 'r'));
        R.style.setProperty('--duo-cam-w', Math.ceil(left ? c.x + c.w : W - c.x) + 'px');
        R.style.setProperty('--duo-cam-h', Math.ceil(top ? c.y + c.h : H - c.y) + 'px');
      }
    }
    var f = s.fold;
    if (ok(f)) {
      var v = f.h > f.w;
      R.setAttribute('data-fold', v ? 'v' : 'h');
      R.style.setProperty('--duo-fold-a', Math.floor(v ? f.x : f.y) + 'px');
      R.style.setProperty('--duo-fold-b', Math.ceil(v ? f.x + f.w : f.y + f.h) + 'px');
    }
  };
  if (window.__brDuoPending) {
    var p = window.__brDuoPending; window.__brDuoPending = null;
    if (document.body) BRDuo(p); else addEventListener('DOMContentLoaded', function () { BRDuo(p); });
  }
})();
