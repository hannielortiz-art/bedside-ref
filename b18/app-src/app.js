/* Bedside Ref: reader app. No network calls; everything (settings, highlights, notes, reading place) stays
   in this device's storage. */
(function () {
  'use strict';
  const META = JSON.parse(document.getElementById('meta').textContent);
  const CH = META.chapters;            // [{id, kind, num, title, label, group, subs:[{id,num,t}]}]
  const IDMAP = META.idmap;            // element id -> chapter index
  const DRUGS = META.drugs || [];      // drug monographs in Section 49: [{id, t, ci}]
  const BYID = {}; CH.forEach((c, i) => { BYID[c.id] = i; });
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const DISC = '<strong>Not an official resource.</strong> Bedside Ref is a personal study project for general education. No hospital, health system or educator has reviewed or approved it. It is not medical advice or an order, and it may contain errors. Never act on anything here without an order, and check with the physician or other licensed provider responsible for the patient before any care decision. Your facility&rsquo;s policies, order sets, pharmacy, and preceptors always come first.';
  const DISC_VER = '2026-12-14';   // change this when the wording changes, so everyone sees the pop-up once more
  const COPY = '&copy; 2026 Hanniel G. Ortiz &middot; <a href="https://creativecommons.org/licenses/by-nc-nd/4.0/" rel="license noopener" target="_blank">CC BY-NC-ND 4.0</a>';
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ---------- storage (wrapped: private mode or blocked storage must not break reading) ----------
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  };
  const K_SET = 'bref.settings', K_HL = 'bref.highlights', K_POS = 'bref.position';
  const NAV = { href: location.href };   // B5: the address on screen, so a back swipe can be undone
  const DEFAULTS = { fs: 100, lh: 'normal', ps: 'normal', mg: 'normal', theme: 'auto', font: 'default', align: 'left', flow: 'paged', nightsched: 'off', awake: 'off', depth: 'deep', level: 'all', tables: 'cards', bbar: 'on', advopen: 'auto', hap: 'on', uiv: 2 };
  // UI1a (build of Nov 27, 2026): cards for wide tables and the bottom toolbar became the phone defaults. Before this build the
  // app saved every setting on every launch, so a saved 'scroll' or 'off' cannot be told from the old default. A settings object
  // with no uiv mark comes from before UI1a: its 'scroll' and 'off' are dropped once (so the new defaults apply) and a saved
  // 'cards' or 'on' (a choice the reader made) is kept. From then on uiv is 2 and every saved value is kept as chosen.
  const SET0 = store.get(K_SET, {});
  if (SET0 && typeof SET0 === 'object' && !Array.isArray(SET0) && !SET0.uiv) { if (SET0.tables === 'scroll') delete SET0.tables; if (SET0.bbar === 'off') delete SET0.bbar; }
  let settings = Object.assign({}, DEFAULTS, SET0 && typeof SET0 === 'object' && !Array.isArray(SET0) ? SET0 : {}, { uiv: DEFAULTS.uiv });
  let advEff = null, advDepth = null;   // DA: the Advanced default last applied to open blocks, and the reading depth it was applied in
  let HL = store.get(K_HL, []);
  if (!Array.isArray(HL)) HL = [];
  const saveHL = () => { if (!store.set(K_HL, HL)) toast('Could not save. Storage may be full or blocked.'); };
  try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
  // pins (favorites) and recently viewed places: this device only
  const K_PIN = 'bref.pins', K_REC = 'bref.recent', PIN_MAX = 40, REC_SHOW = 6;
  let PINS = store.get(K_PIN, []); if (!Array.isArray(PINS)) PINS = [];
  let REC = store.get(K_REC, []); if (!Array.isArray(REC)) REC = [];
  // spaced review (build F7): questions you marked as missed; this device only
  const K_REV = 'bref.review', K_REVN = 'bref.reviewdone', RV_DAYS = [1, 3, 7, 14, 30];
  let REV = store.get(K_REV, []); if (!Array.isArray(REV)) REV = [];
  const saveRev = () => { if (!store.set(K_REV, REV)) toast('Could not save. Storage may be full or blocked.'); };
  const today = () => { const d = new Date(); return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); };
  const dueNow = () => REV.filter((r) => r.due <= today());
  // weak-area quiz (build F8): tries and misses per chapter, from the quiz and from Review grades
  const K_QS = 'bref.quizstats';
  let QS = store.get(K_QS, {}); if (!QS || typeof QS !== 'object' || Array.isArray(QS)) QS = {};
  function qsNote(ch, missed) { if (!ch) return; const x = QS[ch] || (QS[ch] = { a: 0, m: 0 }); x.a++; if (missed) x.m++; store.set(K_QS, QS); }
  // examination countdown (build F9): the examination date you type, each item's tries, and your last 50 grades; this device only
  const K_EXAM = 'bref.examdate', K_TRY = 'bref.tried', K_GR = 'bref.grades', GR_MAX = 50, GR_MIN = 20;
  let TRY = store.get(K_TRY, {}); if (!TRY || typeof TRY !== 'object' || Array.isArray(TRY)) TRY = {};
  let GR = store.get(K_GR, []); if (!Array.isArray(GR)) GR = [];
  function gradeNote(k, got) {     // called by the quiz and Review grades
    if (!k) return;
    const x = TRY[k] || (TRY[k] = { a: 0, r: 0 }); x.a++; if (got) x.r++; x.d = today(); store.set(K_TRY, TRY);
    GR.push(got ? 1 : 0); if (GR.length > GR_MAX) GR = GR.slice(-GR_MAX); store.set(K_GR, GR);
  }
  // sections read (builds U5, U9): per numbered section, the day you last opened it (o) and the day you finished it (f);
  // My unit notes (U3) and the first-run tour flag (U6). This device only; Back up includes the first two.
  const K_READ = 'bref.read', K_UNIT = 'bref.unit', K_TOUR = 'bref.tour', READ_SECS = 20;
  // flashcards (build N3): cards you make from any passage; each also sits in Review under the key fc.<id>. This device only.
  const K_FC = 'bref.flash', FC_Q = 600, FC_A = 2000;
  let FC = store.get(K_FC, []); if (!Array.isArray(FC)) FC = [];
  const saveFC = () => { if (!store.set(K_FC, FC)) toast('Could not save. Storage may be full or blocked.'); };
  const fcGet = (id) => FC.find((c) => c.id === id);
  const isFc = (r) => typeof r.k === 'string' && r.k.indexOf('fc.') === 0;
  const fcHtml = (t) => '<p>' + esc(t).replace(/\n{2,}/g, '</p><p>').replace(/\n/g, '<br>') + '</p>';
  let READ = store.get(K_READ, {}); if (!READ || typeof READ !== 'object' || Array.isArray(READ)) READ = {};
  const saveRead = () => store.set(K_READ, READ);
  const isRead = (id) => !!(READ[id] && READ[id].f);
  const dayStr = (d) => { const x = new Date(d * 864e5); return new Date(x.getUTCFullYear(), x.getUTCMonth(), x.getUTCDate()).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }); };

  // ---------- settings ----------
  const LH = { compact: 1.35, normal: 1.55, roomy: 1.85 };
  const PS = { compact: '0.35em', normal: '0.7em', roomy: '1.15em' };
  const MG = { narrow: ['10px', '1000px'], normal: ['18px', '760px'], wide: ['30px', '640px'] };
  // HIG1: honor the iOS text size setting (Dynamic Type). A hidden probe set in the system body text style
  // measures 17 px at the default size; the ratio scales the reading size on top of the in-app setting.
  function sysTextScale() {
    try {
      const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
      if (!ios || !(window.CSS && CSS.supports && CSS.supports('font', '-apple-system-body')) || !document.body) return 1;
      const p = document.createElement('span'); p.className = 'ui'; p.setAttribute('aria-hidden', 'true');
      p.style.cssText = 'position:absolute;left:-999px;top:0;visibility:hidden;font:-apple-system-body;'; p.textContent = 'M';
      document.body.appendChild(p); const px = parseFloat(getComputedStyle(p).fontSize); p.remove();
      return px > 0 ? Math.min(2, Math.max(0.8, px / 17)) : 1;
    } catch (e) { return 1; }
  }
  function applySettings() {
    if (settings.font === 'legible') settings.font = 'default';   // FONT1: Atkinson Hyperlegible is now the default
    const r = document.documentElement.style;
    const base = window.matchMedia('(min-width: 900px)').matches ? 18 : 17;
    const fsPx = Math.min(44, base * settings.fs / 100 * sysTextScale());
    r.setProperty('--fs', fsPx.toFixed(2) + 'px');
    r.setProperty('--fsk', Math.min(2, fsPx / base).toFixed(3));   // HIG1: the app's own screens follow the text size too (1 at 100 percent)
    document.documentElement.toggleAttribute('data-bigtext', fsPx >= 21);   // HIG1: large text stacks label over value in Quick lookup
    document.documentElement.toggleAttribute('data-hugetext', fsPx >= 28);  // HIG1: very large text puts Home tiles in one column
    const hq = document.getElementById('q');   // HIG1: a short search hint at large text (the long one was cut off); the spoken label keeps the full wording
    if (hq) { if (!hq.dataset.ph) hq.dataset.ph = hq.placeholder; hq.placeholder = fsPx >= 21 ? 'Search' : hq.dataset.ph; hq.setAttribute('aria-label', hq.dataset.ph); }
    r.setProperty('--lh', LH[settings.lh] || 1.55);
    r.setProperty('--ps', PS[settings.ps] || '0.7em');
    const m = MG[settings.mg] || MG.normal; r.setProperty('--pad', m[0]); r.setProperty('--maxw', m[1]);
    if (!settings.font || settings.font === 'default') document.documentElement.removeAttribute('data-font');
    else document.documentElement.setAttribute('data-font', settings.font);
    document.documentElement.setAttribute('data-align', settings.align === 'justify' ? 'justify' : 'left');
    document.documentElement.setAttribute('data-flow', settings.flow === 'scroll' ? 'scroll' : 'paged');
    settings.depth = 'deep';   // B7: Quick mode is gone; every section shows its full text
    document.documentElement.setAttribute('data-depth', 'deep');
    document.documentElement.setAttribute('data-tables', settings.tables === 'cards' ? 'cards' : 'scroll');
    document.documentElement.setAttribute('data-bbar', settings.bbar === 'on' ? 'on' : 'off');
    $$('.depthseg button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.depth === (settings.depth === 'quick' ? 'quick' : 'deep'))));
    syncAdv();
    // Night is the dark theme plus a warm, low-glare tone (data-tone), so every dark rule still applies
    // Night schedule: Night from 19:00 to 07:00 by the device clock, then back to the chosen theme (never over Low vision)
    schedOn = nightNow();
    const th = schedOn ? 'night' : settings.theme;
    const root = document.documentElement, night = th === 'night';
    if (th === 'auto') root.removeAttribute('data-theme');
    else root.setAttribute('data-theme', night ? 'dark' : th);
    if (night) root.setAttribute('data-tone', 'night'); else root.removeAttribute('data-tone');
    const dark = night || th === 'dark' || (th === 'auto' && window.matchMedia('(prefers-color-scheme: dark)').matches);
    $$('meta[name="theme-color"]').forEach((m) => m.setAttribute('content', th === 'lowvision' ? '#000000' : night ? '#130d0a' : dark ? '#1b1e21' : th === 'sepia' ? '#f3ead9' : '#eceef2'));   // BG1: cool gray page   // PR2: the top bar's deep red (each theme's chrome color)
    store.set(K_SET, settings);
    syncSettingsUI();
    syncWake();
  }
  let schedOn = false;
  function nightNow() {
    if (settings.nightsched !== 'on' || settings.theme === 'lowvision') return false;
    const h = new Date().getHours(); return h >= 19 || h < 7;
  }
  // check the clock each minute and when the app comes back to the front
  const schedTick = () => { if (nightNow() !== schedOn) applySettings(); };
  setInterval(schedTick, 60000);
  // keep the screen awake (Screen Wake Lock API); the browser drops the lock when the app is hidden, so ask again on return
  let wake = null;
  const canWake = () => 'wakeLock' in navigator;
  function syncWake() {
    const want = settings.awake === 'on' && document.visibilityState === 'visible';
    if (want && !wake && canWake()) {
      wake = 'pending';
      navigator.wakeLock.request('screen').then((l) => { wake = l; l.addEventListener('release', () => { if (wake === l) wake = null; }); if (settings.awake !== 'on') { l.release(); } })
        .catch(() => { wake = null; });
    } else if (!want && wake && wake !== 'pending') { const l = wake; wake = null; l.release().catch(() => {}); }
    const n = $('#awakeNote'); if (n) n.hidden = !(settings.awake === 'on' && !canWake());
  }
  document.addEventListener('visibilitychange', () => { schedTick(); syncWake(); });
  // HIG1: pick up a changed iOS text size on return; keyboards: Done on number pads, no autocorrect in search fields
  let sysTS = 1;
  document.addEventListener('visibilitychange', () => { if (document.hidden) return; const s = sysTextScale(); if (s !== sysTS) { sysTS = s; applySettings(); } });
  // B5: while the keyboard is up the bottom tab bar steps aside (it rode up over fields), the top bar stays in view,
  // and Return on a one-line field closes the keyboard
  let kbT = null;
  const isField = (t) => !!t && (t.tagName === 'TEXTAREA' || (t.tagName === 'INPUT' && !/^(checkbox|radio|range|button|submit|file|color|reset)$/.test(t.type)));
  const kbPin = () => { const b = $('#bar'), vv = window.visualViewport; if (!b || !vv) return; const y = document.documentElement.classList.contains('kbopen') ? Math.max(0, vv.offsetTop) : 0; b.style.transform = y ? 'translateY(' + y + 'px)' : ''; };
  const kbSet = (on) => { clearTimeout(kbT); if (on) { document.documentElement.classList.add('kbopen'); kbPin(); return; }
    kbT = setTimeout(() => { if (isField(document.activeElement)) return; document.documentElement.classList.remove('kbopen'); kbPin(); }, 150); };
  if (window.visualViewport) { window.visualViewport.addEventListener('scroll', kbPin); window.visualViewport.addEventListener('resize', kbPin); }
  document.addEventListener('focusout', () => kbSet(false));
  document.addEventListener('focusin', (e) => {
    const t = e.target; if (isField(t)) kbSet(true);
    if (!t || t.tagName !== 'INPUT') return;
    if (t.type === 'text' && !t.getAttribute('enterkeyhint')) t.setAttribute('enterkeyhint', 'done');
    if (t.type === 'number' && !t.getAttribute('enterkeyhint')) t.setAttribute('enterkeyhint', 'done');
    if (t.type === 'search') { if (!t.getAttribute('autocorrect')) t.setAttribute('autocorrect', 'off'); if (!t.getAttribute('aria-label') && t.placeholder) t.setAttribute('aria-label', t.placeholder); }
  });
  document.addEventListener('keydown', (e) => { const t = e.target; if (e.key === 'Enter' && t && t.tagName === 'INPUT' && (t.type === 'number' || t.type === 'text')) t.blur(); });
  function syncSettingsUI() {
    $('#fsOut').textContent = settings.fs + '%';
    $$('#settings .seg, #settings .fontpick').forEach((seg) => {
      const key = seg.dataset.key;
      $$('button', seg).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.v === settings[key])));
    });
  }

  // ---------- text model: same walk for search, highlights and selections ----------
  function walker(root) {
    return document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        const p = n.parentNode;
        if (!p) return NodeFilter.FILTER_REJECT;
        if (p.closest && p.closest('svg,style,script,.ui')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
  }
  function textOf(root) {
    const w = walker(root); let s = '', n;
    while ((n = w.nextNode())) s += n.data;
    return s;
  }
  function pointToOffset(root, node, off) {
    const w = walker(root); let sum = 0, n;
    if (node.nodeType === 3) {
      while ((n = w.nextNode())) { if (n === node) return sum + off; sum += n.data.length; }
      return -1;
    }
    const r = document.createRange(); r.setStart(node, off); r.collapse(true);
    while ((n = w.nextNode())) {
      if (r.comparePoint(n, n.data.length) <= 0) sum += n.data.length; else break;
    }
    return sum;
  }
  function wrapRange(root, s, e, make) {
    if (e <= s) return [];
    const w = walker(root), segs = []; let pos = 0, n;
    while ((n = w.nextNode())) {
      const L = n.data.length, a = pos, b = pos + L; pos = b;
      if (b <= s) continue; if (a >= e) break;
      segs.push([n, Math.max(0, s - a), Math.min(L, e - a)]);
    }
    const out = [];
    segs.forEach(([node, x, y]) => {
      if (x === y) return;
      let t = node;
      if (y < t.data.length) t.splitText(y);
      if (x > 0) t = t.splitText(x);
      if (!t.data.trim() && segs.length > 1) return; // skip whitespace-only pieces between blocks
      const m = make(); t.parentNode.insertBefore(m, t); m.appendChild(t); out.push(m);
    });
    return out;
  }
  function unwrap(sel, root) {
    $$(sel, root).forEach((m) => { const p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m); p.normalize(); });
  }

  // ---------- chapter text cache (for search) ----------
  const TXT = [], LOW = [];
  function chText(i) {
    if (TXT[i] == null) { const t = document.getElementById('c' + i); TXT[i] = t ? textOf(t.content) : ''; LOW[i] = TXT[i].toLowerCase(); }
    return TXT[i];
  }

  // ---------- rendering ----------
  const page = $('#page');
  let cur = -1;
  const SECTXT = {};                    // chapter index -> its text, for highlight offsets
  const continuous = () => settings.flow === 'scroll';
  const secOf = (i) => page.querySelector('section.chap[data-ci="' + i + '"]');
  const txt = (i) => (SECTXT[i] != null ? SECTXT[i] : '');
  const label = (c) => (c.num ? c.num + '  ' : '') + c.title;
  function setBar(i) {
    const t = $('#bartitle');
    if (i < 0) { t.innerHTML = 'Home'; document.title = 'Bedside Ref'; return; }
    const c = CH[i];
    t.innerHTML = (c.num ? '<span class="n">' + esc(c.num) + '</span>' : '') + esc(c.kind === 'part' ? c.label + ': ' + c.title : c.title);
    document.title = c.title + ' | Bedside Ref';
  }
  // ---------- pins and recently viewed ----------
  const OUTICO = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="6.5" x2="20" y2="6.5"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17.5" x2="13.5" y2="17.5"/></svg>';
  const STAR = (on) => '<svg viewBox="0 0 24 24" aria-hidden="true" fill="' + (on ? 'currentColor' : 'none') + '" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 2.8l2.53 6.12 6.6.51-5.04 4.3 1.55 6.44L12 16.7l-5.64 3.47 1.55-6.44-5.04-4.3 6.6-.51Z"/></svg>';
  function place(id) {           // a chapter id or a subsection id -> {i, sub}
    if (BYID[id] != null) return { i: BYID[id], sub: null };
    const i = IDMAP[id]; if (i == null) return null;
    const k = (CH[i].subs || []).findIndex((x) => x.id === id);
    return k < 0 ? null : { i: i, sub: CH[i].subs[k], k: k };
  }
  function partOf(i) { for (let j = i; j >= 0; j--) if (CH[j].kind === 'part') return CH[j].label + ': ' + CH[j].title; return CH[i].group || ''; }
  const isPinned = (id) => PINS.some((p) => p.id === id);
  function pinRows() {           // pins that still exist, in book order
    return PINS.map((p) => ({ id: p.id, w: place(p.id) })).filter((x) => x.w)
      .sort((a, b) => (a.w.i - b.w.i) || ((a.w.sub ? a.w.k + 1 : 0) - (b.w.sub ? b.w.k + 1 : 0)));
  }
  function savePins() { if (!store.set(K_PIN, PINS)) toast('Could not save. Storage may be full or blocked.'); }
  function setPin(id, on, quiet) {
    const had = isPinned(id);
    if (on === had) return;
    if (on) { if (PINS.length >= PIN_MAX) { toast('You can pin up to ' + PIN_MAX + '. Unpin one first.'); return; } PINS.push({ id: id, t: Date.now() }); }
    else PINS = PINS.filter((p) => p.id !== id);
    savePins(); syncStars(); renderQuick(); if (cur < 0 && $('.home', page)) renderShelf();
    if (!quiet) toast(on ? 'Pinned to Home.' : 'Unpinned.', 'Undo', () => setPin(id, !on, true));
  }
  function syncStars() {
    $$('[data-pin]', page).forEach((b) => {
      const on = isPinned(b.dataset.pin), nm = b.dataset.nm || '';
      b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', (on ? 'Unpin ' : 'Pin to Home: ') + nm);
      b.innerHTML = STAR(on) + (b.classList.contains('pinsec') ? '<span>' + (on ? 'Pinned' : 'Pin to Home') + '</span>' : '');
    });
  }
  function addStars(sec, i) {    // a star beside the section title and every subsection heading (all .ui, so highlights ignore them)
    const c = CH[i]; if (c.kind === 'part') return;
    const h2 = $('h2', sec);
    if (h2) { const b = document.createElement('button'); b.className = 'pin pinsec ui'; b.dataset.pin = c.id; b.dataset.nm = label(c); const row = document.createElement('div'); row.className = 'pinrow ui';
      if ((c.subs || []).length >= 2) { const ob = document.createElement('button'); ob.type = 'button'; ob.className = 'outbtn ui'; ob.setAttribute('aria-label', 'On this page: jump to a subsection of ' + label(c).replace(/\s+/g, ' ')); ob.innerHTML = OUTICO + '<span>On this page</span>'; row.appendChild(ob); }
      if (c.kind === 'sec' && $('.qbtn', sec)) { const d = document.createElement('span'); d.className = 'seg depthseg ui'; d.setAttribute('role', 'group'); d.setAttribute('aria-label', 'Reading depth');
        const q = settings.depth === 'quick';
        d.innerHTML = '<button type="button" data-depth="quick" aria-pressed="' + q + '">Quick</button><button type="button" data-depth="deep" aria-pressed="' + !q + '">Deep</button>'; row.appendChild(d); }
      const pb = document.createElement('button'); pb.type = 'button'; pb.className = 'prbtn ui'; pb.dataset.act = 'printpart'; pb.dataset.ci = i; pb.setAttribute('aria-label', 'Print ' + label(c).replace(/\s+/g, ' ')); pb.innerHTML = PRN_ICO + '<span>Print</span>'; row.appendChild(pb);
      row.appendChild(b); h2.after(row); }
    (c.subs || []).forEach((x) => {
      const el = document.getElementById(x.id); if (!el || !sec.contains(el)) return;
      const b = document.createElement('button'); b.className = 'pin pinsub ui'; b.dataset.pin = x.id; b.dataset.nm = (x.num ? x.num + ' ' : '') + x.t; el.appendChild(b);
      // PR1: one Print button per subsection; it opens #prPop, where the reader picks the full subsection or the topic sheet
      const pb = document.createElement('button'); pb.type = 'button'; pb.className = 'prbtn prsub ui'; pb.dataset.act = 'printchoice'; pb.dataset.ci = i; pb.dataset.sub = x.id; pb.setAttribute('aria-label', 'Print ' + (x.num ? x.num + ' ' : '') + x.t + ': choose the full subsection or a one-page topic sheet'); pb.setAttribute('aria-haspopup', 'dialog'); pb.innerHTML = PRN_ICO; el.appendChild(pb);
    });
  }
  function recentRows() {        // newest first, skipping the place you are in (or will Continue to)
    const pos = store.get(K_POS, null), here = cur >= 0 ? CH[cur].id : (pos ? pos.ch : null);
    return REC.filter((r) => r.ch !== here && BYID[r.ch] != null).slice(0, REC_SHOW);
  }
  function noteRecent(i, r) {
    const line = window.innerHeight * 0.3, sub = subAt(i, (el) => el.getBoundingClientRect().top <= line);
    const id = CH[i].id, e = { ch: id, sub: sub ? sub.id : null, r: r, t: Date.now() };
    if (REC[0] && REC[0].ch === id) REC[0] = e; else REC = [e].concat(REC.filter((x) => x.ch !== id)).slice(0, REC_SHOW + 1);
    store.set(K_REC, REC);
  }
  function when(t) {
    const d = new Date(t), now = new Date(), hm = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
    const day = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime(), diff = Math.round((day(now) - day(d)) / 864e5);
    return diff === 0 ? 'Today ' + hm : diff === 1 ? 'Yesterday ' + hm : d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  }
  function pinItem(x, cls) {
    const w = x.w, c = CH[w.i], num = w.sub ? w.sub.num : c.num;
    return '<div class="prow"><button class="pitem ' + cls + '" data-act="openpin" data-id="' + esc(x.id) + '"><span class="n">' + (num ? esc(num) : '&#9733;') + '</span><span class="pt"><b>' + esc(w.sub ? w.sub.t : c.title) + '</b><small>' + esc(w.sub ? label(c) : partOf(w.i)) + '</small></span></button>' +
      '<button class="px" data-act="unpin" data-id="' + esc(x.id) + '" aria-label="Unpin ' + esc(w.sub ? w.sub.t : c.title) + '"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg></button></div>';
  }
  function recItem(r, cls) {
    const i = BYID[r.ch], c = CH[i], sub = r.sub ? (c.subs || []).find((x) => x.id === r.sub) : null;
    return '<div class="prow"><button class="pitem ' + cls + '" data-act="recent" data-ch="' + esc(r.ch) + '"><span class="n">' + (c.num ? esc(c.num) : '&bull;') + '</span><span class="pt"><b>' + esc(c.title) + '</b><small>' +
      (sub ? esc((sub.num ? sub.num + ' ' : '') + sub.t) + ' &middot; ' : '') + esc(when(r.t)) + '</small></span></button></div>';
  }
  let shelfEdit = false;
  function renderShelf() {
    const home = $('.home', page); if (!home) return;
    let el = $('.shelf', home);
    const pins = pinRows(), rec = recentRows();
    if (!pins.length && !rec.length) { if (el) el.remove(); return; }
    if (!el) { el = document.createElement('div'); el.className = 'shelf ui'; home.appendChild(el); orderHome(home); }
    if (!pins.length) shelfEdit = false;
    el.classList.toggle('editing', shelfEdit);
    el.innerHTML = '<div class="shh"><h3>' + STAR(true) + 'Pinned</h3>' + (pins.length ? '<button class="txt" data-act="pinedit">' + (shelfEdit ? 'Done' : 'Edit') + '</button>' : '') + '</div>' +
      (pins.length ? pins.map((x) => pinItem(x, '')).join('') : '<p class="shtip">Tap the &#9734; beside any section or subsection title to pin it here.</p>') +
      (rec.length ? '<div class="shh"><h3><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>Recently viewed</h3><button class="txt" data-act="recclear">Clear</button></div>' + rec.map((r) => recItem(r, '')).join('') : '') +
      '<p class="shtip">Saved on this device only.</p>';
  }
  function renderQuick() {        // the same lists at the top of the Contents menu
    const q = $('#tocquick'); if (!q) return;
    const pins = pinRows(), rec = recentRows();
    q.innerHTML = (pins.length ? '<div class="qh">Pinned</div>' + pins.map((x) => pinItem(x, 'q')).join('') : '') +
      (rec.length ? '<div class="qh">Recently viewed</div>' + rec.map((r) => recItem(r, 'q')).join('') : '') +
      (!pins.length ? '<p class="qtip">Tip: tap &#9734; beside any title to pin it.</p>' : '');
  }
  function renderHome() {
    cur = -1;
    const pos = store.get(K_POS, null);
    const ci = pos && BYID[pos.ch] != null ? BYID[pos.ch] : -1;
    const first = BYID['sFWD'] != null ? BYID['sFWD'] : 0;
    // UI1b: a tile Home. Search first, then one way forward (Start or Continue, with how far you are), then the tools as tiles.
    // The cover is on the About page (Hanniel 23:24 did not want it at the end of Home).
    page.innerHTML = '<div class="home tiles"><div class="hhead ui"><img src="icon-192.png" alt=""><p><b>Bedside Ref</b><small>Orientation to CCRN: An ICU Nurse&rsquo;s Bedside Reference</small></p></div>' +
      '<button type="button" class="hsearch ui" data-act="opensearch"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true" stroke-linejoin="round"><circle cx="11" cy="11" r="7.5"/><line x1="16.3" y1="16.3" x2="20.8" y2="20.8"/></svg><span>Search the book, laboratory values, drips, and calculators</span></button></div>';
    // one way forward, like turning the page: Start for new readers, Continue for returning ones
    const b = document.createElement('button'); b.className = 'btn gostart hero';
    if (ci >= 0) {
      const pct = Math.max(0, Math.min(100, Math.round(100 * ((pos && pos.r) || 0))));
      b.dataset.act = 'resume';
      b.innerHTML = '<span class="hk">Continue reading</span><b>' + esc(label(CH[ci])) + '</b>' + (pct > 0 ? '<span class="hbar" aria-hidden="true"><i style="width:' + pct + '%"></i></span><small>About ' + pct + '% through this section</small>' : '<small>Pick up where you left off</small>');
    } else { b.dataset.go = CH[first].id; b.innerHTML = '<span class="hk">Start reading</span><b>' + esc(CH[first].title) + '</b><small>Begins with the ' + esc(CH[first].title.toLowerCase()) + '</small>'; }
    const home = page.querySelector('.home');
    home.appendChild(b);
    renderLevel(home);
    renderPearl(home);
    renderExamHome(home);
    renderShelf(); renderQuick();
    orderHome(home);
    setBar(-1); markToc(-1); $('#prog i').style.width = '0';
    window.scrollTo(0, 0);
  }
  // ---------- My level (build F6): what Home puts first. Each list only points to sections already in the book;
  // titles come from the book at run time, and an id the edition lacks is skipped ----------
  const LEVELS = {
    all: { name: 'All', order: ['tools', 'exam', 'pearl', 'shelf'] },   // UI1b: tools first, for a fast bedside lookup; the examination countdown (when a date is set) right after
    newgrad: { name: 'New grad', h: 'Start here', sub: 'Orientation and your first year, in reading order',
      ids: ['s1', 's3', 's6', 's7', 's8', 's9', 's10', 's11', 'x21-0'], order: ['list', 'pearl', 'tools', 'exam', 'shelf'] },
    experienced: { name: 'Experienced', h: 'Bedside reference', sub: 'Reference sections, arrival pathways, and target tables',
      ids: ['s32', 's33', 's34', 's35', 'x25-33', 'x22-59', 'x22-60', 'x26-33', 'x26-35'], order: ['tools', 'exam', 'shelf', 'list', 'pearl'] },
    ccrn: { name: 'CCRN prep', h: 'CCRN prep', sub: 'The examination, the test plan and thinking across systems',
      ids: ['x36-1', 'x36-3', 's38', 's37', 's39'], order: ['exam', 'list', 'pearl', 'tools', 'shelf'] }
  };
  const LV_KEYS = ['all', 'newgrad', 'experienced', 'ccrn'];
  const level = () => (LEVELS[settings.level] ? settings.level : 'all');
  function lvlItem(id) {
    const w = place(id); if (!w) return '';
    const c = CH[w.i], num = w.sub ? w.sub.num : c.num;
    return '<div class="prow"><button class="pitem" data-act="openpin" data-id="' + esc(id) + '"><span class="n">' + (num ? esc(num) : '&bull;') + '</span><span class="pt"><b>' + esc(w.sub ? w.sub.t : c.title) + '</b><small>' + esc(w.sub ? label(c) : partOf(w.i)) + '</small></span></button></div>';
  }
  function renderLevel(home) {
    if (!home) return;
    const L = level(), lv = LEVELS[L];
    let pick = $('.lvlpick', home);
    if (!pick) { pick = document.createElement('div'); pick.className = 'lvlpick ui'; home.appendChild(pick); }
    pick.innerHTML = '<span class="lvlh" id="lvlh">My level</span><span class="seg lvlseg" role="group" aria-labelledby="lvlh">' +
      LV_KEYS.map((k) => '<button type="button" data-act="level" data-v="' + k + '" aria-pressed="' + (k === L) + '">' + esc(LEVELS[k].name) + '</button>').join('') + '</span>';
    const rows = (lv.ids || []).map(lvlItem).filter(Boolean);
    let list = $('.lvllist', home);
    if (!rows.length) { if (list) list.remove(); return; }
    if (!list) { list = document.createElement('div'); list.className = 'lvllist ui'; home.appendChild(list); }
    list.dataset.level = L;
    list.innerHTML = '<div class="shh"><h3>' + esc(lv.h) + '</h3></div><p class="lvlsub">' + esc(lv.sub) + '</p>' + rows.join('');
  }
  function orderHome(home) {       // the blocks under Start or Continue, in this level's order
    if (!home) return;
    const sel = { exam: '.examcd', list: '.lvllist', pearl: '.homeextra', tools: '.hometools', shelf: '.shelf' };
    LEVELS[level()].order.forEach((k) => { const el = $(sel[k], home); if (el) home.appendChild(el); });
  }
  function refreshLevel() { const home = cur < 0 && $('.home', page); if (home) { renderLevel(home); renderExamHome(home); orderHome(home); } }
  function setLevel(v) {
    if (!LEVELS[v] || v === level()) return;
    settings.level = v; applySettings(); refreshLevel();
    toast(v === 'all' ? 'Home shows everything in the usual order.' : 'Home is set for ' + LEVELS[v].name + '.');
  }
  // ---------- pearl of the day: a sentence already in the book, with its own citation (pearls.py, build_app.py) ----------
  const PEARLS = META.pearls || [];
  let pearlShift = 0;
  function pearlIndex() {        // the same pearl all day, by the device's local date
    const d = new Date(), day = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5);
    return PEARLS.length ? (((day + pearlShift) % PEARLS.length) + PEARLS.length) % PEARLS.length : -1;
  }
  function renderPearl(home) {
    if (!home) return;
    let el = $('.homeextra', home);
    if (!el) { el = document.createElement('div'); el.className = 'homeextra ui'; home.appendChild(el); }
    const k = pearlIndex(), p = k >= 0 ? PEARLS[k] : null;
    let h = '';
    if (p) {
      const where = (p.num ? p.num + ' ' : '') + p.st, go2 = p.sub || CH[p.ci].id;
      h += '<div class="pearl"><div class="phd"><h3>Pearl of the day</h3>' + (PEARLS.length > 1 ? '<button class="txt" data-act="nextpearl" type="button">Another</button>' : '') + '</div>' +
        '<p class="ptx">' + (p.lead ? '<b>' + esc(p.lead) + '</b> ' : '') + esc(p.t) + '</p>' +
        '<p class="psrc">Source: ' + p.refs.map((r) => esc(r.t)).join('; ') + '</p>' +
        '<p class="pmore"><a href="#/' + esc(go2) + '" data-go="' + esc(go2) + '">Read more: ' + esc(where) + '</a></p></div>';
    }
    el.innerHTML = h; el.hidden = !h;
    let tl = $('.hometools', home);
    if (!tl) { tl = document.createElement('div'); tl.className = 'hometools ui'; home.appendChild(tl); }
    const ico = (d) => '<svg class="tico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>';
    const due = dueNow().length;
    tl.innerHTML = '<button class="btn alt toolsbtn tile" data-go="lookup" type="button">' + ico('<circle cx="11" cy="11" r="8"/><line x1="16.66" y1="16.66" x2="21" y2="21"/><line x1="8.2" y1="9" x2="13.8" y2="9"/><line x1="8.2" y1="13" x2="11.8" y2="13"/>') + '<b>Quick lookup</b><small>Drugs, drips, laboratory values, abbreviations</small></button>' +
      '<button class="btn alt toolsbtn tile" data-go="tools" type="button">' + ico('<rect x="4" y="2.2" width="16" height="19.6" rx="2.5"/><rect x="8" y="6.2" width="8" height="4" rx="1"/><path d="M8 14.2h.01M12 14.2h.01M16 14.2h.01"/><path d="M8 18h.01M12 18h.01M16 18h.01"/>') + '<b>Calculators</b><small>MAP, P/F, GCS, RASS, SOFA and more</small></button>' +
      '<button class="btn alt toolsbtn tile" data-act="lktab" data-v="labs" type="button">' + ico('<line x1="8.5" y1="3" x2="15.5" y2="3"/><path d="M10 3v5.2a2 2 0 0 1-.27 1L4.83 17.7A2.2 2.2 0 0 0 6.73 21h10.54a2.2 2.2 0 0 0 1.9-3.3L14.27 9.2a2 2 0 0 1-.27-1V3"/><path d="M6.2 15.5c2-.8 3.9-.8 5.8 0s3.8.8 5.8 0"/>') + '<b>Laboratory</b><small>Ranges and action thresholds</small></button>' +
      '<button class="btn alt toolsbtn tile" data-act="lktab" data-v="inf" type="button">' + ico('<path d="M12 2v2.2H8.2a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h7.6a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H12"/><path d="M13 7.5h2M13 10.5h2"/><path d="M12 14.2v1.6"/><path d="M12 16.8c-1.4 1.6-2 2.5-2 3.2a2 2 0 0 0 4 0c0-.7-.6-1.6-2-3.2z"/>') + '<b>Infusions</b><small>Label-checked drip rows</small></button>' +
      '<button class="btn alt toolsbtn tile rvhome" data-go="review" type="button">' + ico('<path d="M21 12a9 9 0 1 1-2.64-6.36"/><polyline points="18.36 2.2 18.36 5.64 14.92 5.64"/><polyline points="8.5 12.2 11 14.7 15.2 10.5"/>') + '<b>Review</b><small>' + (REV.length ? (due ? due + ' due today' : 'Nothing due today') : 'Missed questions come back here') + '</small></button>' +
      '<button class="btn alt toolsbtn tile" data-go="quiz" type="button">' + ico('<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 0 1 5 0c0 1.7-2.5 2-2.5 3.7"/><path d="M12 16.8h.01"/>') + '<b>Quiz</b><small>Weak areas, a section, timed practice</small></button>' +
      '<button class="btn alt toolsbtn tile" data-go="scenarios" type="button">' + ico('<path d="M20.5 14.5A2.5 2.5 0 0 1 18 17H8l-4.5 3.5V6.5A2.5 2.5 0 0 1 6 4h12a2.5 2.5 0 0 1 2.5 2.5Z"/><line x1="8" y1="8.5" x2="16" y2="8.5"/><line x1="8" y1="12.5" x2="13.5" y2="12.5"/>') + '<b>Scenarios</b><small>Bedside cases with hidden answers</small></button>' +
      '<button class="btn alt toolsbtn tile" data-go="unit" type="button">' + ico('<path d="M5 21.2V4.5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16.7"/><line x1="3" y1="21.2" x2="21" y2="21.2"/><path d="M9.5 21.2V16a1.2 1.2 0 0 1 1.2-1.2h2.6a1.2 1.2 0 0 1 1.2 1.2v5.2"/>') + '<b>My unit' + (unitLabel() ? ': ' + esc(unitLabel()) : '') + '</b><small>Your phone numbers, places, policies</small></button>';
  }
  // ---------- quick lookup (#/lookup): an index of text already in the book (build_app.py); tap a row to open it there ----------
  const LK = META.lookup || { drugs: [], labs: [], tubes: [], timing: [], gloss: [] };
  if (!LK.abg) LK.abg = [];
  if (!LK.inf) LK.inf = [];                    // H3: Section 50 rows checked against each drug's label (build_app.py)
  const lk = { tab: 'drugs', q: '', spec: 'all' };   // kept while the app is open, so Back returns to the same list
  if (!LK.labtags) LK.labtags = [];            // LB1: specialty tags on the Section 51 lab rows (build_app.py)
  const LKTABS = [['drugs', 'Drugs'], ['inf', 'Infusions'], ['labs', 'Laboratory'], ['gloss', 'Abbreviations']];
  const norm = (x) => String(x).toLowerCase().replace(/[‐-―−]/g, '-').replace(/\s+/g, ' ').trim();
  function lkWords(q) {                        // words to match; an abbreviation or nickname also matches what it stands for
    q = norm(q); if (!q) return null;
    const alt = [];
    const m = SYN[q] || (q.length > 3 && /s$/.test(q) && SYN[q.slice(0, -1)]);
    if (m) m.forEach((x) => { alt.push(norm(x[0])); x[1].forEach((y) => alt.push(norm(y))); });
    return { all: q.split(' '), alt: alt };
  }
  function lkHit(text, w) {
    if (!w) return true;
    const t = norm(text);
    return w.all.every((x) => t.includes(x)) || w.alt.some((x) => x && t.includes(x));
  }
  const lkText = {
    drugs: (x) => x.t + ' ' + x.g,
    labs: (x) => x.t + ' ' + (x.n || '') + ' ' + (x.c || '') + ' ' + (x.y || '') + ' ' + (x.r || '') + ' ' + (x.g || '') + ' ' + (x.s || []).join(' ') + ' ' + (x.a || '') + ' ' + (x.x || '') + ' ' + (x.w || '') + (x.kind === 'a' ? ' arterial blood gas abg' : ''),
    gloss: (x) => x.t + ' ' + x.d,
    inf: (x) => x.t + ' ' + x.f.map((f) => f[1]).join(' ') + ' infusion drip'
  };
  const lkLabs = () => LK.labs.map((x) => Object.assign({ kind: 'v' }, x)).concat(LK.abg.map((x) => Object.assign({ kind: 'a' }, x)), LK.tubes.map((x) => Object.assign({ kind: 'o' }, x)), LK.timing.map((x) => Object.assign({ kind: 'w' }, x)));
  function lkList(tab, w) {
    const src = tab === 'drugs' ? LK.drugs : tab === 'inf' ? LK.inf : tab === 'labs' ? lkLabs() : LK.gloss;
    let out = src.filter((x) => lkHit(lkText[tab](x), w));
    if (tab === 'labs' && lk.spec !== 'all') out = out.filter((x) => x.kind === 'v' && (x.s || []).indexOf(lk.spec) >= 0);   // LB1 specialty filter
    if (tab === 'inf' && w) out.sort((a, b) => lkHit(b.t, w) - lkHit(a.t, w));   // a drug named by the filter comes first
    return out;
  }
  function lkSub(id) {                          // "51.A Order of the draw" from the chapter's subsections
    for (const c of CH) for (const x of (c.subs || [])) if (x.id === id) return (x.num ? x.num + ' ' : '') + x.t;
    return '';
  }
  function lkSubOf(rowId, ci) {                 // the subsection a row sits under, by reading the chapter template
    const t = document.getElementById('c' + ci); if (!t) return null;
    const d = t.content; const row = d.getElementById(rowId); if (!row) return null;
    let found = null;
    d.querySelectorAll('h3[id]').forEach((h) => { if (h.compareDocumentPosition(row) & Node.DOCUMENT_POSITION_FOLLOWING) found = h.id; });
    return found;
  }
  function renderLookup(scrollY) {
    cur = -1;
    page.innerHTML = '<div id="content" class="terms about lookup"><h2 id="lookup-top"><span class="h2ttl">Quick lookup</span></h2>' +
      '<p class="lkintro">An index of the book&rsquo;s drug monographs, label-checked infusion rows, laboratory tables, and Glossary. Each row is the book&rsquo;s own text; tap it to open that place in the book, with its sources.</p>' +
      '<div class="lkbar ui"><div class="seg lktabs" role="group" aria-label="Lists"></div>' +
      '<input id="lkq" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search">' +
      '<div class="lkspec filters" role="group" aria-label="Specialty" hidden></div></div>' +
      '<div id="lklist"></div></div>' +
      '<div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    $('#bartitle').textContent = 'Quick lookup'; document.title = 'Quick lookup | Bedside Ref';
    markToc(-1); $('#prog i').style.width = '0';
    const q = $('#lkq', page); q.value = lk.q;
    q.addEventListener('input', () => { lk.q = q.value; drawLookup(); });
    $('.lktabs', page).addEventListener('click', (e) => {
      const b = e.target.closest('button[data-tab]'); if (!b) return;
      lk.tab = b.dataset.tab; drawLookup(); window.scrollTo(0, 0);
    });
    $('.lkspec', page).addEventListener('click', (e) => {
      const b = e.target.closest('button[data-spec]'); if (!b) return;
      lk.spec = b.dataset.spec; drawLookup(); window.scrollTo(0, 0);
    });
    drawLookup();
    if (typeof scrollY === 'number') requestAnimationFrame(() => window.scrollTo(0, scrollY)); else window.scrollTo(0, 0);
  }
  function drawLookup() {
    const w = lkWords(lk.q);
    $('.lktabs', page).innerHTML = LKTABS.map(([k, t]) => {
      const n = lkList(k, w).length;
      return '<button type="button" data-tab="' + k + '" aria-pressed="' + (k === lk.tab) + '">' + t + ' <span class="lkn">' + n + '</span></button>';
    }).join('');
    $('#lkq', page).placeholder = 'Filter ' + { drugs: 'drugs', inf: 'infusions', labs: 'labs', gloss: 'abbreviations' }[lk.tab];
    const sp = $('.lkspec', page);                 // LB1: specialty chips, Labs tab only
    sp.hidden = lk.tab !== 'labs' || !LK.labtags.length;
    if (!sp.hidden) sp.innerHTML = '<span class="lkspecl" aria-hidden="true">Specialty</span>' + [['all', 'All']].concat(LK.labtags.map((t) => [t, t])).map(([k, t]) =>
      '<button type="button" data-spec="' + esc(k) + '" aria-pressed="' + (k === lk.spec) + '">' + esc(t) + '</button>').join('');
    const L = lkList(lk.tab, w);
    let h = '';
    const row = (id, inner, extra, ci, go) => '<li class="lkc c' + ((ci || 0) % 5) + '"><a class="lkrow" href="#' + esc(id) + '">' + inner + (go ? '<span class="lkgo">' + go + ' &rsaquo;</span>' : '') + '</a>' + (extra || '') + '</li>';
    const kcls = (k) => /^(watch|action threshold)/i.test(k) ? ' lkw' : /^report/i.test(k) ? ' lkr' : /(dosing|range)$/i.test(k) ? ' lkd' : '';
    const kv = (k, v) => '<span class="lkkv' + kcls(k) + '"><i>' + esc(k) + '</i><span class="lkv">' + lkXr(esc(v)) + '</span></span>';
    const nm = (t) => '<b class="lkt">' + esc(t) + '</b>';
    if (lk.tab === 'drugs') {
      let g = null, n = 0;
      L.forEach((x) => {
        if (x.g !== g) { if (g !== null) h += '</ul>'; g = x.g; n = 0; h += '<h3 class="lkh">' + (x.gn ? '<span class="h3num">' + esc(x.gn) + '</span>' : '') + esc(x.g) + '</h3><ul class="lkul">'; }
        h += row(x.id, nm(x.t), x.dd ? '<a class="lkdd" href="#' + esc(x.dd[0]) + '">Deep dive: ' + esc(x.dd[1]) + '</a>' : '', n++, 'Open the monograph');
      });
      if (g !== null) h += '</ul>';
    } else if (lk.tab === 'inf') {
      h += '<p class="lknote">' + esc(LK.infnote || '') + '</p>';
      let g = null, n = 0;
      L.forEach((x) => {
        if (x.g !== g) {
          if (g !== null) h += '</ul>'; g = x.g; n = 0;
          const sb = lkSub(x.g); const m = sb.match(/^(\S+) (.*)$/);
          h += '<h3 class="lkh">' + (m ? '<span class="h3num">' + esc(m[1]) + '</span>' + esc(m[2]) : esc(sb)) + '</h3><ul class="lkul">';
        }
        h += row(x.id, nm(x.t) + x.f.map((f) => kv(f[0], f[1])).join(''), '', n++, 'Open the row and its sources');
      });
      if (g !== null) h += '</ul>';
    } else if (lk.tab === 'labs') {
      h += '<p class="lknote">' + esc(LK.labnote) + '</p>';
      if (lk.spec !== 'all') h += '<p class="lknote lkspecnote">Showing ' + esc(lk.spec) + ' laboratory tests. Blood gas, order of draw and draw timing rows are under All.</p>';
      const vals = L.filter((x) => x.kind === 'v'); const gnames = [];
      vals.forEach((x) => { if (gnames.indexOf(x.g) < 0) gnames.push(x.g); });
      const groups = gnames.map((g) => ['v', g]).concat([['a', ''], ['o', ''], ['w', '']]);
      groups.forEach(([k, t]) => {
        const items = L.filter((x) => x.kind === k && (k !== 'v' || x.g === t)); if (!items.length) return;
        let head = esc(t);
        if (!t) { const ci = BYID[k === 'a' ? LK.abg25 : LK.lab51]; const sid = lkSubOf(items[0].id, ci); const sb = sid ? lkSub(sid) : ''; const m = sb.match(/^(\S+) (.*)$/); head = m ? '<span class="h3num">' + esc(m[1]) + '</span>' + esc(m[2]) : esc(sb); }
        h += '<h3 class="lkh">' + head + '</h3>' + (k === 'a' && LK.abgnote ? '<p class="lknote">' + esc(LK.abgnote) + '</p>' : '') + '<ul class="lkul">';
        items.forEach((x, n) => {
          if (k === 'a') h += row(x.id, nm(x.t) + kv('Typical adult range', x.n), '', n);
          else if (k === 'v') h += row(x.id, nm(x.t) + kv('Usual adult range', x.n) + kv('Action threshold', x.c) + kv('Report', x.r || '') + ((x.s || []).length ? '<span class="lktags">' + x.s.map((t) => '<span>' + esc(t) + '</span>').join('') + '</span>' : ''), '', n);
          else if (k === 'o') h += row(x.id, nm(x.k + '. ' + x.t) + kv('Additive', x.a) + kv('Tests', x.x), '', n);
          else h += row(x.id, nm(x.t) + kv('When to draw', x.w), '', n);
        });
        h += '</ul>';
      });
    } else {
      h += '<p class="lknote">' + esc(LK.glnote) + '</p>';
      const ltr = (t) => { const c = String(t).trim().charAt(0).toUpperCase(); return /[A-Z]/.test(c) ? c : '#'; };
      const cnt = {}; L.forEach((x) => { const c = ltr(x.t); cnt[c] = (cnt[c] || 0) + 1; });
      let ch = null, ci = -1;
      L.forEach((x) => {
        const c = ltr(x.t);
        if (c !== ch) { if (ch !== null) h += '</ul>'; ch = c; ci++; h += '<h3 class="lkh lkab c' + (ci % 5) + '"><span class="lkltr">' + esc(c) + '</span>' + cnt[c] + (cnt[c] === 1 ? ' term' : ' terms') + '</h3><ul class="lkul lkgl c' + (ci % 5) + '">'; }
        h += row(x.id, nm(x.t) + '<span class="lkdef">' + lkXr(esc(x.d)) + '</span>', '', ci);
      });
      if (ch !== null) h += '</ul>';
    }
    if (!L.length) {
      const other = LKTABS.filter(([k]) => k !== lk.tab && lkList(k, w).length).map(([k, t]) => '<button class="qlink" type="button" data-tab="' + k + '">' + t + '</button>');
      if (lk.tab === 'labs' && lk.spec !== 'all') h += '<p class="lkempty">No ' + esc(lk.spec) + ' laboratory value matches &ldquo;' + esc(lk.q) + '&rdquo;. <button class="qlink" type="button" data-spec="all">Show all specialties</button></p>';
      else h += '<p class="lkempty">Nothing here matches &ldquo;' + esc(lk.q) + '&rdquo;.' + (other.length ? ' Try ' + other.join(' or ') + '.' : ' Try the full search for every page of the book.') + '</p>';
    }
    const box = $('#lklist', page); box.innerHTML = h;
    box.querySelectorAll('.lkempty button[data-tab]').forEach((b) => b.addEventListener('click', () => { lk.tab = b.dataset.tab; drawLookup(); }));
    box.querySelectorAll('.lkempty button[data-spec]').forEach((b) => b.addEventListener('click', () => { lk.spec = 'all'; drawLookup(); }));
  }
  // ---------- tap-through scores (#/tools): GCS, RASS, CAM-ICU; answers stay on this screen and are never saved ----------
  // RASS terms and descriptions are the book's 13.2 table; the steps follow the original RASS procedure (Sessler 2002);
  // the CAM-ICU path is the book's Figure 13-1 and the CAM-ICU training manual (2016).
  const RASS = { '4': ['Combative', 'Overtly combative, violent, immediate danger to staff'], '3': ['Very agitated', 'Pulls at tubes or catheters; aggressive'],
    '2': ['Agitated', 'Frequent non-purposeful movement; ventilator dyssynchrony'], '1': ['Restless', 'Anxious, movements not aggressive'], '0': ['Alert and calm', ''],
    '-1': ['Drowsy', 'Not fully alert; sustained (>10 sec) awakening with eye contact to voice'], '-2': ['Light sedation', 'Briefly (<10 sec) awakens with eye contact to voice'],
    '-3': ['Moderate sedation', 'Movement or eye opening to voice, but no eye contact'], '-4': ['Deep sedation', 'No response to voice; movement or eye opening to physical stimulation'],
    '-5': ['Unarousable', 'No response to voice or physical stimulation'] };
  const sgn = (v) => (+v > 0 ? '+' : +v < 0 ? '−' : '') + Math.abs(+v);
  function stepHtml(n, q, help, opts, chosen, gid, tag) {
    return '<div class="sstep" data-step="' + n + '"' + (gid ? ' role="group" aria-labelledby="' + gid + '"' : '') + '><p class="sq"' + (gid ? ' id="' + gid + '"' : '') + '><span class="sn">' + (tag == null ? n : tag) + '</span>' + q + '</p>' + (help ? '<p class="shelp">' + help + '</p>' : '') +
      '<div class="sopts">' + opts.map(([v, t]) => '<button type="button" data-v="' + esc(v) + '" aria-pressed="' + (chosen === v) + '">' + t + '</button>').join('') + '</div></div>';
  }
  function initScores(root) {
    if (!root || !$('#calc-gcs', root)) return;
    // GCS
    const g = { E: null, V: null, M: null };
    const gOut = $('#oGcs', root), gTab = $('#gcsTable', root);
    function gcs() {
      $$('.sgrp[data-gcs]', root).forEach((grp) => $$('button', grp).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.v === g[grp.dataset.gcs]))));
      $$('tr[data-b]', gTab).forEach((r) => r.classList.remove('on'));
      if (!g.E || !g.V || !g.M) { gOut.className = 'cout'; gOut.innerHTML = 'Tap an answer in each row.' + (g.E || g.V || g.M ? ' <span>So far: ' + ['E', 'V', 'M'].map((k) => g[k] ? k + g[k] : k + '?').join(' ') + '</span>' : ''); return; }
      const parts = 'E' + g.E + ' V' + (g.V === 'T' ? 'NT' : g.V) + ' M' + g.M;
      if (g.V === 'T') { gOut.className = 'cout'; gOut.innerHTML = '<b>' + parts + '</b><span>The verbal response could not be tested, so no total is given. Report the parts.</span>'; return; }
      const t = +g.E + +g.V + +g.M, band = t >= 13 ? 'mild' : t >= 9 ? 'mod' : 'sev';
      const r = $('tr[data-b="' + band + '"]', gTab); if (r) r.classList.add('on');
      gOut.className = 'cout'; gOut.innerHTML = '<b>GCS ' + t + '</b> (' + parts + ')<span>' + { mild: 'Mild', mod: 'Moderate', sev: 'Severe' }[band] + ' range after brain injury (13 to 15 mild, 9 to 12 moderate, 3 to 8 severe).</span>';
    }
    $$('.sgrp[data-gcs]', root).forEach((grp) => grp.addEventListener('click', (e) => { const b = e.target.closest('button[data-v]'); if (!b) return; g[grp.dataset.gcs] = b.dataset.v; gcs(); }));
    // RASS
    const ra = { s1: null, s2: null, s3: null, score: null };
    const rBox = $('#rassSteps', root), rOut = $('#oRass', root), rCam = $('#rassToCam', root);
    function rass() {
      let h = stepHtml(1, 'Observe the patient. Is the patient alert and calm?', '', [['0', 'Yes, alert and calm'], ['agit', 'No: restless or agitated'], ['down', 'No: not alert']], ra.s1);
      ra.score = null;
      if (ra.s1 === '0') ra.score = '0';
      else if (ra.s1 === 'agit') {
        h += stepHtml(2, 'Which describes the behavior best?', '', ['1', '2', '3', '4'].map((v) => [v, '<b>+' + v + ' ' + RASS[v][0] + '</b><small>' + RASS[v][1] + '</small>']), ra.s2);
        if (ra.s2) ra.score = ra.s2;
      } else if (ra.s1 === 'down') {
        h += stepHtml(2, 'In a loud voice, say the patient&rsquo;s name and ask them to open their eyes and look at you. Repeat once if needed.', '',
          [['-1', 'Eye opening and eye contact for more than 10 seconds'], ['-2', 'Eye contact, but less than 10 seconds'], ['-3', 'Movement to voice, but no eye contact'], ['none', 'No response to voice']], ra.s2);
        if (ra.s2 && ra.s2 !== 'none') ra.score = ra.s2;
        if (ra.s2 === 'none') {
          h += stepHtml(3, 'Shake the shoulder. If there is still no response, rub the sternum.', '', [['-4', 'Any movement to physical stimulation'], ['-5', 'No response to voice or physical stimulation']], ra.s3);
          if (ra.s3) ra.score = ra.s3;
        }
      }
      rBox.innerHTML = h;
      if (ra.score == null) { rOut.className = 'cout'; rOut.innerHTML = ra.s1 ? 'Answer the next step.' : 'Start with step 1.'; rCam.hidden = true; return; }
      const d = RASS[ra.score];
      rOut.className = 'cout'; rOut.innerHTML = '<b>RASS ' + sgn(ra.score) + ', ' + d[0] + '</b>' + (d[1] ? '<span>' + d[1] + '</span>' : '') +
        (+ra.score <= -4 ? '<span>CAM-ICU cannot be done at this level. Recheck later.</span>' : '');
      rCam.hidden = false;
      setTimeout(() => { const st = rOut.getBoundingClientRect(); if (st.bottom > innerHeight) rOut.scrollIntoView({ block: 'nearest' }); }, 0);
    }
    rBox.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-v]'); if (!b) return;
      const n = +b.closest('.sstep').dataset.step;
      if (n === 1) { ra.s1 = b.dataset.v; ra.s2 = ra.s3 = null; } else if (n === 2) { ra.s2 = b.dataset.v; ra.s3 = null; } else ra.s3 = b.dataset.v;
      rass();
    });
    // CAM-ICU
    const ca = { rass: null, f1: null, f2: null, f4: null };
    const cBox = $('#camSteps', root), cOut = $('#oCam', root);
    function cam() {
      const rv = ['4', '3', '2', '1', '0', '-1', '-2', '-3', '-4', '-5'];
      let h = stepHtml('R', 'What is the current RASS?', '', rv.map((v) => [v, sgn(v)]), ca.rass), res = null, why = '';
      if (ca.rass != null) {
        if (+ca.rass <= -4) { res = 'uta'; }
        else {
          h += stepHtml(1, 'Feature 1: Is there an acute change from the baseline mental status, or has the mental status (including the RASS) fluctuated in the past 24 hours?', '', [['y', 'Yes to either'], ['n', 'No to both']], ca.f1);
          if (ca.f1 === 'n') { res = 'neg'; why = 'Feature 1 is absent.'; }
          else if (ca.f1 === 'y') {
            h += stepHtml(2, 'Feature 2, inattention: how many errors on the letters test?', 'Say: &ldquo;I am going to read you a series of 10 letters. Whenever you hear the letter &lsquo;A,&rsquo; indicate by squeezing my hand.&rdquo; Read S A V E A H A A R T, one letter every 3 seconds. An error is no squeeze on an A, or a squeeze on any other letter.',
              [['0', '0'], ['1', '1'], ['2', '2'], ['3', '3 or more']], ca.f2);
            if (ca.f2 != null && +ca.f2 <= 2) { res = 'neg'; why = 'Feature 2 is absent (2 or fewer errors).'; }
            else if (ca.f2 != null) {
              if (ca.rass !== '0') { res = 'pos'; why = 'Features 1 and 2 are present, and Feature 3 is present: the RASS is ' + sgn(ca.rass) + ', not 0.'; }
              else {
                h += stepHtml(3, 'Feature 3 is absent (RASS 0). Feature 4, disorganized thinking: how many errors on the questions and the command together?', 'Ask: Will a stone float on water? Are there fish in the sea? Does one pound weigh more than two pounds? Can you use a hammer to pound a nail? Then the command: hold up 2 fingers and say &ldquo;Hold up this many fingers,&rdquo; then &ldquo;Now do the same thing with the other hand.&rdquo;',
                  [['0', '0'], ['1', '1'], ['2', '2 or more']], ca.f4);
                if (ca.f4 != null) { if (+ca.f4 > 1) { res = 'pos'; why = 'Features 1, 2 and 4 are present (more than 1 error).'; } else { res = 'neg'; why = 'Feature 3 and Feature 4 are both absent.'; } }
              }
            }
          }
        }
      }
      cBox.innerHTML = h;
      if (!res) { cOut.className = 'cout'; cOut.innerHTML = ca.rass == null ? 'Start with the current RASS.' : 'Answer the next step.'; return; }
      cOut.className = 'cout ' + (res === 'pos' ? 'warn' : '');
      cOut.innerHTML = res === 'uta' ? '<b>Unable to assess</b><span>RASS ' + sgn(ca.rass) + ': stop, document it, and recheck when the RASS is −3 or lighter.</span>'
        : res === 'pos' ? '<b>CAM-ICU positive: delirium present</b><span>' + why + '</span><span>Report it; the team looks for the cause (13.4).</span>'
        : '<b>CAM-ICU negative: no delirium now</b><span>' + why + '</span><span>Rescreen per policy and with any change.</span>';
      setTimeout(() => { const st = cOut.getBoundingClientRect(); if (st.bottom > innerHeight) cOut.scrollIntoView({ block: 'nearest' }); }, 0);
    }
    cBox.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-v]'); if (!b) return;
      const n = b.closest('.sstep').dataset.step;
      if (n === 'R') { ca.rass = b.dataset.v; ca.f1 = ca.f2 = ca.f4 = null; } else if (n === '1') { ca.f1 = b.dataset.v; ca.f2 = ca.f4 = null; } else if (n === '2') { ca.f2 = b.dataset.v; ca.f4 = null; } else ca.f4 = b.dataset.v;
      cam();
    });
    // CIWA-Ar (build H2; N5): items and prompts as in 30.1, anchors at every score where the published form has them (Sullivan 1989 form); bands are ASAM 2020
    const CIWA = [
      ['Nausea and vomiting', '&ldquo;Do you feel sick to your stomach? Have you vomited?&rdquo; Observe.', 7, [['0', 'none'], ['1', 'mild nausea, no vomiting'], ['4', 'intermittent nausea with dry heaves'], ['7', 'constant nausea, frequent dry heaves and vomiting']]],
      ['Tremor', 'Arms extended, fingers spread.', 7, [['0', 'no tremor'], ['1', 'not visible, but can be felt fingertip to fingertip'], ['4', 'moderate, with arms extended'], ['7', 'severe, even with arms not extended']]],
      ['Paroxysmal sweats', 'Observe.', 7, [['0', 'no sweat visible'], ['1', 'barely perceptible, palms moist'], ['4', 'beads of sweat obvious on the forehead'], ['7', 'drenching sweats']]],
      ['Anxiety', '&ldquo;Do you feel nervous?&rdquo; Observe.', 7, [['0', 'no anxiety, at ease'], ['1', 'mildly anxious'], ['4', 'moderately anxious or guarded, so anxiety is inferred'], ['7', 'equal to an acute panic state, as in severe delirium or acute psychosis']]],
      ['Agitation', 'Observe.', 7, [['0', 'normal activity'], ['1', 'somewhat more than normal'], ['4', 'moderately fidgety and restless'], ['7', 'paces back and forth during most of the interview, or constantly thrashes about']]],
      ['Tactile disturbances', '&ldquo;Any itching, pins and needles, burning, numbness, or bugs crawling on or under your skin?&rdquo;', 7, [['0', 'none'], ['1', 'very mild itching, pins and needles, burning or numbness'], ['2', 'mild itching, pins and needles, burning or numbness'], ['3', 'moderate itching, pins and needles, burning or numbness'], ['4', 'moderately severe hallucinations'], ['5', 'severe hallucinations'], ['6', 'extremely severe hallucinations'], ['7', 'continuous hallucinations']]],
      ['Auditory disturbances', '&ldquo;Are you more aware of sounds around you? Are they harsh? Do they frighten you? Are you hearing anything that is disturbing to you? Are you hearing things you know are not there?&rdquo;', 7, [['0', 'not present'], ['1', 'very mild harshness or ability to frighten'], ['2', 'mild harshness or ability to frighten'], ['3', 'moderate harshness or ability to frighten'], ['4', 'moderately severe hallucinations'], ['5', 'severe hallucinations'], ['6', 'extremely severe hallucinations'], ['7', 'continuous hallucinations']]],
      ['Visual disturbances', '&ldquo;Does the light seem too bright, or a different color? Does it hurt your eyes? Are you seeing anything that is disturbing to you? Seeing things you know aren&rsquo;t there?&rdquo;', 7, [['0', 'not present'], ['1', 'very mild sensitivity'], ['2', 'mild sensitivity'], ['3', 'moderate sensitivity'], ['4', 'moderately severe hallucinations'], ['5', 'severe hallucinations'], ['6', 'extremely severe hallucinations'], ['7', 'continuous hallucinations']]],
      ['Headache, fullness in head', '&ldquo;Does your head feel different? Like a band around it?&rdquo; Don&rsquo;t score dizziness or lightheadedness.', 7, [['0', 'not present'], ['1', 'very mild'], ['2', 'mild'], ['3', 'moderate'], ['4', 'moderately severe'], ['5', 'severe'], ['6', 'very severe'], ['7', 'extremely severe']]],
      ['Orientation, clouding of sensorium (0 to 4)', '&ldquo;What day is this? Where are you? Who am I?&rdquo;', 4, [['0', 'oriented, can do serial additions'], ['1', 'can&rsquo;t do serial additions or is uncertain about the date'], ['2', 'date off by no more than 2 calendar days'], ['3', 'date off by more than 2 days'], ['4', 'disoriented to place or person']]]
    ];
    const cw = CIWA.map(() => null);
    const wBox = $('#ciwaItems', root), wOut = $('#oCiwa', root), wTab = $('#ciwaTable', root);
    function ciwa() {
      if (!wBox) return;
      wBox.innerHTML = CIWA.map(([name, ask, max, anc], i) => {
        const opts = []; for (let v = 0; v <= max; v++) opts.push([String(v), String(v)]);
        return stepHtml(i + 1, name, ask + '<br>' + anc.map(([v, t]) => '<b>' + v + '</b> ' + t).join(' &middot; '), opts, cw[i], 'ciwaq' + (i + 1));
      }).join('');
      $$('tr[data-b]', wTab).forEach((r) => r.classList.remove('on'));
      const done = cw.filter((v) => v != null).length, sum = cw.reduce((a, v) => a + (v == null ? 0 : +v), 0);
      if (done < CIWA.length) { wOut.className = 'cout'; wOut.innerHTML = done ? 'Scored ' + done + ' of 10 items. <span>Still to score: item' + (CIWA.length - done > 1 ? 's ' : ' ') + cw.map((v, k) => v == null ? k + 1 : 0).filter(Boolean).join(', ') + '.</span><span>Running total ' + sum + '; the total and its band show when all ten are scored.</span>' : 'Score all ten items.'; return; }
      const band = sum >= 19 ? 'sev' : sum >= 10 ? 'mod' : 'mild';
      const r = $('tr[data-b="' + band + '"]', wTab); if (r) r.classList.add('on');
      wOut.className = 'cout' + (band === 'sev' ? ' warn' : '');
      wOut.innerHTML = '<b>CIWA-Ar ' + sum + ' of 67</b><span>' + { mild: 'Mild (under 10)', mod: 'Moderate (10 to 18)', sev: 'Severe (19 or more); with a seizure or signs of delirium it is complicated' }[band] + ', by the ASAM 2020 bands.</span><span>Your order set sets what happens next.</span>';
      setTimeout(() => { const st = wOut.getBoundingClientRect(); if (st.bottom > innerHeight) wOut.scrollIntoView({ block: 'nearest' }); }, 0);
    }
    if (wBox) wBox.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-v]'); if (!b) return;
      const i = +b.closest('.sstep').dataset.step - 1;
      cw[i] = b.dataset.v; ciwa();
    });
    // SOFA (build N5): original SOFA as reprinted in Sepsis-3 Table 1 (tref-21) and SOFA-2 (Ranzani 2025, tref-22). Bands are tapped; nothing is saved.
    const SOFA = {
      1: [
        ['resp', 'Respiration: Pa<span class="smcp">o</span><sub>2</sub>/F<span class="smcp">io</span><sub>2</sub> (mm Hg)', 'Rows 3 and 4 need respiratory support.', ['&ge;400', '&lt;400', '&lt;300', '&lt;200 with respiratory support', '&lt;100 with respiratory support']],
        ['coag', 'Coagulation: platelets (&times;10<sup>3</sup>/&micro;L)', '', ['&ge;150', '&lt;150', '&lt;100', '&lt;50', '&lt;20']],
        ['liver', 'Liver: bilirubin (mg/dL)', '', ['&lt;1.2', '1.2 to 1.9', '2.0 to 5.9', '6.0 to 11.9', '&gt;12.0']],
        ['cv', 'Cardiovascular', 'Doses in micrograms per kilogram per minute, given for at least 1 hour.', ['MAP &ge;70 mm Hg', 'MAP &lt;70 mm Hg', 'Dopamine &lt;5, or dobutamine (any dose)', 'Dopamine 5.1 to 15, or epinephrine &le;0.1, or norepinephrine &le;0.1', 'Dopamine &gt;15, or epinephrine &gt;0.1, or norepinephrine &gt;0.1']],
        ['cns', 'Central nervous system: GCS', '', ['15', '13 to 14', '10 to 12', '6 to 9', '&lt;6']],
        ['renal', 'Renal: creatinine (mg/dL) or urine output', 'Either one meets a row; tap the highest row met.', ['&lt;1.2', '1.2 to 1.9', '2.0 to 3.4', '3.5 to 4.9, or urine output &lt;500 mL/day', '&gt;5.0, or urine output &lt;200 mL/day']]
      ],
      2: [
        ['cns', 'Brain: GCS', 'Sedated: the last GCS before sedation. Brackets: best motor response when the GCS cannot be assessed.', ['GCS 15', 'GCS 13 to 14 (or localizing to pain), or drugs to treat delirium', 'GCS 9 to 12 (or withdrawal to pain)', 'GCS 6 to 8 (or flexion to pain)', 'GCS 3 to 5 (or extension to pain, no response to pain, or generalized myoclonus)']],
        ['resp', 'Respiratory: Pa<span class="smcp">o</span><sub>2</sub>:F<span class="smcp">io</span><sub>2</sub> (mm Hg)', 'S/F in brackets: Sp<span class="smcp">o</span><sub>2</sub>:F<span class="smcp">io</span><sub>2</sub>, only when there is no Pa<span class="smcp">o</span><sub>2</sub> and the Sp<span class="smcp">o</span><sub>2</sub> is under 98%.', ['&gt;300 (S/F &gt;300)', '&le;300 (S/F &le;300)', '&le;225 (S/F &le;250)', '&le;150 (S/F &le;200) with advanced ventilatory support', '&le;75 (S/F &le;120) with advanced ventilatory support, or ECMO for respiratory failure']],
        ['cv', 'Cardiovascular', 'Dose = norepinephrine plus epinephrine in micrograms per kilogram per minute. Another agent = any other vasopressor or inotrope.', ['MAP &ge;70 mm Hg, no vasopressor or inotrope', 'MAP &lt;70 mm Hg, no vasopressor or inotrope', 'Low dose (&le;0.2), or any dose of another agent alone, or dopamine alone &le;20', 'Medium dose (&gt;0.2 to 0.4), or low dose plus another agent, or dopamine alone &gt;20 to 40', 'High dose (&gt;0.4), or medium dose plus another agent, or mechanical circulatory support, or dopamine alone &gt;40']],
        ['liver', 'Liver: total bilirubin (mg/dL)', '', ['&le;1.20', '&gt;1.20 to 3.0', '&gt;3.0 to 6.0', '&gt;6.0 to 12.0', '&gt;12.0']],
        ['renal', 'Kidney: creatinine (mg/dL) or urine output (mL/kg/h)', 'Either one meets a row; tap the highest row met.', ['Creatinine &le;1.20', 'Creatinine &le;2.0, or urine &lt;0.5 for 6 to 12 h', 'Creatinine &le;3.50, or urine &lt;0.5 for 12 h or more', 'Creatinine &gt;3.50, or urine &lt;0.3 for 24 h or more, or anuria for 12 h or more', 'Receiving renal replacement therapy (including chronic) or meets its criteria']],
        ['coag', 'Hemostasis: platelets (&times;10<sup>3</sup>/&micro;L)', '', ['&gt;150', '&le;150', '&le;100', '&le;80', '&le;50']]
      ]
    };
    const SOFA_SHORT = { resp: 'Respiratory', coag: 'Coagulation', liver: 'Liver', cv: 'Cardiovascular', cns: 'Brain', renal: 'Kidney' };
    const so = { ver: '1', 1: {}, 2: {} };
    const sBox = $('#sofaItems', root), sOut = $('#oSofa', root), sBase = $('#sofaBase', root);
    function sofa() {
      if (!sBox) return;
      const rows = SOFA[so.ver], st = so[so.ver], v2 = so.ver === '2';
      $$('#sofaVer button', root).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.ver === so.ver)));
      $$('.sofavn, .sofan', root).forEach((el) => { el.hidden = el.dataset.ver !== so.ver; });
      sBox.innerHTML = rows.map(([k, name, help, bands], i) => stepHtml(k, name, help, bands.map((t, p) => [String(p), '<b>' + p + '</b> ' + t]), st[k], 'sofaq-' + k, i + 1)).join('');
      const done = rows.filter((r) => st[r[0]] != null), sum = done.reduce((a, r) => a + +st[r[0]], 0);
      sOut.className = 'cout';
      if (done.length < rows.length) {
        sOut.innerHTML = done.length ? 'Scored ' + done.length + ' of 6 systems. <span>Still to score: ' + rows.filter((r) => st[r[0]] == null).map((r) => SOFA_SHORT[r[0]]).join(', ') + '.</span><span>Running total ' + sum + '; the total shows when all six are scored.</span>' : 'Tap a band for each of the six systems.';
        return;
      }
      let h = '<b>' + (v2 ? 'SOFA-2 ' : 'SOFA ') + sum + ' of 24</b><span>' + rows.map((r) => SOFA_SHORT[r[0]] + ' ' + st[r[0]]).join(' &middot; ') + '</span>';
      const bv = sBase && sBase.value.trim() !== '' ? Number(sBase.value) : null;
      if (bv != null && Number.isInteger(bv) && bv >= 0 && bv <= 24) {
        const d = sum - bv;
        h += '<span>Change from the baseline of ' + bv + ': ' + (d > 0 ? '+' : '') + d + '.</span>';
        h += d >= 2 ? '<span>A rise of 2 or more. In Sepsis-3, an acute rise of 2 or more caused by infection marks sepsis-related organ dysfunction' + (v2 ? ' (Sepsis-3 was defined with the original SOFA)' : '') + '; the diagnosis is the provider&rsquo;s.</span>'
          : '<span>A rise under 2. Rescore with any change.</span>';
      } else if (bv != null) h += '<span>The baseline must be a whole number from 0 to 24.</span>';
      h += '<span>Report the total with its parts. Your protocol sets what happens next.</span>';
      sOut.innerHTML = h;
      setTimeout(() => { const r = sOut.getBoundingClientRect(); if (r.bottom > innerHeight) sOut.scrollIntoView({ block: 'nearest' }); }, 0);
    }
    if (sBox) {
      sBox.addEventListener('click', (e) => { const b = e.target.closest('button[data-v]'); if (!b) return; so[so.ver][b.closest('.sstep').dataset.step] = b.dataset.v; sofa(); });
      $('#sofaVer', root).addEventListener('click', (e) => { const b = e.target.closest('button[data-ver]'); if (!b || b.dataset.ver === so.ver) return; so.ver = b.dataset.ver; sofa(); });
      if (sBase) sBase.addEventListener('input', sofa);
    }
    rCam.addEventListener('click', () => { if (ra.score == null) return; ca.rass = ra.score; ca.f1 = ca.f2 = ca.f4 = null; cam(); $('#calc-cam', root).scrollIntoView({ block: 'start' }); });
    root.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-reset]'); if (!b) return;
      const k = b.dataset.reset;
      if (k === 'gcs') { g.E = g.V = g.M = null; gcs(); }
      if (k === 'rass') { ra.s1 = ra.s2 = ra.s3 = null; rass(); }
      if (k === 'cam') { ca.rass = ca.f1 = ca.f2 = ca.f4 = null; cam(); }
      if (k === 'ciwa') { cw.fill(null); ciwa(); }
      if (k === 'sofa') { so[1] = {}; so[2] = {}; if (sBase) sBase.value = ''; sofa(); }
    });
    gcs(); rass(); cam(); ciwa(); sofa();
  }
  // ---------- bedside calculators (#/tools); inputs stay on the screen and are never saved ----------
  function renderTools() {
    cur = -1;
    page.innerHTML = '<div id="content" class="terms about tools">' + document.getElementById('tools').innerHTML + '</div>' +
      '<div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    $('#bartitle').textContent = 'Calculators'; document.title = 'Bedside calculators | Bedside Ref';
    markToc(-1); $('#prog i').style.width = '0'; window.scrollTo(0, 0);
    initCalcs($('#content', page));
    initScores($('#content', page));
  }
  function initCalcs(root) {
    const v = (id) => { const x = $('#' + id, root); if (!x || x.value.trim() === '') return null; const n = parseFloat(x.value.replace(',', '.')); return isFinite(n) ? n : NaN; };
    const put = (id, h, warn) => { const o = $('#' + id, root); o.innerHTML = h; o.classList.toggle('warn', !!warn); };
    const r1 = (n) => (Math.round(n * 10) / 10).toString();
    const ok = (n, lo, hi) => n != null && !isNaN(n) && n >= lo && n <= hi;
    function map() {
      const s = v('cMapS'), d = v('cMapD');
      if (s == null || d == null) return put('oMap', 'Enter both pressures.');
      if (!ok(s, 30, 300) || !ok(d, 10, 250)) return put('oMap', 'Check the numbers: systolic 30 to 300, diastolic 10 to 250 mm Hg.', 1);
      if (d >= s) return put('oMap', 'The diastolic should be lower than the systolic.', 1);
      put('oMap', '<b>MAP ' + Math.round((s + 2 * d) / 3) + ' mm Hg</b><span>(' + s + ' + 2 &times; ' + d + ') &divide; 3 = ' + r1((s + 2 * d) / 3) + '</span>');
    }
    function pf() {
      const p = v('cPfP'); let f = v('cPfF'); const sp = v('cPfS');
      $$('#pfTable tr[data-b]', root).forEach((t) => t.classList.remove('on'));
      if (p == null || f == null) return put('oPf', 'Enter the Pa<span class="smcp">o</span><sub>2</sub> and F<span class="smcp">io</span><sub>2</sub>.');
      if (ok(f, 21, 100)) f = f / 100;
      if (!ok(f, 0.21, 1)) return put('oPf', 'F<span class="smcp">io</span><sub>2</sub> should be 21 to 100%, or 0.21 to 1.0.', 1);
      if (!ok(p, 20, 700)) return put('oPf', 'Check the Pa<span class="smcp">o</span><sub>2</sub>: 20 to 700 mm Hg.', 1);
      const r = p / f, b = r <= 100 ? 'sev' : r <= 200 ? 'mod' : r <= 300 ? 'mild' : '';
      let h = '<b>P/F ' + Math.round(r) + '</b><span>' + p + ' &divide; ' + f.toFixed(2) + ' = ' + r1(r) + '</span>';
      h += '<span>' + (b ? 'In the Berlin <b>' + { mild: 'mild', mod: 'moderate', sev: 'severe' }[b] + '</b> range, if the other ARDS criteria are met (table below).' : 'Above 300: above the ARDS oxygenation range.') + '</span>';
      if (b) { const t = $('#pfTable tr[data-b="' + b + '"]', root); if (t) t.classList.add('on'); }
      if (sp != null) {
        if (!ok(sp, 50, 100)) h += '<span>Check the Sp<span class="smcp">o</span><sub>2</sub>: 50 to 100%.</span>';
        else if (sp > 97) h += '<span>S/F is not used when the Sp<span class="smcp">o</span><sub>2</sub> is above 97%.</span>';
        else { const sf = sp / f; h += '<span>S/F ' + Math.round(sf) + ' (' + sp + ' &divide; ' + f.toFixed(2) + '): ' + (sf <= 315 ? 'at or below 315, the 2024 global definition&rsquo;s cutoff.' : 'above 315, the 2024 global definition&rsquo;s cutoff.') + '</span>'; }
      }
      put('oPf', h);
    }
    function ag() {
      const n = v('cAgN'), c = v('cAgC'), b = v('cAgB'), a = v('cAgA');
      if (n == null || c == null || b == null) return put('oAg', 'Enter sodium, chloride, and bicarbonate.');
      if (!ok(n, 100, 190) || !ok(c, 60, 150) || !ok(b, 1, 60)) return put('oAg', 'Check the numbers: sodium 100 to 190, chloride 60 to 150, bicarbonate 1 to 60 mEq/L.', 1);
      const g = n - (c + b);
      let h = '<b>Anion gap ' + r1(g) + ' mEq/L</b><span>' + n + ' &minus; (' + c + ' + ' + b + ') = ' + r1(g) + '</span>';
      if (a != null) {
        if (ok(a, 10, 60)) h += '<span>That albumin looks like g/L. Divide by 10 for g/dL.</span>';
        else if (!ok(a, 0.5, 6)) h += '<span>Check the albumin: 0.5 to 6 g/dL.</span>';
        else if (a < 4) { const cg = g + 2.5 * (4 - a); h += '<span><b>Corrected for albumin: ' + r1(cg) + ' mEq/L</b> (' + r1(g) + ' + 2.5 &times; (4 &minus; ' + a + '))</span>'; }
        else h += '<span>Albumin 4 g/dL or more: no correction.</span>';
      }
      h += '<span>Compare with your laboratory&rsquo;s reference range.</span>';
      put('oAg', h);
    }
    let sex = null, unit = 'cm';
    function ibw() {
      const ht = v('cIbwH');
      if (!sex || ht == null) return put('oIbw', 'Choose the sex and enter the height.');
      const cm = unit === 'in' ? ht * 2.54 : ht;
      if (!ok(cm, 120, 230)) return put('oIbw', 'Check the height: 120 to 230 cm (47 to 90 inches).', 1);
      const w = (sex === 'm' ? 50 : 45.5) + 0.91 * (cm - 152.4);
      const vt = (k) => Math.round(w * k);
      put('oIbw', '<b>Predicted body weight ' + r1(w) + ' kg</b><span>' + (sex === 'm' ? '50' : '45.5') + ' + 0.91 &times; (' + r1(cm) + ' &minus; 152.4)' + (unit === 'in' ? '; ' + ht + ' in = ' + r1(cm) + ' cm' : '') + '</span>' +
        '<span class="vt">Tidal volume: <b>4 mL/kg = ' + vt(4) + ' mL</b> &middot; <b>6 mL/kg = ' + vt(6) + ' mL</b> &middot; <b>8 mL/kg = ' + vt(8) + ' mL</b></span>');
    }

    // build G3: corrected calcium, drip rate, CPP, burn fluid starting rate
    const fmt = (n, d) => { const k = Math.pow(10, d == null ? 1 : d); return (Math.round(n * k) / k).toLocaleString('en-US', { maximumFractionDigits: d == null ? 1 : d }); };
    function ca() {
      const t = v('cCaT'), a = v('cCaA');
      if (t == null || a == null) return put('oCa', 'Enter the total calcium and the albumin.');
      if (ok(t, 0.5, 4.5)) return put('oCa', 'That calcium looks like mmol/L. This calculator uses mg/dL (mmol/L &times; 4.008 = mg/dL).', 1);
      if (ok(a, 10, 60)) return put('oCa', 'That albumin looks like g/L. Divide by 10 for g/dL.', 1);
      if (!ok(t, 4, 20)) return put('oCa', 'Check the calcium: 4 to 20 mg/dL.', 1);
      if (!ok(a, 0.5, 6)) return put('oCa', 'Check the albumin: 0.5 to 6 g/dL.', 1);
      const cc = a < 4 ? t + 0.8 * (4 - a) : t;
      put('oCa', '<b>Corrected calcium ' + fmt(cc) + ' mg/dL</b><span>' + (a < 4 ? t + ' + 0.8 &times; (4 &minus; ' + a + ') = ' + fmt(cc, 2) : 'Albumin 4 g/dL or more: no correction.') + '</span><span>An estimate only. In the ICU, check an ionized calcium.</span>');
    }
    let drFind = 'rate', drUnit = 'mkm';
    const DRU = { mkm: 'mcg/kg/min', mm: 'mcg/min', mgh: 'mg/h', uh: 'units/h' };
    function drSync() {
      $('#cDrAmtU', root).textContent = drUnit === 'uh' ? 'units' : 'mg';
      $('#cDrWtL', root).hidden = drUnit !== 'mkm';
      $('#cDrInL', root).textContent = drFind === 'rate' ? 'Dose' : 'Rate';
      $('#cDrInU', root).textContent = drFind === 'rate' ? DRU[drUnit] : 'mL/h';
    }
    function drip() {
      drSync();
      const amt = v('cDrAmt'), vol = v('cDrVol'), wt = v('cDrWt'), x = v('cDrIn');
      const need = drFind === 'rate' ? 'the dose' : 'the rate';
      if (amt == null || vol == null || x == null || (drUnit === 'mkm' && wt == null)) return put('oDr', 'Enter the drug amount, the bag volume' + (drUnit === 'mkm' ? ', the weight' : '') + ' and ' + need + '.');
      if (!ok(amt, 0.001, 1000000) || !ok(vol, 1, 5000)) return put('oDr', 'Check the bag: the drug amount above 0 and the volume 1 to 5,000 mL.', 1);
      if (drUnit === 'mkm' && !ok(wt, 1, 400)) return put('oDr', 'Check the weight: 1 to 400 kg.', 1);
      if (!ok(x, 0.0001, 100000)) return put('oDr', 'Check ' + need + ': it should be above 0.', 1);
      const mcgU = drUnit === 'mkm' || drUnit === 'mm';
      const unitAmt = drUnit === 'uh' ? 'units' : 'mg';
      const conc = mcgU ? amt * 1000 / vol : amt / vol;        // mcg/mL, or mg/mL, or units/mL
      const cu = mcgU ? 'mcg/mL' : drUnit === 'uh' ? 'units/mL' : 'mg/mL';
      let h = '<span>Concentration: ' + fmt(amt, 3) + ' ' + unitAmt + (mcgU ? ' = ' + fmt(amt * 1000, 1) + ' mcg' : '') + ' &divide; ' + fmt(vol, 1) + ' mL = <b>' + fmt(conc, 3) + ' ' + cu + '</b></span>';
      let out;
      if (drFind === 'rate') {
        const r = drUnit === 'mkm' ? x * wt * 60 / conc : drUnit === 'mm' ? x * 60 / conc : x / conc;
        const how = drUnit === 'mkm' ? fmt(x, 4) + ' &times; ' + fmt(wt, 1) + ' &times; 60 &divide; ' + fmt(conc, 3) : drUnit === 'mm' ? fmt(x, 4) + ' &times; 60 &divide; ' + fmt(conc, 3) : fmt(x, 4) + ' &divide; ' + fmt(conc, 3);
        out = '<b>Rate ' + fmt(r, 1) + ' mL/h</b>' + h + '<span>' + how + ' = ' + fmt(r, 2) + ' mL/h</span>';
      } else {
        const d = drUnit === 'mkm' ? x * conc / 60 / wt : drUnit === 'mm' ? x * conc / 60 : x * conc;
        const how = drUnit === 'mkm' ? fmt(x, 2) + ' mL/h &times; ' + fmt(conc, 3) + ' &divide; 60 &divide; ' + fmt(wt, 1) : drUnit === 'mm' ? fmt(x, 2) + ' mL/h &times; ' + fmt(conc, 3) + ' &divide; 60' : fmt(x, 2) + ' mL/h &times; ' + fmt(conc, 3);
        out = '<b>Dose ' + fmt(d, 3) + ' ' + DRU[drUnit] + '</b>' + h + '<span>' + how + ' = ' + fmt(d, 4) + ' ' + DRU[drUnit] + '</span>';
      }
      put('oDr', out + '<span>Check it against the pump&rsquo;s drug library and the order.</span>');
    }
    const dseg = (id, fn) => $('#' + id, root) && $('#' + id, root).addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; $$('button', b.parentNode).forEach((y) => y.setAttribute('aria-pressed', String(y === b))); fn(b.dataset.v); drip(); });
    dseg('cDrFind', (y) => { drFind = y; $('#cDrIn', root).value = ''; });
    dseg('cDrUnit', (y) => { drUnit = y; });
    function cpp() {
      const m = v('cCppM'), i = v('cCppI');
      if (m == null || i == null) return put('oCpp', 'Enter the MAP and the ICP.');
      if (!ok(m, 20, 200)) return put('oCpp', 'Check the MAP: 20 to 200 mm Hg.', 1);
      if (!ok(i, -10, 100)) return put('oCpp', 'Check the ICP: &minus;10 to 100 mm Hg.', 1);
      const c = m - i;
      let h = '<b>CPP ' + fmt(c, 0) + ' mm Hg</b><span>' + m + ' &minus; ' + (i < 0 ? '(' + i + ')' : i) + ' = ' + fmt(c, 0) + '</span>';
      h += '<span>' + (c < 60 ? 'Below 60 mm Hg, the ACS practical target.' : c <= 70 ? 'Within 60 to 70 mm Hg, the ACS range.' : c > 90 ? 'Above 90 mm Hg: routinely raising CPP this high is on the SIBICC not-to-use list.' : 'Above 70 mm Hg, the top of the ACS range.') + '</span>';
      if (i >= 22) h += '<span>ICP ' + i + ': at or above 22 mm Hg, the ACS initial treatment threshold.</span>';
      put('oCpp', h + '<span>Your orders set the targets.</span>');
    }
    function burn() {
      const w = v('cBuW'), t = v('cBuT');
      if (w == null || t == null) return put('oBu', 'Enter the weight and the burn size.');
      if (!ok(w, 20, 300)) return put('oBu', 'Check the weight: 20 to 300 kg.', 1);
      if (!ok(t, 1, 100)) return put('oBu', 'Check the burn size: 1 to 100% TBSA.', 1);
      const v24 = 2 * w * t, r8 = v24 / 2 / 8;
      let h = '<b>Starting rate ' + fmt(r8, 0) + ' mL/h</b>';
      h += '<span>24-hour volume: 2 &times; ' + fmt(w, 1) + ' &times; ' + fmt(t, 0) + ' = ' + fmt(v24, 0) + ' mL; half in the first 8 hours: ' + fmt(v24 / 2, 0) + ' mL &divide; 8 = ' + fmt(r8, 1) + ' mL/h</span>';
      if (w >= 40) {
        const t10 = Math.round(t / 10) * 10, extra = w > 80 ? Math.floor((w - 80) / 10) * 100 : 0, r10 = t10 * 10 + extra;
        h += '<span>Rule of 10 check: ' + t10 + ' &times; 10' + (extra ? ' + ' + extra + ' (each full 10 kg above 80)' : '') + ' = ' + r10 + ' mL/h</span>';
      } else h += '<span>The rule of 10 is for adults 40 kg or more.</span>';
      if (t < 20) h += '<span>Under 20% TBSA: outside the group the ABA guideline covers. Ask the team.</span>';
      put('oBu', h + '<span>A starting point only; the order sets the rate.</span>');
    }
    const seg = (id, fn) => $('#' + id, root).addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; $$('button', b.parentNode).forEach((x) => x.setAttribute('aria-pressed', String(x === b))); fn(b.dataset.v); ibw(); });
    seg('cIbwSex', (x) => { sex = x; });
    seg('cIbwUnit', (x) => { unit = x; $('#cIbwU', root).textContent = x === 'in' ? 'inches' : 'cm'; });
    [['cMapS', map], ['cMapD', map], ['cPfP', pf], ['cPfF', pf], ['cPfS', pf], ['cAgN', ag], ['cAgC', ag], ['cAgB', ag], ['cAgA', ag], ['cIbwH', ibw],
     ['cCaT', ca], ['cCaA', ca], ['cDrAmt', drip], ['cDrVol', drip], ['cDrWt', drip], ['cDrIn', drip], ['cCppM', cpp], ['cCppI', cpp], ['cBuW', burn], ['cBuT', burn]]
      .forEach((x) => { const el = $('#' + x[0], root); if (el) el.addEventListener('input', x[1]); });   // ED5: the store build has no drip or burn calculator
    // build CA1 (Dec 8, 2026): corrected sodium, free water deficit, creatinine clearance, QTc, A-a gradient
    let fwF = null, crSex = null;
    function na() {
      const n = v('cNaM'), g = v('cNaG');
      if (n == null || g == null) return put('oNa', 'Enter the sodium and the glucose.');
      if (!ok(n, 100, 190)) return put('oNa', 'Check the sodium: 100 to 190 mEq/L.', 1);
      if (ok(g, 1, 35)) return put('oNa', 'That glucose looks like mmol/L. Multiply by 18 for mg/dL.', 1);
      if (!ok(g, 40, 3000)) return put('oNa', 'Check the glucose: 40 to 3,000 mg/dL.', 1);
      const c = g > 100 ? n + 0.016 * (g - 100) : n;
      put('oNa', '<b>Corrected sodium ' + fmt(c) + ' mEq/L</b><span>' + (g > 100 ? n + ' + 0.016 &times; (' + g + ' &minus; 100) = ' + fmt(c, 2) : 'Glucose 100 mg/dL or less: no correction.') + '</span>');
    }
    function fw() {
      const w = v('cFwW'), n = v('cFwN'), t = v('cFwT');
      if (fwF == null || w == null || n == null || t == null) return put('oFw', 'Choose the factor and enter the weight and sodium.');
      if (!ok(w, 20, 300)) return put('oFw', 'Check the weight: 20 to 300 kg.', 1);
      if (!ok(n, 120, 200)) return put('oFw', 'Check the sodium: 120 to 200 mEq/L.', 1);
      if (!ok(t, 130, 150)) return put('oFw', 'Check the target: 130 to 150 mEq/L.', 1);
      if (n <= t) return put('oFw', 'The sodium is not above the target: no water deficit by this formula.');
      const tbw = fwF * w, d = tbw * (n - t) / t;
      put('oFw', '<b>Water deficit about ' + fmt(d) + ' L</b><span>' + fwF + ' &times; ' + fmt(w, 1) + ' = ' + fmt(tbw) + ' L of body water; ' + fmt(tbw) + ' &times; (' + n + ' &minus; ' + t + ') &divide; ' + t + ' = ' + fmt(d, 2) + ' L</span><span>An estimate. Ongoing losses are extra; correct slowly, as ordered.</span>');
    }
    function crcl() {
      const a = v('cCrA'), w = v('cCrW'), c = v('cCrC');
      if (!crSex || a == null || w == null || c == null) return put('oCr', 'Choose the sex and enter the age, weight, and creatinine.');
      if (!ok(a, 18, 110)) return put('oCr', 'Check the age: 18 to 110 years.', 1);
      if (!ok(w, 30, 300)) return put('oCr', 'Check the weight: 30 to 300 kg.', 1);
      if (ok(c, 20, 1500)) return put('oCr', 'That creatinine looks like &micro;mol/L. Divide by 88.4 for mg/dL.', 1);
      if (!ok(c, 0.2, 20)) return put('oCr', 'Check the creatinine: 0.2 to 20 mg/dL.', 1);
      const f = crSex === 'f' ? 0.85 : 1, r = (140 - a) * w / (72 * c) * f;
      put('oCr', '<b>CrCl about ' + fmt(r, 0) + ' mL/min</b><span>(140 &minus; ' + a + ') &times; ' + fmt(w, 1) + ' &divide; (72 &times; ' + c + ')' + (f < 1 ? ' &times; 0.85' : '') + ' = ' + fmt(r, 1) + '</span><span>Only valid with a stable creatinine. Pharmacy confirms drug doses.</span>');
    }
    function qtc() {
      const q = v('cQtQ'), h = v('cQtH');
      if (q == null || h == null) return put('oQt', 'Enter the QT and the heart rate.');
      if (ok(q, 0.2, 0.8)) return put('oQt', 'That QT looks like seconds. Enter it in ms (0.40 s = 400 ms).', 1);
      if (!ok(q, 200, 800)) return put('oQt', 'Check the QT: 200 to 800 ms.', 1);
      if (!ok(h, 30, 220)) return put('oQt', 'Check the heart rate: 30 to 220 beats/min.', 1);
      const rr = 60 / h, c = q / Math.sqrt(rr);
      let o = '<b>QTc ' + fmt(c, 0) + ' ms</b><span>RR = 60 &divide; ' + h + ' = ' + fmt(rr, 3) + ' s; ' + q + ' &divide; &radic;' + fmt(rr, 3) + ' = ' + fmt(c, 0) + ' ms</span>';
      if (c > 500) o += '<span>Over 500 ms: on a QT-prolonging drug, this is a call to the provider and pharmacist (22.33).</span>';
      if (h > 100 || h < 50) o += '<span>At rates this fast or slow, the Bazett correction is less reliable.</span>';
      put('oQt', o);
    }
    function aa() {
      let f = v('cAaF'); const p = v('cAaP'), c = v('cAaC'), y = v('cAaY');
      if (f == null || p == null || c == null) return put('oAa', 'Enter the F<span class="smcp">io</span><sub>2</sub>, Pa<span class="smcp">o</span><sub>2</sub> and Pa<span class="smcp">co</span><sub>2</sub>.');
      if (ok(f, 21, 100)) f = f / 100;
      if (!ok(f, 0.21, 1)) return put('oAa', 'F<span class="smcp">io</span><sub>2</sub> should be 21 to 100%, or 0.21 to 1.0.', 1);
      if (!ok(p, 20, 700)) return put('oAa', 'Check the Pa<span class="smcp">o</span><sub>2</sub>: 20 to 700 mm Hg.', 1);
      if (!ok(c, 10, 150)) return put('oAa', 'Check the Pa<span class="smcp">co</span><sub>2</sub>: 10 to 150 mm Hg.', 1);
      const A = f * (760 - 47) - c / 0.8, g = A - p;
      let o = '<b>A-a gradient ' + fmt(g, 0) + ' mm Hg</b><span>P<span class="smcp">ao</span><sub>2</sub> = ' + f.toFixed(2) + ' &times; 713 &minus; ' + c + ' &divide; 0.8 = ' + fmt(A, 0) + '; ' + fmt(A, 0) + ' &minus; ' + p + ' = ' + fmt(g, 0) + '</span>';
      if (y != null && ok(y, 18, 110)) o += '<span>Expected for age ' + y + ': about ' + fmt(2.5 + 0.21 * y, 0) + ' mm Hg (2.5 + 0.21 &times; ' + y + ').</span>';
      if (f > 0.21) o += '<span>On supplemental oxygen the gradient runs higher, so compare like with like.</span>';
      put('oAa', o);
    }
    const seg2 = (id, fn, after) => $('#' + id, root).addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; $$('button', b.parentNode).forEach((x) => x.setAttribute('aria-pressed', String(x === b))); fn(b.dataset.v); after(); });
    seg2('cFwGrp', (x) => { fwF = +x; }, fw);
    seg2('cCrSex', (x) => { crSex = x; }, crcl);
    [['cNaM', na], ['cNaG', na], ['cFwW', fw], ['cFwN', fw], ['cFwT', fw], ['cCrA', crcl], ['cCrW', crcl], ['cCrC', crcl],
     ['cQtQ', qtc], ['cQtH', qtc], ['cAaF', aa], ['cAaP', aa], ['cAaC', aa], ['cAaY', aa]]
      .forEach((x) => { const el = $('#' + x[0], root); if (el) el.addEventListener('input', x[1]); });   // ED5: the store build has no drip or burn calculator
  }
  function renderTerms() {
    cur = -1;
    page.innerHTML = '<div id="content" class="terms">' + document.getElementById('terms').innerHTML + '</div>' +
      '<div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    $('#bartitle').textContent = 'Terms'; document.title = 'Disclaimer and terms | Bedside Ref';
    markToc(-1); $('#prog i').style.width = '0'; window.scrollTo(0, 0);
  }
  function renderAbout(tpl, title) {   // About this app, and the FAQ, which shares its layout
    cur = -1;
    page.innerHTML = (tpl === 'about' ? '<div class="covabout ui">' + document.getElementById('appcover').innerHTML + '</div>' : '') +   // the cover heads About
      '<div id="content" class="terms about' + (tpl === 'faq' ? ' faq' : '') + '">' + document.getElementById(tpl).innerHTML + '</div>' +
      '<div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    $('#bartitle').textContent = title; document.title = title + ' | Bedside Ref';
    markToc(-1); $('#prog i').style.width = '0'; window.scrollTo(0, 0);
  }
  // Feedback: the address is assembled only when tapped, so it never appears on screen or as plain text in the page
  const FB = [[97, 100, 109, 105, 110], [118, 97, 110, 116, 97, 103, 101, 105, 110, 102, 117, 115, 105, 111, 110, 115, 46, 99, 111, 109]];
  // the subsection a point in the book falls under: the last subsection heading at or before it
  function subAt(i, before) {
    const sec = secOf(i); if (!sec) return null; let best = null;
    (CH[i].subs || []).forEach((x) => { const el = document.getElementById(x.id); if (el && sec.contains(el) && before(el)) best = x; });
    return best;
  }
  const whereLabel = (i, sub) => (label(CH[i]) + (sub ? ' > ' + sub.num + ' ' + sub.t : '')).replace(/\s+/g, ' ');
  function hereNow() {
    if (cur < 0) { const pg = location.hash.replace(/^#\/?/, ''); return { about: 'About this app', terms: 'Disclaimer and terms', faq: 'Questions and answers', tools: 'Bedside calculators', lookup: 'Quick lookup', news: 'What\u2019s new' }[pg] || 'Home'; }
    const line = window.innerHeight * 0.3;
    return whereLabel(cur, subAt(cur, (el) => el.getBoundingClientRect().top <= line));
  }
  function sendFeedback(rep) {
    const to = String.fromCharCode.apply(null, FB[0]) + String.fromCharCode(64) + String.fromCharCode.apply(null, FB[1]);
    const where = rep ? rep.where : hereNow();
    const body = '\n\n\n---\n' + (rep ? 'Passage: \u201c' + rep.text + '\u201d\n' : '') + 'Where in the book: ' + where +
      '\nApp build: ' + (document.body.dataset.build || '') + '\nPlease do not include any patient information.';
    const subj = rep ? 'Bedside Ref: report on ' + where.split(' > ').pop() : 'Bedside Ref: question or feedback';
    const url = 'mailto:' + to + '?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(body);
    $('#fbH').textContent = rep ? 'Report this passage' : 'Contact the author';
    $('#fbTxt').textContent = rep ? 'Your email will quote the passage you selected and where it is. Add what needs fixing. Do not include any patient information.'
      : 'Send the author a question, a correction, or an idea. The email notes where you are in the book. Do not include any patient information.';
    window.__lastMail = url;   // lets the test suite confirm the message without opening a mail app
    // A sheet with a real link: a direct tap on a link opens mail reliably, including in home-screen apps.
    // The address goes into the link only at the moment it is tapped.
    const m = $('#fbModal'), sc = $('#fbScrim');
    const hint = $('#fbHint'); hint.hidden = true;
    const close = () => { m.hidden = true; sc.hidden = true; document.body.style.overflow = ''; $('#fbMail').href = '#'; };
    // The real address goes into the link as the finger or mouse goes down, before the browser acts on the tap
    // (some browsers decide where a link goes before click handlers run).
    const watch = () => {             // did an email app actually open? If not, say what else to try.
      let left = false; const gone = () => { left = true; };
      window.addEventListener('blur', gone); document.addEventListener('visibilitychange', gone);
      setTimeout(() => {
        window.removeEventListener('blur', gone); document.removeEventListener('visibilitychange', gone);
        if (left) close(); else hint.hidden = false;
      }, 1800);
    };
    const arm = (a, href) => {
      const set = () => { a.href = href; };
      a.onpointerdown = set; a.ontouchstart = set; a.onkeydown = set; a.onmousedown = set;
      a.onclick = () => { set(); watch(); };
    };
    arm($('#fbMail'), url);
    $('#fbCopy').onclick = () => {
      const done = () => { close(); toast('Email address copied. Paste it into any email app.'); };
      const old = () => { const t = document.createElement('textarea'); t.value = to; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0'; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (err) { /* ignore */ } t.remove(); done(); };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(to).then(done, old); else old();
    };
    $('#fbClose').onclick = close; sc.onclick = close;
    m.hidden = false; sc.hidden = false; document.body.style.overflow = 'hidden';
    setTimeout(() => $('#fbH').focus(), 50);
  }
  // ---------- LK3 (Dec 15, 2026): tap-to-define abbreviations and tappable section numbers in Quick lookup ----------
  // The first use of each Glossary abbreviation in each subsection gets a dotted underline; a tap opens a small card with
  // the Glossary meaning and a link to the Glossary row. Only wraps existing text in a span (not .ui), so the text and
  // every highlight offset are unchanged.
  const GD_SKIP = new Set(['VT', 'ACS']);   // the book's VT is ventricular tachycardia (Glossary: tidal volume); ACS has 3 meanings in the text
  const GD_NOCH = new Set(['sGLOSS', 'sIDX', 'sREV', 'sAPP']);
  const GD_NOEL = new Set(['A', 'SUP', 'SUB', 'SCRIPT', 'STYLE', 'BUTTON', 'INPUT', 'SELECT', 'TEXTAREA', 'CODE', 'LABEL', 'H1', 'H2', 'H4', 'H5', 'H6', 'svg', 'SVG']);
  let GD = null, NUMID = null;
  function gdIndex() {
    if (GD) return GD;
    const map = {}, toks = [];
    ((META.lookup || {}).gloss || []).forEach((x) => {
      String(x.t).split(' / ').forEach((p) => {
        let k = p.trim();
        if (/\s/.test(k)) { const f = k.split(/\s+/)[0]; if ((f.match(/[A-Z]/g) || []).length < 2) return; k = f; }
        if (!/[A-Z]/.test(k) || GD_SKIP.has(k) || map[k]) return;
        map[k] = x; toks.push(k);
      });
    });
    toks.sort((a, b) => b.length - a.length);
    const alt = toks.map((k) => k.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&')).join('|');
    GD = { map, re: new RegExp('(^|[^A-Za-z0-9\\-])(' + alt + ')(?![A-Za-z0-9\\-])', 'g') };
    return GD;
  }
  function numId(n) {               // "25.36" -> its subsection id, read from the chapter list
    if (!NUMID) { NUMID = {}; CH.forEach((c) => { if (c.num) NUMID[c.num] = c.id; (c.subs || []).forEach((x) => { if (x.num) NUMID[x.num] = x.id; }); }); }
    return NUMID[n] || '';
  }
  function lkXr(html) {             // "(25.36)" or "(see 21.24 and 22.10)" in escaped Quick lookup text -> tappable numbers
    return html.replace(/\(((?:see\s+)?\d{1,2}\.\d{1,3}(?:(?:,\s*|\s+(?:and|to)\s+)\d{1,2}\.\d{1,3})*)\)/g, (m, inner) =>
      '(' + inner.replace(/\d{1,2}\.\d{1,3}/g, (n) => { const id = numId(n); return id ? '<span class="lkxr" role="link" tabindex="0" data-id="' + id + '">' + n + '</span>' : n; }) + ')');
  }
  function addDefs(sec, i) {
    if (!CH[i] || GD_NOCH.has(CH[i].id)) return;
    const g = gdIndex(); let seen = new Set();
    const w = document.createTreeWalker(sec, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (n.nodeType === 3) return NodeFilter.FILTER_ACCEPT;
        if (n.tagName === 'H3' || n.tagName === 'H2') { seen = new Set(); return NodeFilter.FILTER_REJECT; }
        if (GD_NOEL.has(n.tagName)) return NodeFilter.FILTER_REJECT;
        const c = n.classList;
        if (c && (c.contains('ui') || c.contains('tabnote') || c.contains('calcrefs') || c.contains('secrefhead') || c.contains('advh') || c.contains('gdef'))) return NodeFilter.FILTER_REJECT;
        if (n.tagName === 'LI' && /^(r-|tref-)/.test(n.id || '')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_SKIP;
      }
    });
    const todo = []; let n;
    while ((n = w.nextNode())) {
      if (n.nodeType !== 3) continue;
      const s = n.data; if (!/[A-Z]{2}|[A-Z][a-z]+\d|P\/F|V\/Q/.test(s)) continue;
      g.re.lastIndex = 0; let m; const hits = [];
      while ((m = g.re.exec(s))) {
        const k = m[2], a = m.index + m[1].length, b = a + k.length;
        if (seen.has(k)) continue;
        if (s.charAt(a - 1) === '(' && s.charAt(b) === ')') continue;                // "Cardiac output (CO)": spelled out right there
        if (k === 'CI' && /(%|percent)\s*$/.test(s.slice(Math.max(0, a - 12), a))) continue;   // "95% CI" is a confidence interval
        if (b === s.length && n.nextSibling && n.nextSibling.nodeName === 'SUB') continue;        // CO<sub>2</sub>
        if (/^\s*\d/.test(s.slice(b, b + 2)) && /^(CO|PO|DO|VO)$/.test(k) && /^\d/.test(s.charAt(b))) continue;
        seen.add(k); hits.push([a, b, k]);
      }
      if (hits.length) todo.push([n, hits]);
    }
    todo.forEach(([node, hits]) => {
      for (let j = hits.length - 1; j >= 0; j--) {
        const [a, b, k] = hits[j]; const x = g.map[k];
        let t = node; if (b < t.data.length) t.splitText(b); if (a > 0) t = t.splitText(a);
        const sp = document.createElement('span'); sp.className = 'gdef'; sp.dataset.g = x.id; sp.setAttribute('role', 'button'); sp.tabIndex = 0;
        sp.setAttribute('aria-label', k + ': show meaning');
        t.parentNode.insertBefore(sp, t); sp.appendChild(t);
      }
    });
  }
  let gdPop = null, gdFrom = null;
  function gdClose() { if (gdPop && !gdPop.hidden) { gdPop.hidden = true; if (gdFrom) gdFrom.setAttribute('aria-expanded', 'false'); gdFrom = null; } }
  function gdOpen(el) {
    const x = ((META.lookup || {}).gloss || []).find((y) => y.id === el.dataset.g); if (!x) return;
    if (!gdPop) {
      gdPop = document.createElement('div'); gdPop.className = 'gdpop ui'; gdPop.setAttribute('role', 'dialog'); gdPop.hidden = true; document.body.appendChild(gdPop);
      gdPop.addEventListener('click', (e) => {
        const a = e.target.closest('a.gdgo'); if (!a) return; e.preventDefault();
        const id = a.dataset.id; gdClose(); if (IDMAP[id] != null) go(chHash(IDMAP[id], id), { back: true });
      });
    }
    gdPop.setAttribute('aria-label', x.t);
    gdPop.innerHTML = '<b class="gdt">' + esc(x.t) + '</b><span class="gdd">' + esc(x.d) + '</span><a class="gdgo" href="#' + esc(x.id) + '" data-id="' + esc(x.id) + '">Open in the Glossary &rsaquo;</a>';
    if (gdFrom) gdFrom.setAttribute('aria-expanded', 'false');
    gdFrom = el; el.setAttribute('aria-expanded', 'true');
    gdPop.hidden = false;
    const r = el.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight;
    const pw = Math.min(320, vw - 24); gdPop.style.width = pw + 'px';
    const ph = gdPop.offsetHeight;
    let top = r.bottom + 8; if (top + ph > vh - 70 && r.top - ph - 8 > 60) top = r.top - ph - 8;
    gdPop.style.top = Math.round(top) + 'px';
    gdPop.style.left = Math.round(Math.max(12, Math.min(vw - pw - 12, r.left + r.width / 2 - pw / 2))) + 'px';
  }
  page.addEventListener('click', (e) => {
    const x = e.target.closest('.lkxr');
    if (x) { e.preventDefault(); e.stopPropagation(); const id = x.dataset.id; if (IDMAP[id] != null) go(chHash(IDMAP[id], id), { back: true }); return; }
    const d = e.target.closest('.gdef');
    if (!d) return;
    const sel = window.getSelection && window.getSelection(); if (sel && !sel.isCollapsed && String(sel).trim()) return;   // choosing text for a highlight
    e.preventDefault(); e.stopPropagation();
    if (gdFrom === d && gdPop && !gdPop.hidden) gdClose(); else gdOpen(d);
  }, true);
  page.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const t = e.target.closest && e.target.closest('.gdef, .lkxr'); if (!t) return;
    e.preventDefault(); t.click();
  });
  document.addEventListener('click', (e) => { if (gdPop && !gdPop.hidden && !gdPop.contains(e.target) && !e.target.closest('.gdef')) gdClose(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { const f = gdFrom; gdClose(); if (f) f.focus(); } });
  window.addEventListener('scroll', gdClose, { passive: true });
  window.addEventListener('hashchange', gdClose);
  function makeSection(i) {
    const sec = document.createElement('section'); sec.className = 'chap'; sec.dataset.ci = i;
    sec.appendChild(document.getElementById('c' + i).content.cloneNode(true));
    addAdv(sec);
    addAnswers(sec);
    addReview(sec, i);
    unitTags(sec);
    addDefs(sec, i);
    return sec;
  }
  // ---------- tap-to-reveal answers: every "Check yourself" answer list and every scenario card ----------
  // Only wraps existing nodes and adds .ui buttons, so the text (and every highlight offset) is unchanged.
  function ansBox(first, last, one) {
    const box = document.createElement('div'); box.className = 'ansbox closed';
    first.parentNode.insertBefore(box, first);
    let n = first;
    while (n) { const nx = n.nextSibling; box.appendChild(n); if (n === last) break; n = nx; }
    const b = document.createElement('button'); b.type = 'button'; b.className = 'ansbtn ui';
    b.dataset.one = one ? '1' : ''; b.setAttribute('aria-expanded', 'false'); b.innerHTML = ANSLBL(false, one);
    box.parentNode.insertBefore(b, box);
  }
  const ANSLBL = (open, one) => '<span aria-hidden="true">' + (open ? '&minus;' : '+') + '</span>' + (open ? 'Hide ' : 'Show ') + (one ? 'answer' : 'answers');
  function addAnswers(sec) {
    $$('.scen-a', sec).forEach((a) => ansBox(a, a, true));
    $$('h4', sec).forEach((h) => {
      if (!/^Check yourself/i.test(h.textContent)) return;
      for (let el = h.nextElementSibling; el && !/^H[1-4]$/.test(el.tagName) && !el.classList.contains('scen'); el = el.nextElementSibling) {
        const st = el.querySelector('strong'); if (!st || !/^Answers/.test(st.textContent.trim())) continue;
        if (el.tagName === 'DIV') { ansBox(el, el); return; }
        const nx = el.nextElementSibling;
        ansBox(el, nx && nx.tagName === 'OL' && nx.classList.contains('tiny') ? nx : el);
        return;
      }
    });
  }
  // ---------- spaced review (build F7): mark the Check yourself questions and scenarios you missed ----------
  // Each item is found again by its subsection id and its place there (rv-<sub>.c<n> for a Check yourself block,
  // rv-<sub>.s<n> for a scenario). Only .ui rows and ids are added, so the text and every offset are unchanged.
  function cyParts(h) {           // a Check yourself heading -> its question list and its answer box
    let qs = null, box = null;
    for (let el = h.nextElementSibling; el && !/^H[1-4]$/.test(el.tagName) && !el.classList.contains('scen'); el = el.nextElementSibling) {
      if (!qs && el.tagName === 'OL') qs = el;
      if (el.classList.contains('ansbox')) { box = el; break; }
    }
    return { qs: qs, box: box };
  }
  const kids = (ol) => ol ? Array.from(ol.children).filter((x) => x.tagName === 'LI') : [];
  function ansParts(box, n, clean) {  // the n answers as HTML: a numbered list, or one paragraph "1. ... 2. ..." split in order
    const ol = $$('ol', box).pop(), li = kids(ol);
    if (li.length) return li.length === n ? li.map(clean) : null;
    const div = document.createElement('div'); div.innerHTML = clean(box);
    const st = $('strong', div); if (st && /^Answers/.test(st.textContent.trim())) st.remove();
    const h = div.innerHTML, at = [];
    let from = 0;
    for (let k = 1; k <= n; k++) {
      const m = new RegExp('(^|[\\s>])' + k + '\\.\\s').exec(h.slice(from)); if (!m) return null;
      at.push(from + m.index + m[1].length); from = at[k - 1] + String(k).length + 1;
    }
    return at.map((a, k) => { const t = document.createElement('div'); t.innerHTML = h.slice(a + String(k + 1).length + 1, k + 1 < n ? at[k + 1] : h.length).replace(/<\/?p[^>]*>/g, ' ').trim(); return '<p>' + t.innerHTML.trim() + '</p>'; });
  }
  const RVC = {};                   // chapters rebuilt for Review (detached; the book does not change while the app is open)
  const inRev = (k) => REV.some((r) => r.k === k);
  function rvBtn(k, txt, aria) { return '<button type="button" class="rvb" data-act="rvmark" data-k="' + esc(k) + '" aria-pressed="' + inRev(k) + '"' + (aria ? ' aria-label="' + esc(aria) + '"' : '') + '>' + txt + '</button>'; }
  function addReview(sec, i) {
    let sub = CH[i].id; const ord = {};
    $$('h3[id], h4, div.scen', sec).forEach((el) => {
      if (el.tagName === 'H3') { sub = el.id; return; }
      const sc = el.tagName === 'DIV';
      if (!sc && !/^Check yourself/i.test(el.textContent)) return;
      const t = sub + (sc ? 's' : 'c'), n = ord[t] = (ord[t] || 0) + 1, base = sub + '.' + (sc ? 's' : 'c') + n;
      if (!el.id) el.id = 'rv-' + base;
      const row = document.createElement('div'); row.className = 'rvrow ui';
      if (sc) {
        const box = $('.ansbox', el); if (!box) return;
        row.innerHTML = rvBtn(base, '<span class="on">In Review</span><span class="off">Missed it? Add to Review</span>');
        box.parentNode.insertBefore(row, box.nextSibling);
      } else {
        const p = cyParts(el); if (!p.qs || !p.box) return;
        const q = kids(p.qs);
        row.innerHTML = '<span class="rvl">Missed any? Tap to add to Review:</span> ' + q.map((x, k) => rvBtn(base + '.' + (k + 1), String(k + 1), 'Question ' + (k + 1) + ': add to Review')).join('');
        p.box.parentNode.insertBefore(row, p.box.nextSibling);
      }
    });
  }
  function syncRvBtns() { $$('.rvb', page).forEach((b) => b.setAttribute('aria-pressed', String(inRev(b.dataset.k)))); }
  function rvMark(k, ci, quiet) {     // ci: the chapter the button sits in
    const ex = REV.find((r) => r.k === k);
    if (ex) REV = REV.filter((r) => r !== ex);
    else if (CH[ci]) REV.push({ k: k, ch: CH[ci].id, box: 0, due: today(), add: Date.now() });
    else return;
    saveRev(); syncRvBtns();
    if (!quiet) toast(ex ? 'Removed from Review.' : 'Added to Review. It is due today.', 'Undo', () => rvMark(k, ci, true));
  }
  function rvFind(r, cache) {    // the item's question and answer, taken from the book (a flashcard: from the card)
    if (isFc(r)) {
      const c = fcGet(r.k.slice(3)); if (!c) return null;
      return { fc: 1, c: c, i: c.ch && BYID[c.ch] != null ? BYID[c.ch] : null, id: c.sub || '', src: 'Flashcard' + (c.w ? ' \u00b7 ' + c.w : ''), q: fcHtml(c.q), a: fcHtml(c.a) };
    }
    if (r.k.indexOf('mq.') === 0) {   // a multiple-choice mock examination item (MQ0): its question and answer come from the bank
      const q = MQBY[r.k.slice(3)], pl = q && place(q.sub); if (!pl) return null;
      const d = bpIndex()[q.a];
      return { i: pl.i, id: q.sub, src: 'Practice question' + (d ? ' \u00b7 ' + d.name : ''), q: mqQHtml(q), a: mqAHtml(q) };
    }
    const i = BYID[r.ch]; if (i == null) return null;
    const sec = RVC[i] || (RVC[i] = makeSection(i));
    const m = /^(.*)\.(c|s)(\d+)(?:\.(\d+))?$/.exec(r.k); if (!m) return null;
    const el = sec.querySelector('[id="rv-' + m[1] + '.' + m[2] + m[3] + '"]'); if (!el) return null;
    const sw = place(m[1]), where = sw ? (sw.sub ? sw.sub.num : CH[sw.i].num) : '';
    const clean = (n) => { const c = n.cloneNode(true); $$('.ui, sup.cite', c).forEach((x) => x.remove()); $$('.qx', c).forEach((x) => x.classList.remove('qx')); return c.innerHTML; };
    if (m[2] === 's') {
      const box = $('.ansbox', el); if (!box) return null;
      const q = Array.from(el.children).filter((x) => !x.matches('.scen-k, .ansbox, .ui')).map((x) => x.outerHTML).join('');
      const tmp = document.createElement('div'); tmp.innerHTML = q;
      const kk = $('.scen-k', el);
      return { i: i, id: el.id, src: (kk ? kk.textContent : 'Scenario') + (where ? ' \u00b7 ' + where : ''), q: clean(tmp), a: clean(box) };
    }
    const p = cyParts(el); const q = kids(p.qs), n = +m[4];
    if (!q[n - 1] || !p.box) return null;
    const a = ansParts(p.box, q.length, clean);
    return { i: i, id: el.id, src: 'Check Yourself' + (where ? ' ' + where : '') + ', question ' + n, q: clean(q[n - 1]), a: a ? a[n - 1] : clean(p.box), all: !a };
  }
  const rvDate = (d) => { const x = new Date(d * 864e5); return new Date(x.getUTCFullYear(), x.getUTCMonth(), x.getUTCDate()).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }); };
  let rvShow = false;
  function renderReview() {
    cur = -1;
    $('#bartitle').textContent = 'Review'; document.title = 'Review | Bedside Ref';
    const cache = {}, t0 = today();
    let gone = 0;
    REV = REV.filter((r) => { const ok = !!rvFind(r, cache); if (!ok) gone++; return ok; });
    if (gone) saveRev();
    const due = REV.filter((r) => r.due <= t0).sort((a, b) => (a.due - b.due) || (a.add - b.add));
    const later = REV.filter((r) => r.due > t0).sort((a, b) => a.due - b.due);
    const done = store.get(K_REVN, 0) || 0;
    let h = '<h2><span class="h2ttl">Review</span></h2>' +
      '<p class="rvstat"><b>' + due.length + '</b> due today &middot; <b>' + later.length + '</b> coming up &middot; <b>' + done + '</b> learned</p>';
    if (gone) h += '<p class="rvnote">' + gone + ' item' + (gone === 1 ? ' is' : 's are') + ' no longer in the book and ' + (gone === 1 ? 'was' : 'were') + ' removed.</p>';
    if (due.length) {
      const r = due[0], x = rvFind(r, cache);
      h += '<div class="rvcard" data-k="' + esc(r.k) + '"><p class="rvsrc">' + esc(x.src) + '</p><div class="rvq">' + x.q + '</div>' +
        (rvShow ? '<div class="rvans"><p class="rvah">' + (x.all ? 'Answers (yours is number ' + esc(r.k.split('.').pop()) + ')' : 'Answer') + '</p>' + x.a + '</div><div class="rvgrade"><button type="button" class="btn" data-act="rvgot">Got it</button><button type="button" class="btn alt" data-act="rvmiss">Missed it</button></div>'
          : '<button type="button" class="btn rvshow" data-act="rvshow">Show answer</button>') +
        (x.fc ? '<p class="rvmeta">' + (x.i != null ? '<a href="' + chHash(x.i, x.id) + '" data-act="rvopen" data-ch="' + x.i + '" data-id="' + esc(x.id) + '">Open in the book</a> &middot; ' : '') +
          '<button type="button" class="txt" data-act="fcedit" data-id="' + esc(x.c.id) + '">Edit card</button> &middot; <button type="button" class="txt" data-act="fcdel" data-id="' + esc(x.c.id) + '">Delete card</button></p></div>'
        : '<p class="rvmeta"><a href="' + chHash(x.i, x.id) + '" data-act="rvopen" data-ch="' + x.i + '" data-id="' + esc(x.id) + '">Open in the book</a> &middot; <button type="button" class="txt" data-act="rvdel" data-k="' + esc(r.k) + '">Remove from Review</button></p></div>');
    } else {
      h += '<div class="rvempty">' + (REV.length ? '<p><b>Nothing due today.</b> Next review: ' + esc(rvDate(later[0].due)) + '.</p>'
        : '<p><b>Nothing in Review yet.</b></p>') +
        '<p>Open the answers to a Check Yourself or a scenario in the book. Tap the number of any question you missed, or <em>Missed it? Add to Review</em> on a scenario. Or select any passage in the book and tap <em>Flashcard</em> to make your own card.</p></div>';
    }
    if (later.length) h += '<details class="rvlist"><summary>Coming up (' + later.length + ')</summary>' + later.map((r) => { const x = rvFind(r, cache); return '<p><span>' + esc(x.src) + '</span><small>' + esc(rvDate(r.due)) + '</small></p>'; }).join('') + '</details>';
    if (FC.length) h += '<details class="rvlist fclist"><summary>My flashcards (' + FC.length + ')</summary>' + FC.slice().sort((a, b) => (b.t || 0) - (a.t || 0)).map((c) => {
      const rr = REV.find((q) => q.k === 'fc.' + c.id);
      const st = rr ? (rr.due <= t0 ? 'Due today' : 'Next ' + rvDate(rr.due)) : 'Learned';
      return '<div class="fcrow"><p class="fcq"><span>' + esc(c.q.length > 120 ? c.q.slice(0, 120).replace(/\s+\S*$/, '') + '\u2026' : c.q) + '</span><small>' + esc(st) + '</small></p>' +
        '<p class="fcact"><button type="button" class="txt" data-act="fcedit" data-id="' + esc(c.id) + '">Edit</button>' +
        (rr ? '' : '<button type="button" class="txt" data-act="fcback" data-id="' + esc(c.id) + '">Back to Review</button>') +
        '<button type="button" class="txt" data-act="fcdel" data-id="' + esc(c.id) + '">Delete</button></p></div>';
    }).join('') + '</details>';
    h += '<p class="rvnote"><a href="#/quiz" data-go="quiz">Quiz my weak areas</a> with the book&rsquo;s questions.</p>';
    h += '<p class="rvhow">How it works: an item you get right comes back after 1, then 3, 7, 14 and 30 days; after that it counts as learned and leaves Review. Missed it starts again at 1 day. The questions and answers are the book&rsquo;s own. Your flashcards use the same steps, but they are your own words: grading them does not change your weak areas or your examination estimate. Saved on this device only.</p>';
    page.innerHTML = '<div id="content" class="terms about review">' + h + '</div><div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0';
  }
  function rvGrade(got) {
    const t0 = today(), r = dueNow().sort((a, b) => (a.due - b.due) || (a.add - b.add))[0]; if (!r) return;
    if (!isFc(r)) { qsNote(r.ch, !got); gradeNote(r.k, got); }
    if (got) {
      // box 0 = new; each Got it waits the next step (1, 3, 7, 14, 30 days); Got it after the 30-day step = learned
      if (r.box >= RV_DAYS.length) { REV = REV.filter((x) => x !== r); store.set(K_REVN, (store.get(K_REVN, 0) || 0) + 1); toast('Learned. It leaves Review.'); }
      else { r.due = t0 + RV_DAYS[r.box]; r.box++; toast('Next review: ' + rvDate(r.due) + '.'); }
    } else { r.box = 1; r.due = t0 + RV_DAYS[0]; toast('It comes back tomorrow.'); }
    saveRev(); rvShow = false; renderReview(); window.scrollTo(0, 0);
  }
  // ---------- weak-area quiz (#/quiz, build F8): the book's own Check yourself questions and scenarios ----------
  // The index is read from the chapter templates (no cloning) with the same keys addReview gives in the book.
  let QZI = null;
  function qzIndex() {
    if (QZI) return QZI;
    QZI = [];
    CH.forEach((c, i) => {
      const t = c.kind === 'sec' && document.getElementById('c' + i); if (!t) return;
      let sub = c.id; const ord = {};
      t.content.querySelectorAll('h3[id], h4, div.scen').forEach((el) => {
        if (el.tagName === 'H3') { sub = el.id; return; }
        const sc = el.tagName === 'DIV';
        if (!sc && !/^Check yourself/i.test(el.textContent)) return;
        const tt = sub + (sc ? 's' : 'c'), n = ord[tt] = (ord[tt] || 0) + 1, base = sub + '.' + (sc ? 's' : 'c') + n;
        if (sc) { if (el.querySelector('.scen-a')) { const kq = el.querySelector('.scen-k'), qq = el.querySelector('.scen-q'); QZI.push({ k: base, ci: i, sc: 1, sub: sub, lab: kq ? kq.textContent.trim() : '', q: qq ? qq.textContent.trim() : '' }); } return; }
        let qs = null, has = false;
        for (let e = el.nextElementSibling; e && !/^H[1-4]$/.test(e.tagName) && !e.classList.contains('scen'); e = e.nextElementSibling) {
          const st = e.querySelector('strong'); if (st && /^Answers/.test(st.textContent.trim())) { has = true; break; }
          if (!qs && e.tagName === 'OL') qs = e;
        }
        if (qs && has) kids(qs).forEach((x, k) => QZI.push({ k: base + '.' + (k + 1), ci: i }));
      });
    });
    return QZI;
  }
  function shuffle(a) { for (let j = a.length - 1; j > 0; j--) { const r = Math.floor(Math.random() * (j + 1)); [a[j], a[r]] = [a[r], a[j]]; } return a; }
  function weakAreas() {           // chapters with misses, weakest first: (misses + open Review items + 1) / (tries + open + 2)
    const open = {}; REV.forEach((r) => { if (isFc(r)) return; open[r.ch] = (open[r.ch] || 0) + 1; });
    const ids = new Set(Object.keys(QS).filter((k) => QS[k].m > 0).concat(Object.keys(open)));
    return Array.from(ids).filter((id) => BYID[id] != null).map((id) => {
      const x = QS[id] || { a: 0, m: 0 }, o = open[id] || 0;
      return { id: id, i: BYID[id], a: x.a, m: x.m, o: o, s: (x.m + o + 1) / (x.a + o + 2) };
    }).sort((p, q) => (q.s - p.s) || ((q.m + q.o) - (p.m + p.o)) || (p.i - q.i));
  }
  const QN = 10;
  let qz = null;                    // { mode, ci, items:[{k,ch}], n, show, res:[bool] }; kept only while the app is open
  function qzStart(mode, ci) {
    const all = qzIndex();
    let pool = [];
    if (mode === 'weak') {        // the weakest sections first, at least two of them when there are two, until there are enough questions
      const w = weakAreas();
      w.forEach((x, j) => { if (pool.length < QN || j < 2) pool = pool.concat(shuffle(all.filter((y) => y.ci === x.i)).slice(0, QN)); });
      shuffle(pool);
    }
    else if (mode === 'sec') pool = shuffle(all.filter((y) => y.ci === ci));
    else if (mode === 'scen') { const sc = all.filter((y) => y.sc); pool = shuffle(sc.filter((y) => !tried(y.k))).concat(shuffle(sc.filter((y) => tried(y.k)))); }
    else if (mode === 'dom') {    // a test-plan area (Section 47): items not tried yet first
      if (bpIndex()[ci]) { const inD = all.filter((y) => areaOf(y.k) === ci); pool = shuffle(inD.filter((y) => !tried(y.k))).concat(shuffle(inD.filter((y) => tried(y.k)))); }
    }
    else pool = shuffle(all.slice());
    if (!pool.length) { toast('No questions to ask yet.'); return; }
    qz = { mode: mode, ci: ci, items: pool.slice(0, QN).map((y) => ({ k: y.k, ch: CH[y.ci].id })), n: 0, show: false, res: [] };
    renderQuiz(); window.scrollTo(0, 0);
  }
  function qzRow(x) { const c = CH[x.i]; return '<span class="n">' + esc(c.num) + '</span><span class="pt"><b>' + esc(c.title) + '</b><small>'; }
  function renderQuiz() {
    cur = -1;
    $('#bartitle').textContent = 'Quiz'; document.title = 'Quiz | Bedside Ref';
    let h = '<h2><span class="h2ttl">Quiz</span></h2>';
    if (qz && qz.n < qz.items.length && qz.tm && qz.tm.paused) {
      h += tmBar(qz.tm, 'qz', 'qzpause', 'qzclockoff') + '<div class="rvempty"><p><b>Paused.</b> The clock is stopped and the question is hidden. Tap Resume to carry on.</p></div>';
    } else if (qz && qz.n < qz.items.length) {
      const it = qz.items[qz.n], x = rvFind(it, {});
      if (!x) { qz.items.splice(qz.n, 1); renderQuiz(); return; }
      const right = qz.res.filter(Boolean).length;
      h += (qz.tm ? tmBar(qz.tm, 'qz', 'qzpause', 'qzclockoff') : '') + '<p class="rvstat">Question <b>' + (qz.n + 1) + '</b> of ' + qz.items.length + ' &middot; <b>' + right + '</b> right so far</p>' +
        '<div class="rvcard qzcard"><p class="rvsrc">' + esc(x.src) + '</p><div class="rvq">' + x.q + '</div>' +
        (qz.show ? '<div class="rvans"><p class="rvah">' + (x.all ? 'Answers (yours is number ' + esc(it.k.split('.').pop()) + ')' : 'Answer') + '</p>' + x.a + '</div><div class="rvgrade"><button type="button" class="btn" data-act="qzgot">Got it</button><button type="button" class="btn alt" data-act="qzmiss">Missed it</button></div>'
          : '<button type="button" class="btn rvshow" data-act="qzshow">Show answer</button>') +
        '<p class="rvmeta"><a href="' + chHash(x.i, x.id) + '" data-act="rvopen" data-ch="' + x.i + '" data-id="' + esc(x.id) + '">Open in the book</a> &middot; <button type="button" class="txt" data-act="qzend">End quiz</button></p></div>';
    } else if (qz) {
      qzFinish();
      const per = {}; qz.items.slice(0, qz.res.length).forEach((it, k) => { const p = per[it.ch] || (per[it.ch] = { r: 0, t: 0 }); p.t++; if (qz.res[k]) p.r++; });
      const right = qz.res.filter(Boolean).length, miss = qz.res.length - right;
      h += '<div class="rvempty"><p><b>' + right + ' of ' + qz.res.length + ' right.</b>' + (miss ? ' ' + miss + ' missed question' + (miss === 1 ? '' : 's') + ' went to Review.' : '') + '</p></div>';
      if (qz.tm) h += tmResult(); else if (qz.res.length) h += '<table class="qztab"><thead><tr><th>Section</th><th>Right</th></tr></thead><tbody>' + Object.keys(per).map((id) => '<tr><td>' + esc(label(CH[BYID[id]])) + '</td><td>' + per[id].r + ' of ' + per[id].t + '</td></tr>').join('') + '</tbody></table>';
      h += '<div class="qzacts">' + (miss ? '<button type="button" class="btn" data-go="review">Open Review</button>' : '') + '<button type="button" class="btn alt" data-act="qzagain">Another quiz like this</button><button type="button" class="btn alt" data-act="qzhome">Quiz home</button></div>';
    } else {
      const w = weakAreas(), all = qzIndex();
      h += '<p>Practice with the book&rsquo;s own <em>Check Yourself</em> questions and scenarios, ' + QN + ' at a time. Read the question, answer it in your head, then tap <em>Show answer</em> and grade yourself. Anything you miss goes to <a href="#/review" data-go="review">Review</a>.</p>';
      h += '<h3 class="qzh">Your weak areas</h3>';
      if (w.length) {
        h += w.slice(0, 5).map((x) => '<div class="prow"><button class="pitem" data-act="qzsec" data-ci="' + x.i + '">' + qzRow(x) + esc((x.a ? x.m + ' missed of ' + x.a + ' tried' : '') + (x.a && x.o ? ' \u00b7 ' : '') + (x.o ? x.o + ' in Review' : '')) + '</small></span></button></div>').join('');
        h += '<button type="button" class="btn qzgo" data-act="qzweak">Quiz my weak areas</button>';
      } else h += '<p class="rvnote">No weak areas yet. They come from the questions you miss here, in Review, and the ones you add to Review in the book.</p>';
      h += '<button type="button" class="btn alt qzgo" data-act="qzmix">Mixed quiz from the whole book</button>';
      h += '<button type="button" class="btn alt qzgo" data-act="qzscen">Scenarios only</button>';
      h += '<h3 class="qzh">Timed practice</h3><p>Practice at the examination\u2019s pace of ' + SEC_PER + ' seconds an item. Items come from every test-plan area in proportion to its examination weight, and ones you have not tried come first. You grade yourself, and you can pause or turn the clock off.</p><div class="qzacts ui">' + [10, 25, 50].map((n) => '<button type="button" class="btn alt" data-act="qztimed" data-n="' + n + '">' + n + ' items<small>' + tmWord(n * SEC_PER) + '</small></button>').join('') + '</div><p class="rvnote"><a href="#/mock" data-go="mock">Multiple-choice mock examination</a>' + (MQ.length ? ' (' + MQ.length + ' questions)' : ' (questions arrive in later updates)') + '</p>' + sesList();
      const byc = {}; all.forEach((y) => { byc[y.ci] = (byc[y.ci] || 0) + 1; });
      let last = '';
      h += '<details class="qzpick"><summary>Pick a section (' + Object.keys(byc).length + ' sections, ' + all.length + ' questions)</summary>' + Object.keys(byc).map(Number).sort((a, b) => a - b).map((i) => {
        const pt = partOf(i), x = QS[CH[i].id], head = pt !== last ? '<p class="qzpart">' + esc(pt) + '</p>' : ''; last = pt;
        return head + '<div class="prow"><button class="pitem" data-act="qzsec" data-ci="' + i + '">' + qzRow({ i: i }) + byc[i] + ' question' + (byc[i] === 1 ? '' : 's') + (x && x.a ? ' \u00b7 ' + (x.a - x.m) + ' of ' + x.a + ' right so far' : '') + '</small></span></button></div>';
      }).join('') + '</details>';
      h += '<p class="rvhow">You grade yourself, so be strict: if you would not have said the key point at the bedside, count it as missed. Your results stay on this device.</p>';
    }
    page.innerHTML = '<div id="content" class="terms about review quiz">' + h + '</div><div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0';
  }
  function qzGrade(got) {
    if (!qz || qz.n >= qz.items.length) return;
    const it = qz.items[qz.n];
    qz.res.push(got); qsNote(it.ch, !got); gradeNote(it.k, got);
    if (!got && !inRev(it.k)) { REV.push({ k: it.k, ch: it.ch, box: 1, due: today() + RV_DAYS[0], add: Date.now() }); saveRev(); }
    qz.n++; qz.show = false; renderQuiz(); window.scrollTo(0, 0);
  }
  // ---------- examination countdown and readiness estimate (#/exam, build F9) ----------
  // Test-plan areas come from the book's own table in 45.3 ("Exam domain (NN%)" and "Where it lives in this guide"):
  // a subsection it names (46.7, 45.2) claims that subsection; a section it names claims the rest of that section.
  // Display names are the fuller Section 47 headings ("47.N Name (NN%)"; before ED5 "Name — NN%"), matched by weight; else the 45.3 name.
  let BPI = null;
  const subOf = (k) => { const m = /^(.*?)\.[cs]\d+/.exec(k); return m ? m[1] : k; };
  let SUBN = null;
  function subNum(id) {           // subsection id -> [section number, subsection number or null]
    if (!SUBN) {
      SUBN = {};
      CH.forEach((c) => { SUBN[c.id] = [String(c.num || ''), null]; (c.subs || []).forEach((x) => { const m = /^(\d+)\.(\d+)$/.exec(x.num || ''); SUBN[x.id] = m ? [m[1], +m[2]] : [String(c.num || ''), null]; }); });
    }
    return SUBN[id] || ['', null];
  }
  function bpRefs(t) {             // "Sections 21 to 24; monographs in 49", "46.7", "42–44", "27 and 28" (ED0: ranges may use "to")
    const out = { ch: new Set(), sub: [] };
    (t.match(/\d{1,2}(?:\.\d+)?(?:\s*(?:[–-]|to)\s*\d{1,2}(?:\.\d+)?)?/g) || []).forEach((x) => {
      const m = /^(\d+)(?:\.(\d+))?(?:\s*(?:[–-]|to)\s*(\d+)(?:\.(\d+))?)?$/.exec(x); if (!m) return;
      if (m[2] == null && m[3] != null) { for (let n = +m[1]; n <= +m[3]; n++) out.ch.add(String(n)); }
      else if (m[2] == null) out.ch.add(m[1]);
      else out.sub.push([m[1], +m[2], m[4] != null ? +m[4] : +m[2]]);
    });
    return out;
  }
  function bpIndex() {
    if (BPI) return BPI;
    BPI = [];
    const tpl = (id) => { const i = BYID[id], t = i != null && document.getElementById('c' + i); return t ? t.content : null; };
    const c45 = tpl('s36'), c47 = tpl('s38');
    const names = {};
    if (c47) c47.querySelectorAll('h3[id]').forEach((h) => {
      const n = h.querySelector('.h3num'), tt = h.querySelector('.h3ttl');
      const m = /^(.+?)\s*(?:[—-]\s*(\d+)%|\((\d+)%\))\s*$/.exec((tt || h).textContent.trim());
      if (m) names[m[2] || m[3]] = { num: n ? n.textContent.trim() : '', name: m[1], id: h.id };
    });
    const h453 = c45 && c45.getElementById('x36-3');
    let tb = null;                 // the first table after the 45.3 heading (it may sit inside a wrapper)
    for (let e = h453 && h453.nextElementSibling; e && !/^H[1-3]$/.test(e.tagName); e = e.nextElementSibling) { tb = e.tagName === 'TABLE' ? e : e.querySelector('table'); if (tb) break; }
    if (!tb) return BPI;
    tb.querySelectorAll('tr').forEach((tr) => {
      const td = tr.querySelectorAll('td'); if (td.length < 2) return;
      const m = /^(.+?)\s*\((\d+)%\)\s*$/.exec(td[0].textContent.replace(/\s+/g, ' ').trim()); if (!m) return;
      const nm = names[m[2]] || { num: '', name: m[1], id: '' };
      BPI.push({ num: nm.num, name: nm.name, short: m[1], w: +m[2], m47: nm.id, refs: bpRefs(td[1].textContent) });
    });
    return BPI;
  }
  function areaOf(k) {             // index into bpIndex() for an item key, or -1 (for example the Skills Lab sections)
    const bp = bpIndex(), [ch, mi] = subNum(subOf(k));
    if (mi != null) for (let j = 0; j < bp.length; j++) if (bp[j].refs.sub.some((r) => r[0] === ch && mi >= r[1] && mi <= r[2])) return j;
    for (let j = 0; j < bp.length; j++) if (bp[j].refs.ch.has(ch) && !bp.some((d) => d.refs.sub.some((r) => r[0] === ch && mi != null && mi >= r[1] && mi <= r[2]))) return j;
    return -1;
  }
  const tried = (k) => !!TRY[k] || REV.some((r) => r.k === k);
  function areaSecs(d) {           // U9: the numbered sections a test-plan area points to (a named subsection counts its section)
    const nums = new Set(d.refs.ch); d.refs.sub.forEach((r) => nums.add(r[0]));
    return Array.from(nums).map((n) => CH.findIndex((c) => c.kind === 'sec' && String(c.num) === n)).filter((i) => i >= 0);
  }
  function secsRead() {            // per area and overall (each section counted once overall)
    const per = bpIndex().map((d) => { const s = areaSecs(d); return { n: s.length, r: s.filter((i) => isRead(CH[i].id)).length }; });
    const all = new Set(); bpIndex().forEach((d) => areaSecs(d).forEach((i) => all.add(i)));
    const a = Array.from(all);
    return { per: per, n: a.length, r: a.filter((i) => isRead(CH[i].id)).length };
  }
  function readiness() {
    const all = qzIndex(), bp = bpIndex();
    const areas = bp.map((d, j) => {
      const its = all.filter((y) => areaOf(y.k) === j);
      let t = 0, a = 0, r = 0;
      its.forEach((y) => { if (tried(y.k)) t++; const x = TRY[y.k]; if (x) { a += x.a; r += x.r; } });
      return { j: j, d: d, n: its.length, t: t, a: a, r: r, cov: its.length ? t / its.length : 0 };
    });
    const wsum = areas.reduce((s, x) => s + (x.n ? x.d.w : 0), 0);
    const cov = wsum ? areas.reduce((s, x) => s + (x.n ? x.d.w * x.cov : 0), 0) / wsum : 0;
    const nt = all.filter((y) => tried(y.k)).length;
    const acc = GR.length >= GR_MIN ? GR.reduce((s, x) => s + x, 0) / GR.length : null;
    const score = acc == null ? null : Math.round(100 * cov * acc);
    const band = score == null ? '' : score < 40 ? 'early' : score < 70 ? 'building' : 'strong practice';
    // study next: the most examination weight left undone (weight x (1 - coverage x accuracy in that area))
    const next = areas.filter((x) => x.n).map((x) => ({ x: x, p: x.d.w * (1 - x.cov * (x.a ? x.r / x.a : 0)) })).filter((y) => y.p > 0.001).sort((p, q) => q.p - p.p)[0];
    return { areas: areas, cov: cov, nt: nt, n: all.length, acc: acc, ng: GR.length, score: score, band: band, next: next ? next.x : null };
  }
  function exDay() {               // the saved date as a day number (same scale as today()), or null
    const v = store.get(K_EXAM, ''); const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); if (!m) return null;
    return Math.floor(Date.UTC(+m[1], +m[2] - 1, +m[3]) / 864e5);
  }
  const exDate = (d) => { const x = new Date(d * 864e5); return new Date(x.getUTCFullYear(), x.getUTCMonth(), x.getUTCDate()).toLocaleDateString(undefined, { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' }); };
  function exLeft(d) {
    const n = d - today();
    if (n > 1) return '<b>' + n + '</b> days to go' + (n >= 14 ? ' <small>(about ' + Math.round(n / 7) + ' weeks)</small>' : '');
    if (n === 1) return '<b>Tomorrow</b>';
    if (n === 0) return '<b>Today</b>';
    return 'Your examination date has passed';
  }
  const pct = (x) => Math.round(100 * x) + '%';
  function renderExamHome(home) {
    if (!home) return;
    const d = exDay(), on = d != null || level() === 'ccrn';
    let el = $('.examcd', home);
    if (!on) { if (el) el.remove(); return; }
    if (!el) { el = document.createElement('div'); el.className = 'examcd ui'; home.appendChild(el); }
    let h = '<div class="exbox"><h3>CCRN examination</h3>';
    if (d != null) {
      const R = readiness();
      h += '<p class="exdays">' + exLeft(d) + '</p><p class="exdate">' + esc(exDate(d)) + '</p>' +
        '<p class="exready">' + (R.score == null ? 'Readiness estimate: grade ' + (GR_MIN - R.ng) + ' more practice question' + (GR_MIN - R.ng === 1 ? '' : 's') + ' to see it.'
          : 'Readiness estimate: <b>' + R.score + '</b> of 100 (' + R.band + ').') + ' A study-progress number, not a prediction of passing.</p>';
      const SR = secsRead();
      h += '<p class="exready exread">Sections read in the test-plan areas: <b>' + SR.r + '</b> of ' + SR.n + '.</p>';
    } else h += '<p class="exdate">Type your examination date to see a countdown and a readiness estimate.</p>';
    h += '<button class="btn alt toolsbtn" data-go="exam" type="button"><b>' + (d != null ? 'Examination countdown' : 'Set your examination date') + '</b><small>Readiness by test-plan area and the examination&rsquo;s format</small></button></div>';
    el.innerHTML = h;
  }
  function exSave() {
    const v = ($('#exDate', page) || {}).value || '';
    if (!/^\d{4}-\d{2}-\d{2}$/.test(v)) { toast('Pick a date first.'); return; }
    store.set(K_EXAM, v); renderExam(); toast('Examination date saved on this device.');
  }
  function renderExam() {
    cur = -1;
    $('#bartitle').textContent = 'Examination countdown'; document.title = 'Examination countdown | Bedside Ref';
    const d = exDay(), R = readiness(), SR = secsRead(), m45 = BYID['s36'], m47 = BYID['s38'];
    let h = '<h2><span class="h2ttl">CCRN examination countdown</span></h2>';
    h += '<div class="exbox">' + (d != null ? '<p class="exdays">' + exLeft(d) + '</p><p class="exdate">' + esc(exDate(d)) + '</p>' : '<p class="exdate">No examination date yet.</p>') +
      '<div class="exset ui"><label for="exDate">Examination date</label><input id="exDate" type="date" value="' + esc(store.get(K_EXAM, '') || '') + '"><button type="button" class="btn" data-act="exsave">Save</button>' +
      (d != null ? '<button type="button" class="txt" data-act="exclear">Clear</button>' : '') + '</div>' +
      '<p class="exfine">Saved on this device only.</p></div>';
    h += '<h3 class="qzh">Readiness estimate</h3><div class="exbox exr">';
    h += R.score == null ? '<p class="exscore">Not yet</p><p>Grade at least ' + GR_MIN + ' practice questions in <a href="#/quiz" data-go="quiz">Quiz</a> or <a href="#/review" data-go="review">Review</a> to see it (' + R.ng + ' so far).</p>'
      : '<p class="exscore"><b>' + R.score + '</b> of 100 <span>(' + esc(R.band) + ')</span></p>';
    h += '<table class="extab"><tbody>' +
      '<tr><td>Practice items tried</td><td>' + R.nt + ' of ' + R.n + '</td></tr>' +
      '<tr><td>Test-plan coverage (weighted by the examination weights below)</td><td>' + pct(R.cov) + '</td></tr>' +
      '<tr><td>Recent accuracy (your last ' + GR_MAX + ' grades)</td><td>' + (R.acc == null ? R.ng + ' graded' : pct(R.acc) + ' of ' + R.ng) + '</td></tr>' +
      '<tr><td>Sections read in the test-plan areas (not part of the estimate)</td><td>' + SR.r + ' of ' + SR.n + '</td></tr></tbody></table>' +
      '<p class="exwarn"><b>This does not predict whether you will pass.</b> It is a study-progress number this app works out from your own practice here: coverage times recent accuracy. You grade yourself, and the questions are the book&rsquo;s own (' + R.n + ' in all), not examination questions.</p></div>';
    if (R.next) h += '<p class="exnext"><b>Study next:</b> ' + esc(R.next.d.name) + ' (' + R.next.d.w + '% of the examination), ' + R.next.t + ' of ' + R.next.n + ' tried.</p><button type="button" class="btn qzgo" data-act="qzdom" data-d="' + R.next.j + '">Quiz this area</button>';
    h += '<h3 class="qzh">By test-plan area</h3><p class="rvnote">Tap an area for a 10-question quiz from the sections that 45.3 places in it. Items you have not tried come first.</p>';
    h += R.areas.map((x) => '<div class="prow"><button class="pitem" data-act="qzdom" data-d="' + x.j + '"><span class="n">' + x.d.w + '%</span><span class="pt"><b>' + esc(x.d.name) + '</b><small>' + x.n + ' practice item' + (x.n === 1 ? '' : 's') + ' in the book &middot; ' + x.t + ' tried' + (x.a ? ' &middot; ' + x.r + ' of ' + x.a + ' right' : '') + (SR.per[x.j] && SR.per[x.j].n ? ' &middot; ' + SR.per[x.j].r + ' of ' + SR.per[x.j].n + ' section' + (SR.per[x.j].n === 1 ? '' : 's') + ' read' : '') + (x.n < 20 ? '<br><em>Few practice items here: read the sections too.</em>' : '') + '</small></span></button></div>').join('');
    const m36 = BYID['s36'];
    if (m36 != null || m47 != null) h += '<p class="exmore">' + (m36 != null ? '<a href="' + chHash(m36, 'x36-3') + '" data-act="rvopen" data-ch="' + m36 + '" data-id="x36-3">Where each area lives (45.3)</a>' : '') + (m36 != null && m47 != null ? ' &middot; ' : '') + (m47 != null ? '<a href="' + chHash(m47) + '" data-act="rvopen" data-ch="' + m47 + '" data-id="s38">Item by item (Section 47)</a>' : '') + '</p>';
    h += '<p class="rvnote">For a rehearsal at the examination\u2019s pace, try <a href="#/quiz" data-go="quiz">timed practice</a> or the <a href="#/mock" data-go="mock">multiple-choice mock examination</a>.</p>';
    h += '<h3 class="qzh">About the examination</h3><ul class="exfacts">' +
      '<li>The Adult CCRN examination is a 3-hour test of 150 multiple-choice items. 125 are scored; the other 25 gather data on how items perform, for future examinations.<sup class="cite"><a href="#xref-1">1</a></sup></li>' +
      '<li>The current test plan applies to examinations taken on and after November 12, 2025: Clinical Judgment 80% and Professional Caring and Ethical Practice 20%, with the area weights shown above.<sup class="cite"><a href="#xref-1">1</a></sup></li>' +
      '<li>AACN updates its handbook. Check the current one before you test.' + (m45 != null ? ' <a href="' + chHash(m45, 'x36-1') + '" data-act="rvopen" data-ch="' + m45 + '" data-id="x36-1">Read more: 45.1</a>' : '') + '</li></ul>';
    h += '<p class="rvhow">How the estimate works: <em>coverage</em> is the share of the book&rsquo;s practice items you have tried in each test-plan area, weighted by that area&rsquo;s share of the examination. An item counts as tried once you grade it in Quiz or Review, or add it to Review. <em>Recent accuracy</em> is the share of your last ' + GR_MAX + ' grades that were Got it. The estimate is coverage times accuracy, from 0 to 100; under 40 is early, 40 to 69 building, 70 and up strong practice. Each item belongs to one area, by the table in 45.3; sections that table does not list (such as the Skills Lab, 32 to 41) count toward items tried but not toward an area. Tries are counted from this version of the app on. <em>Sections read</em> counts each section the test-plan table points to once you reach its end after at least ' + READ_SECS + ' seconds in it, or tap <em>Mark as read</em> under its title; it is shown to help you plan and does not change the estimate.</p>';
    h += '<h3 class="secrefhead">Source</h3><ol class="secreflist cites"><li id="xref-1">AACN Certification Corporation. CCRN Exam Handbook - Direct Care. AACN Certification Corporation; November 2026. https://www.aacn.org/-/media/aacn-website/certification/get-certified/handbooks/ccrnexamhandbook.pdf</li></ol>';
    page.innerHTML = '<div id="content" class="terms about review quiz exam">' + h + '</div><div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0';
  }
  // ---------- timed practice and the multiple-choice mock examination (build MQ0) ----------
  // Timed practice reuses the Quiz (the book's own Check yourself items, self-graded) with a clock at the exam's pace and
  // a by-area result. The mock examination is a separate engine for multiple-choice items from META.mcq (app-src/questions.py),
  // which is empty until the question builds (MQ1 onward); the engine is complete and tested with a test bank.
  // Clock rules: deadline arithmetic from Date.now (a background tab cannot slow it), Pause stops it and hides the question,
  // "Turn the clock off" removes the limit, and nothing ends by itself in timed practice. A mock examination submits itself when its
  // clock reaches zero unless it was started untimed.
  const tmLeft = (tm) => tm.allowed * 1000 - tm.acc - (tm.t0 ? Date.now() - tm.t0 : 0);
  const tmSpent = (tm) => tm.acc + (tm.t0 ? Date.now() - tm.t0 : 0);
  const tmFmt = (ms) => { const s = Math.max(0, Math.ceil(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(x).padStart(2, '0'); };
  const tmWord = (sec) => { const m = Math.floor(sec / 60), h = Math.floor(m / 60); return h ? h + ' h ' + (m % 60) + ' min' : m + ' min'; };
  function alloc(av, ws, n) {        // counts per area that sum to min(n, supply), as close to the examination weights as the supply allows
    const c = av.map(() => 0); let left = Math.min(n, av.reduce((s, x) => s + x, 0));
    while (left > 0) {
      const open = av.map((x, j) => j).filter((j) => c[j] < av[j]); if (!open.length) break;
      const wsum = open.reduce((s, j) => s + ws[j], 0); let given = 0;
      open.forEach((j) => { const g = Math.min(av[j] - c[j], Math.floor(left * ws[j] / wsum)); c[j] += g; given += g; });
      left -= given;
      if (!given) { const j = open.slice().sort((p, q) => (c[p] / ws[p]) - (c[q] / ws[q]) || p - q)[0]; c[j]++; left--; }
    }
    return c;
  }
  let tmInt = null;
  function tmNeeded() {
    return !!(qz && qz.tm && !qz.tm.paused && !qz.tm.off && !qz.tm.done) || !!(mk && mk.stage !== 'home' && mk.stage !== 'result' && !mk.tm.paused && !mk.tm.off);
  }
  function ensureTick() { if (!tmInt) tmInt = setInterval(clockTick, 1000); }
  function tmWarn(tm, left, el) {
    if (!el) return;
    if (left <= 60000 && !tm.w1 && tm.allowed > 300) { tm.w1 = 1; el.textContent = 'One minute left.'; }
    else if (left <= 300000 && !tm.w5 && tm.allowed > 900) { tm.w5 = 1; el.textContent = 'Five minutes left.'; }
  }
  document.addEventListener('visibilitychange', () => {   // B5: leaving the app pauses a running clock; Resume carries on
    if (!document.hidden) return;
    if (qz && qz.tm && !qz.tm.paused && !qz.tm.off && !qz.tm.done) { const tm = qz.tm; tm.acc += tm.t0 ? Date.now() - tm.t0 : 0; tm.t0 = null; tm.paused = true; if (location.hash === '#/quiz') renderQuiz(); }
    if (mk && mk.stage !== 'home' && mk.stage !== 'result' && !mk.tm.paused && !mk.tm.off) { const tm = mk.tm; tm.acc += tm.t0 ? Date.now() - tm.t0 : 0; tm.t0 = null; tm.paused = true; mkSave(); if (location.hash === '#/mock') renderMock(); }
  });
  function clockTick() {
    if (!tmNeeded()) { clearInterval(tmInt); tmInt = null; return; }
    if (qz && qz.tm && !qz.tm.paused && !qz.tm.off && !qz.tm.done) {
      const left = tmLeft(qz.tm), el = $('#qzClock'); if (el) el.textContent = tmFmt(left);
      tmWarn(qz.tm, left, $('#qzStat'));
      if (left <= 0 && !qz.tm.over) { qz.tm.over = true; if (qz.n < qz.items.length && location.hash === '#/quiz') renderQuiz(); }
    }
    if (mk && mk.stage !== 'home' && mk.stage !== 'result' && !mk.tm.paused && !mk.tm.off) {
      const left = tmLeft(mk.tm), el = $('#mkClock'); if (el) el.textContent = tmFmt(left);
      tmWarn(mk.tm, left, $('#mkStat'));
      if (left <= 0) mkSubmit(true);
    }
  }
  const K_SES = 'bref.sessions', SES_MAX = 20, SEC_PER = 72, K_RUN = 'bref.mockrun';
  let SES = store.get(K_SES, []); if (!Array.isArray(SES)) SES = [];
  function sesAdd(e) { SES.push(e); if (SES.length > SES_MAX) SES = SES.slice(-SES_MAX); store.set(K_SES, SES); }
  const KIND = { timed: 'Timed practice', mock: 'Mock examination', full: 'Full mock examination' };
  function sesList() {
    if (!SES.length) return '';
    return '<h3 class="qzh">Your recent timed sets</h3><ul class="seslist">' + SES.slice(-5).reverse().map((s) =>
      '<li><b>' + esc(new Date(s.t).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })) + '</b> ' + esc(KIND[s.kind] || 'Practice') + ', ' + s.n + ' item' + (s.n === 1 ? '' : 's') + ': <b>' + s.right + '</b> right (' + (s.n ? Math.round(100 * s.right / s.n) : 0) + '%), ' + tmFmt(s.secs * 1000) + ' of ' + tmFmt(s.allowed * 1000) + '</li>').join('') + '</ul>';
  }
  function areaTable(areas) {         // areas: { index or -1: {r, t} } or [[r, t], ...] per test-plan area
    const bp = bpIndex(), rows = [];
    const get = (j) => Array.isArray(areas) ? (areas[j] ? { r: areas[j][0], t: areas[j][1] } : null) : areas[j];
    bp.forEach((d, j) => { const a = get(j); if (a && a.t) rows.push('<tr><th scope="row">' + esc(d.name) + ' (' + d.w + '%)</th><td>' + a.r + ' of ' + a.t + '</td><td>' + Math.round(100 * a.r / a.t) + '%</td></tr>'); });
    const o = !Array.isArray(areas) && areas[-1]; if (o && o.t) rows.push('<tr><th scope="row">Other sections</th><td>' + o.r + ' of ' + o.t + '</td><td>' + Math.round(100 * o.r / o.t) + '%</td></tr>');
    return rows.length ? '<table class="qztab"><caption class="sr">Right answers by test-plan area</caption><thead><tr><th scope="col">Test-plan area</th><th scope="col">Right</th><th scope="col">Share</th></tr></thead><tbody>' + rows.join('') + '</tbody></table>' : '';
  }
  // ----- timed practice -----
  function timedPool(n) {
    const all = qzIndex(), bp = bpIndex(), by = bp.map(() => []), rest = [];
    all.forEach((y) => { const j = areaOf(y.k); (j >= 0 ? by[j] : rest).push(y); });
    const first = (a) => shuffle(a.filter((y) => !tried(y.k))).concat(shuffle(a.filter((y) => tried(y.k))));
    const c = alloc(by.map((a) => a.length), bp.map((d) => d.w), n);
    let pool = []; by.forEach((a, j) => { pool = pool.concat(first(a).slice(0, c[j])); });
    if (pool.length < n) pool = pool.concat(first(rest).slice(0, n - pool.length));
    return shuffle(pool);
  }
  function qzStartTimed(n) {
    const pool = timedPool(n); if (!pool.length) { toast('No questions to ask yet.'); return; }
    qz = { mode: 'timed', ci: null, cnt: n, items: pool.map((y) => ({ k: y.k, ch: CH[y.ci].id })), n: 0, show: false, res: [], tm: { allowed: pool.length * SEC_PER, acc: 0, t0: Date.now(), paused: false, off: false, over: false } };
    ensureTick(); renderQuiz(); window.scrollTo(0, 0);
  }
  function tmBar(tm, pre, pauseAct, offAct) {
    return '<div class="tmbar ui"><span class="tmclock">' + (tm.off ? 'Clock off' : '<span id="' + pre + 'Clock" role="timer" aria-label="Time left">' + tmFmt(tmLeft(tm)) + '</span> left') + '</span>' +
      '<button type="button" class="btn alt" data-act="' + pauseAct + '">' + (tm.paused ? 'Resume' : 'Pause') + '</button>' +
      (tm.off ? '' : '<button type="button" class="txt" data-act="' + offAct + '">Turn the clock off</button>') + '</div>' +
      (tm.over && !tm.off && pre === 'qz' ? '<p class="exwarn tmover" role="status"><b>Time is up.</b> Finish now with End quiz below, or keep going with the clock off.</p>' : '') +
      '<p class="fine tmstat" id="' + pre + 'Stat" role="status" aria-live="polite"></p>';
  }
  function qzFinish() {              // once per timed quiz: the time used, the by-area counts, and the saved set
    if (!qz || !qz.tm || qz.saved) return; qz.saved = true;
    const tm = qz.tm; tm.spent = tmSpent(tm); tm.t0 = null; tm.done = true;
    const areas = {};
    qz.items.slice(0, qz.res.length).forEach((it, k) => { const j = areaOf(it.k), a = areas[j] || (areas[j] = { r: 0, t: 0 }); a.t++; if (qz.res[k]) a.r++; });
    qz.areas = areas;
    sesAdd({ t: Date.now(), kind: 'timed', n: qz.res.length, right: qz.res.filter(Boolean).length, secs: Math.round(tm.spent / 1000), allowed: tm.allowed, areas: bpIndex().map((d, j) => areas[j] ? [areas[j].r, areas[j].t] : [0, 0]) });
  }
  function tmResult() {
    const tm = qz.tm, got = qz.res.length, avg = got ? Math.round(tm.spent / 1000 / got) : 0;
    return '<p class="tmres">Time: <b>' + tmFmt(tm.spent) + '</b> of ' + tmFmt(tm.allowed * 1000) + (got ? '. About <b>' + avg + '</b> seconds an item; the examination allows ' + SEC_PER + '.' : '.') + (qz.cnt > got ? ' ' + (qz.cnt - got) + ' not reached.' : '') + '</p>' + areaTable(qz.areas);
  }
  // ----- the multiple-choice engine -----
  const mqOk = (q) => q && typeof q.id === 'string' && Number.isInteger(q.a) && typeof q.s === 'string' && Array.isArray(q.o) && q.o.length === 4 && q.o.every((x) => typeof x === 'string') && Number.isInteger(q.k) && q.k >= 0 && q.k < 4 && typeof q.r === 'string';
  const MQ = (META.mcq || []).filter(mqOk), MQBY = {}; MQ.forEach((q) => { MQBY[q.id] = q; });
  const MQFIG = META.mqfig || {}, MQCASE = META.mqcase || {}, MQCN = {};   // drawn strips and waveforms; linked cases
  MQ.forEach((q) => { if (q.cs) MQCN[q.cs] = (MQCN[q.cs] || 0) + 1; });
  const K_LVL = 'bref.mklvl', LVLS = [[1, 'All levels'], [2, 'Levels 2 and 3'], [3, 'Level 3 only']];
  let mkLvl = [1, 2, 3].includes(store.get(K_LVL, 1)) ? store.get(K_LVL, 1) : 1;
  const mqFigHtml = (q) => q.fig && MQFIG[q.fig] ? '<div class="mkfig" role="img" aria-label="' + esc(q.fa || 'Figure') + '">' + MQFIG[q.fig] + '</div>' : '';
  const mqCaseHtml = (q) => { const c = q.cs && MQCASE[q.cs]; return c ? '<div class="mkcase"><p class="mkcaseh"><b>Case: ' + esc(c.t) + '</b> &middot; question ' + q.cn + ' of ' + MQCN[q.cs] + '</p><p>' + esc(c.lead).replace(/\n+/g, '<br>') + '</p></div>' : ''; };
  const LET = ['A', 'B', 'C', 'D'];
  let mk = null;                     // the run in progress, or the result being shown; saved in bref.mockrun (this device only, not in backups)
  function mkClear() { mk = null; try { localStorage.removeItem(K_RUN); } catch (e) {} }
  function mkSave() { if (mk) { mk.ts = Date.now(); store.set(K_RUN, mk); } }
  function mkLoad() {
    if (mk) return mk;
    const r = store.get(K_RUN, null);
    if (!r || typeof r !== 'object' || !Array.isArray(r.ids) || !r.ids.length || !r.tm || r.ids.some((id) => !MQBY[id])) { if (r) mkClear(); return null; }
    if (r.stage !== 'result' && r.tm.t0) { r.tm.acc += Math.max(0, (r.ts || Date.now()) - r.tm.t0); r.tm.t0 = null; r.tm.paused = true; }   // a reopened app resumes paused
    r.ans = r.ans || {}; r.flag = r.flag || {}; r.i = Math.max(0, Math.min(r.ids.length - 1, +r.i || 0));
    mk = r; return mk;
  }
  const mkBlue = () => { const bp = bpIndex(); return alloc(bp.map(() => 1e6), bp.map((d) => d.w), 150); };
  // Units: a single item, or every item of one linked case (kept together and in order). A case's level is its highest.
  function mkUnits(lvl) {
    const cases = {}, units = [];
    MQ.forEach((q) => { if (q.cs) (cases[q.cs] = cases[q.cs] || []).push(q); else units.push([q]); });
    Object.keys(cases).forEach((k) => units.push(cases[k].sort((x, y) => x.cn - y.cn)));
    return units.filter((u) => Math.max.apply(null, u.map((q) => q.d || 1)) >= lvl);
  }
  const mkHave = (lvl) => { const bp = bpIndex(), have = bp.map(() => 0); mkUnits(lvl).forEach((u) => { if (have[u[0].a] != null) have[u[0].a] += u.length; }); return have; };
  function mkPool(n, lvl) {
    const bp = bpIndex(), by = bp.map(() => []);
    mkUnits(lvl || 1).forEach((u) => { if (by[u[0].a]) by[u[0].a].push(u); });
    const seen = (u) => u.some((q) => TRY['mq.' + q.id]);
    const first = (a) => shuffle(a.filter((u) => !seen(u))).concat(shuffle(a.filter(seen)));
    const c = alloc(by.map((a) => a.reduce((x, u) => x + u.length, 0)), bp.map((d) => d.w), n);
    let units = [];
    by.forEach((a, j) => {          // fill each area to its count; a case goes in only if it fits, singles fill the rest
      let left = c[j]; const got = [], rest = [];
      first(a).forEach((u) => { if (u.length <= left) { got.push(u); left -= u.length; } else rest.push(u); });
      units = units.concat(got);
    });
    return [].concat.apply([], shuffle(units));
  }
  function mkStart(n, full, untimed) {
    const pool = mkPool(n, mkLvl); if (!pool.length) { toast('There are no multiple-choice questions to ask yet.'); return; }
    mk = { kind: full ? 'full' : 'set', ids: pool.map((q) => q.id), ans: {}, flag: {}, i: 0, stage: 'run', filt: 'all', confirm: null,
      tm: { allowed: full ? 10800 : pool.length * SEC_PER, acc: 0, t0: Date.now(), paused: false, off: !!untimed, over: false } };
    mkSave(); ensureTick(); renderMock(); window.scrollTo(0, 0);
  }
  const mkCounts = () => ({ a: mk.ids.filter((id) => mk.ans[id] != null).length, f: mk.ids.filter((id) => mk.flag[id]).length });
  const mkStatText = () => { const c = mkCounts(); return 'Item <b>' + (mk.i + 1) + '</b> of ' + mk.ids.length + ' &middot; <b>' + c.a + '</b> answered &middot; <b>' + c.f + '</b> flagged'; };
  function mkHome() {
    let h = '<p>Practice with multiple-choice questions written for this guide: one best answer from four, no hints, a clock, and a score by test-plan area. After you submit you see the best answer, the reasoning, why each other choice is wrong, and the source. Anything you miss goes to <a href="#/review" data-go="review">Review</a>. The scores are practice numbers, not examination questions and not a prediction of passing.</p>';
    if (!MQ.length) return h + '<div class="rvempty"><p><b>No multiple-choice questions in this version yet.</b></p><p>The mock examination is built and ready. Questions are added in later updates, and this page will offer a 150-item, 3-hour practice examination and shorter sets once the bank is big enough. Until then, <a href="#/quiz" data-go="quiz">timed practice in Quiz</a> uses the book&rsquo;s own questions at the examination&rsquo;s pace.</p></div>';
    const bp = bpIndex(), have = mkHave(mkLvl), need = mkBlue(), full = need.every((x, j) => have[j] >= x), nl = have.reduce((x, y) => x + y, 0);
    h += '<h3 class="qzh">Level</h3><p>Level 1 asks you to recall a fact, level 2 to apply it to a patient, level 3 to weigh several findings and choose the priority or the next step. A linked case counts at its hardest question. Your choice applies to the full examination and the short sets.</p><div class="mkfilt mklvl ui" role="group" aria-label="Level">' +
      LVLS.map((l) => '<button type="button" class="btn alt" data-act="mklvl" data-l="' + l[0] + '" aria-pressed="' + (mkLvl === l[0]) + '">' + l[1] + '<small>' + mkHave(l[0]).reduce((x, y) => x + y, 0) + ' questions</small></button>').join('') + '</div>';
    h += '<h3 class="qzh">What is in the bank</h3><table class="qztab"><caption class="sr">Multiple-choice questions by test-plan area</caption><thead><tr><th scope="col">Test-plan area</th><th scope="col">Questions</th><th scope="col">In a full examination</th></tr></thead><tbody>' +
      bp.map((d, j) => '<tr><th scope="row">' + esc(d.name) + ' (' + d.w + '%)</th><td>' + have[j] + '</td><td>' + need[j] + '</td></tr>').join('') + '</tbody></table>';
    h += '<p class="fine"><label class="mkuntimed"><input type="checkbox" id="mkUntimed"> <span>Start without the clock</span></label></p>';
    h += '<div class="qzacts ui">' + (full ? '<button type="button" class="btn" data-act="mkfull">Full practice examination<small>150 items, 3 hours</small></button>' : '') +
      [10, 25, 50].filter((n) => nl >= n).map((n) => '<button type="button" class="btn' + (full || n > 10 ? ' alt' : '') + '" data-act="mkstart" data-n="' + n + '">' + n + ' items<small>' + tmWord(n * SEC_PER) + '</small></button>').join('') + '</div>';
    if (!full) h += '<p class="rvnote">A full practice examination needs at least ' + need.join(', ') + ' questions in the areas above (the examination&rsquo;s mix of 150). ' + (mkLvl > 1 ? 'At this level the bank has ' + nl + '; choose All levels for a full examination.' : 'The bank has ' + MQ.length + ' in all.') + '</p>';
    return h + '<p class="rvhow">Short sets take items in proportion to the examination weights, and ones you have not seen come first. The questions of a linked case stay together and in order. You can pause, flag items to come back to, and review every answer before you submit. Leaving this page does not stop the clock; use Pause. Your run is saved on this device, and a reopened app resumes paused.</p>' + sesList();
  }
  function mkRun() {
    const m = mk, q = MQBY[m.ids[m.i]], tm = m.tm, n = m.ids.length;
    let h = tmBar(tm, 'mk', 'mkpause', 'mkclockoff') + '<p class="rvstat" id="mkCount">' + mkStatText() + '</p>';
    if (tm.paused) return h + '<div class="rvempty"><p><b>Paused.</b> The clock is stopped and the question is hidden. Tap Resume to carry on.</p></div>';
    const a = m.ans[q.id];
    h += mqCaseHtml(q) + mqFigHtml(q) + '<fieldset class="mkopts"><legend id="mkStem" tabindex="-1" class="mkstem">' + esc(q.s).replace(/\n+/g, '<br>') + '</legend>' +
      q.o.map((o, j) => '<label class="mkopt"><input type="radio" name="mkopt" value="' + j + '"' + (a === j ? ' checked' : '') + '><span><b>' + LET[j] + '.</b> ' + esc(o) + '</span></label>').join('') + '</fieldset>';
    h += '<div class="qzacts ui"><button type="button" class="btn alt" data-act="mkgo" data-i="' + (m.i - 1) + '"' + (m.i ? '' : ' disabled') + '>Previous</button>' +
      '<button type="button" class="btn alt" data-act="mkgo" data-i="' + (m.i + 1) + '"' + (m.i < n - 1 ? '' : ' disabled') + '>Next</button>' +
      '<button type="button" class="btn alt" data-act="mkflag" aria-pressed="' + (m.flag[q.id] ? 'true' : 'false') + '">' + (m.flag[q.id] ? 'Flagged for review' : 'Flag for review') + '</button>' +
      '<button type="button" class="btn" data-act="mkreview">Review screen</button></div>';
    return h;
  }
  function mkReviewScreen() {
    const m = mk, c = mkCounts(), un = m.ids.length - c.a;
    let h = tmBar(m.tm, 'mk', 'mkpause', 'mkclockoff') + '<h3 class="qzh">Review your answers</h3><p class="rvstat" id="mkCount"><b>' + c.a + '</b> answered &middot; <b>' + un + '</b> not answered &middot; <b>' + c.f + '</b> flagged</p>';
    if (m.tm.paused) return h + '<div class="rvempty"><p><b>Paused.</b> Tap Resume to carry on.</p></div>';
    h += '<div class="mkfilt ui" role="group" aria-label="Show">' + [['all', 'All'], ['un', 'Not answered'], ['fl', 'Flagged']].map((f) => '<button type="button" class="btn alt" data-act="mkfilt" data-f="' + f[0] + '" aria-pressed="' + (m.filt === f[0]) + '">' + f[1] + '</button>').join('') + '</div>';
    h += '<div class="mkgrid ui">' + m.ids.map((id, k) => ({ id: id, k: k })).filter((x) => m.filt === 'all' || (m.filt === 'un' && m.ans[x.id] == null) || (m.filt === 'fl' && m.flag[x.id])).map((x) => {
      return '<button type="button" class="mkcell" data-act="mkgo" data-i="' + x.k + '"><span class="sr">Item </span><b>' + (x.k + 1) + '</b><small>' + (m.ans[x.id] != null ? 'Answered' : 'Not answered') + (m.flag[x.id] ? ' &middot; Flagged' : '') + '</small></button>';
    }).join('') + '</div>';
    if (m.confirm === 'submit') h += '<div class="exbox mkconf" role="group" aria-labelledby="mkConfH"><h3 id="mkConfH" tabindex="-1">Submit the examination?</h3><p>' + (un ? '<b>' + un + '</b> item' + (un === 1 ? ' is' : 's are') + ' not answered and count as missed. ' : 'Every item is answered. ') + 'You cannot change answers after you submit.</p><div class="qzacts ui"><button type="button" class="btn" data-act="mksubmit2">Submit now</button><button type="button" class="btn alt" data-act="mkcancelconf">Keep working</button></div></div>';
    else if (m.confirm === 'quit') h += '<div class="exbox mkconf" role="group" aria-labelledby="mkConfH"><h3 id="mkConfH" tabindex="-1">Quit without scoring?</h3><p>Your answers will be discarded and nothing is saved.</p><div class="qzacts ui"><button type="button" class="btn danger" data-act="mkquit2">Quit and discard</button><button type="button" class="btn alt" data-act="mkcancelconf">Keep working</button></div></div>';
    else h += '<div class="qzacts ui"><button type="button" class="btn alt" data-act="mkgo" data-i="' + m.i + '">Back to item ' + (m.i + 1) + '</button><button type="button" class="btn" data-act="mksubmit">Submit examination</button><button type="button" class="btn alt" data-act="mkquit">Quit without scoring</button></div>';
    return h;
  }
  function mkSubmit(auto) {
    const m = mk; if (!m || m.stage === 'result') return;
    const bp = bpIndex(), areas = bp.map(() => [0, 0]), per = []; let right = 0, un = 0, toRev = 0;
    m.ids.forEach((id) => {
      const q = MQBY[id], a = m.ans[id], ok = a === q.k;
      per.push(a == null ? 'u' : ok ? 'r' : 'w'); if (a == null) un++; if (ok) right++;
      if (areas[q.a]) { areas[q.a][1]++; if (ok) areas[q.a][0]++; }
      if (a != null) { const x = TRY['mq.' + id] || (TRY['mq.' + id] = { a: 0, r: 0 }); x.a++; if (ok) x.r++; x.d = today(); }
      if (!ok && !inRev('mq.' + id)) { const pl = place(q.sub); if (pl) { REV.push({ k: 'mq.' + id, ch: CH[pl.i].id, box: 1, due: today() + RV_DAYS[0], add: Date.now() }); toRev++; } }
    });
    store.set(K_TRY, TRY); if (toRev) saveRev();
    const tm = m.tm; tm.spent = tmSpent(tm); tm.t0 = null; tm.done = true;
    m.res = { right: right, n: m.ids.length, un: un, per: per, areas: areas, secs: Math.round(tm.spent / 1000), auto: !!auto, toRev: toRev };
    m.stage = 'result'; m.confirm = null; m.rf = 'all';
    sesAdd({ t: Date.now(), kind: m.kind === 'full' ? 'full' : 'mock', n: m.ids.length, right: right, secs: m.res.secs, allowed: tm.allowed, areas: areas });
    mkSave(); if (location.hash === '#/mock') { renderMock(); window.scrollTo(0, 0); } else toast('Your mock examination was submitted when the time ran out. Open Mock examination to see the result.');
  }
  const mqQHtml = (q) => mqCaseHtml(q) + mqFigHtml(q) + '<p>' + esc(q.s).replace(/\n+/g, '<br>') + '</p><ol class="mkol" type="A">' + q.o.map((o) => '<li>' + esc(o) + '</li>').join('') + '</ol>';
  const mqAHtml = (q) => '<p><b>Best answer: ' + LET[q.k] + '.</b> ' + esc(q.o[q.k]) + '</p><p>' + esc(q.r) + '</p>';
  function mkResult() {
    const m = mk, r = m.res, bp = bpIndex(), pc = r.n ? Math.round(100 * r.right / r.n) : 0, tm = m.tm;
    let h = '<p class="exscore"><b>' + r.right + '</b> of ' + r.n + ' <span>(' + pc + '%)</span></p>' +
      (r.auto ? '<p class="exwarn" role="status"><b>The time ran out,</b> so the examination was submitted. Items not answered count as missed.</p>' : '') +
      '<p class="tmres">Time: <b>' + tmFmt(tm.spent) + '</b>' + (tm.off ? ' (started without a clock)' : ' of ' + tmFmt(tm.allowed * 1000)) + '. ' + (r.un ? r.un + ' not answered. ' : '') + (r.toRev ? r.toRev + ' missed item' + (r.toRev === 1 ? '' : 's') + ' went to Review.' : '') + '</p>' +
      '<p class="exwarn"><b>This is a practice score, not a prediction.</b> It does not change your readiness estimate, and these are not examination questions.</p>' + areaTable(r.areas);
    h += '<div class="qzacts ui"><button type="button" class="btn alt" data-act="mkresfilt" aria-pressed="' + (m.rf === 'miss') + '">' + (m.rf === 'miss' ? 'Showing missed and unanswered' : 'Show only missed and unanswered') + '</button>' +
      (r.right < r.n ? '<button type="button" class="btn" data-go="review">Open Review</button>' : '') + '<button type="button" class="btn alt" data-act="mkagain">Another examination</button></div>';
    h += '<h3 class="qzh">Every item</h3>' + m.ids.map((id, k) => {
      const q = MQBY[id], st = r.per[k]; if (m.rf === 'miss' && st === 'r') return '';
      const mine = m.ans[id], pl = place(q.sub), d = bp[q.a];
      return '<div class="rvcard mkres"><p class="rvsrc">Item ' + (k + 1) + (d ? ' &middot; ' + esc(d.name) : '') + ' &middot; <b>' + (st === 'r' ? 'Right' : st === 'w' ? 'Missed' : 'Not answered') + '</b></p>' +
        '<div class="rvq">' + mqQHtml(q) + '</div><p>Your answer: <b>' + (mine == null ? 'none' : LET[mine] + '. ' + esc(q.o[mine])) + '</b></p><div class="rvans">' + mqAHtml(q) +
        (Array.isArray(q.w) && q.w.length === 4 ? '<ul class="mkwhy">' + q.w.map((x, j) => x ? '<li><b>' + LET[j] + '.</b> ' + esc(x) + '</li>' : '').join('') + '</ul>' : '') +
        (q.c ? '<p class="fine">Source: ' + esc(q.c) + '</p>' : '') + '</div>' +
        (pl ? '<p class="rvmeta"><a href="' + chHash(pl.i, q.sub) + '" data-act="rvopen" data-ch="' + pl.i + '" data-id="' + esc(q.sub) + '">Open in the book</a></p>' : '') + '</div>';
    }).join('');
    return h;
  }
  function renderMock() {
    cur = -1;
    $('#bartitle').textContent = 'Mock examination'; document.title = 'Mock examination | Bedside Ref';
    const m = mkLoad(); let h = '<h2><span class="h2ttl">Multiple-choice mock examination</span></h2>';
    h += !m ? mkHome() : m.stage === 'run' ? mkRun() : m.stage === 'review' ? mkReviewScreen() : mkResult();
    page.innerHTML = '<div id="content" class="terms about review quiz mock">' + h + '</div><div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0';
    if (m && m.stage !== 'result' && !m.tm.done) ensureTick();
  }
  const mkFocus = (sel) => setTimeout(() => { const e = $(sel, page); if (e) e.focus(); }, 30);
  function mqAct(k, act) {
    if (k === 'qztimed') { qzStartTimed(+act.dataset.n); return; }
    if (k === 'qzpause' && qz && qz.tm) { const tm = qz.tm; if (tm.paused) { tm.paused = false; tm.t0 = Date.now(); ensureTick(); } else { tm.acc += tm.t0 ? Date.now() - tm.t0 : 0; tm.t0 = null; tm.paused = true; } renderQuiz(); mkFocus('[data-act="qzpause"]'); return; }
    if (k === 'qzclockoff' && qz && qz.tm) { qz.tm.off = true; qz.tm.over = false; renderQuiz(); return; }
    if (k === 'mkfull') { mkStart(150, true, ($('#mkUntimed') || {}).checked); return; }
    if (k === 'mkstart') { mkStart(+act.dataset.n, false, ($('#mkUntimed') || {}).checked); return; }
    if (k === 'mklvl') { const u = ($('#mkUntimed') || {}).checked; mkLvl = +act.dataset.l; store.set(K_LVL, mkLvl); renderMock(); const c = $('#mkUntimed'); if (c) c.checked = u; mkFocus('[data-act="mklvl"][data-l="' + mkLvl + '"]'); return; }
    const m = mk || mkLoad(); if (!m) { renderMock(); return; }
    if (k === 'mkpause') { const tm = m.tm; if (tm.paused) { tm.paused = false; tm.t0 = Date.now(); ensureTick(); } else { tm.acc += tm.t0 ? Date.now() - tm.t0 : 0; tm.t0 = null; tm.paused = true; } mkSave(); renderMock(); mkFocus('[data-act="mkpause"]'); }
    else if (k === 'mkclockoff') { m.tm.off = true; mkSave(); renderMock(); }
    else if (k === 'mkflag') { const id = m.ids[m.i]; if (m.flag[id]) delete m.flag[id]; else m.flag[id] = 1; mkSave(); renderMock(); mkFocus('[data-act="mkflag"]'); }
    else if (k === 'mkgo') { const i = +act.dataset.i; if (i >= 0 && i < m.ids.length) { m.i = i; m.stage = 'run'; m.confirm = null; mkSave(); renderMock(); window.scrollTo(0, 0); mkFocus('#mkStem'); } }
    else if (k === 'mkreview') { m.stage = 'review'; m.confirm = null; mkSave(); renderMock(); window.scrollTo(0, 0); }
    else if (k === 'mkfilt') { m.filt = act.dataset.f; mkSave(); renderMock(); mkFocus('[data-f="' + m.filt + '"]'); }
    else if (k === 'mksubmit') { m.confirm = 'submit'; renderMock(); mkFocus('#mkConfH'); { const c = $('#mkConfH'); if (c) c.scrollIntoView({ block: 'center' }); } }
    else if (k === 'mkquit') { m.confirm = 'quit'; renderMock(); mkFocus('#mkConfH'); { const c = $('#mkConfH'); if (c) c.scrollIntoView({ block: 'center' }); } }
    else if (k === 'mkcancelconf') { m.confirm = null; renderMock(); mkFocus('[data-act="mksubmit"]'); }
    else if (k === 'mksubmit2') mkSubmit(false);
    else if (k === 'mkquit2') { mkClear(); renderMock(); window.scrollTo(0, 0); }
    else if (k === 'mkresfilt') { m.rf = m.rf === 'miss' ? 'all' : 'miss'; mkSave(); renderMock(); mkFocus('[data-act="mkresfilt"]'); }
    else if (k === 'mkagain') { mkClear(); renderMock(); window.scrollTo(0, 0); }
  }
  page.addEventListener('change', (e) => {
    if (e.target.name !== 'mkopt' || !mk || mk.stage !== 'run') return;
    mk.ans[mk.ids[mk.i]] = +e.target.value; mkSave();
    const c = $('#mkCount'); if (c) c.innerHTML = mkStatText();
  });
  // ---------- My unit (#/unit, build U3): the reader's own notes about their unit; nothing here comes from the book ----------
  const UNIT_F = [['name', 'Unit name', 1, 'The unit you work on'],
    ['type', 'Unit type', 1, 'For example: medical ICU, cardiac ICU, neuro ICU'],
    ['phones', 'Phone numbers and extensions', 4, 'Charge nurse, pharmacy, lab, respiratory therapy, the response team'],
    ['where', 'Where things are', 4, 'Emergency cart, supplies, medication cabinet, the blood gas analyzer'],
    ['policies', 'Policies to look up here', 5, 'Practices the book marks as varying between hospitals, and what your unit does'],
    ['other', 'Other notes', 4, '']];
  const unitGet = () => { const u = store.get(K_UNIT, {}); return u && typeof u === 'object' && !Array.isArray(u) ? u : {}; };
  const unitName = () => String(unitGet().name || '').trim().slice(0, 60);
  const unitType = () => String(unitGet().type || '').trim().slice(0, 60);
  const unitLabel = () => { const n = unitName(), t = unitType(); return n && t ? n + ' (' + t + ')' : n || t; };
  // The unit name and type you enter appear beside every Institutional variation tag (a .ui link to My unit; no clinical text).
  function unitTags(root) {
    $$('.ivunit', root).forEach((x) => x.remove());
    const lab = unitLabel(); if (!lab) return;
    $$('.ivatag', root).forEach((t) => {
      const a = document.createElement('a'); a.className = 'ivunit ui'; a.href = '#/unit'; a.dataset.go = 'unit';
      a.textContent = 'Your unit: ' + lab; a.setAttribute('aria-label', 'Your unit: ' + lab + '. Open My unit notes.');
      t.after(a);
    });
  }
  function unitRefresh() {       // after the unit changes: the tags in the book on screen and the Home button
    unitTags(page);
    const hm = cur < 0 && $('.home', page); if (hm) renderPearl(hm);
  }
  function renderUnit() {
    cur = -1;
    $('#bartitle').textContent = 'My unit'; document.title = 'My unit | Bedside Ref';
    const u = unitGet();
    let h = '<h2><span class="h2ttl">My unit</span></h2>' +
      '<p class="rvnote">Your own notes about the unit you work on: phone numbers, where things are, and the policies to look up there. They are saved on this device as you type and included in <em>Back up</em>. Nothing here is checked or reviewed by anyone.</p>' +
      '<p class="rvnote">The unit name and type you enter show on Home and as a small link beside every Institutional variation tag in the book, to remind you to check your own unit&rsquo;s policy.</p>' +
      '<p class="exwarn"><b>Never put patient-identifying information here.</b> Your unit&rsquo;s policies and your preceptor or educator come first.</p><div class="unitf ui">';
    UNIT_F.forEach((f) => {
      const v = esc(u[f[0]] || ''), ph = f[3] ? ' placeholder="' + esc(f[3]) + '"' : '';
      h += '<label for="unit-' + f[0] + '">' + esc(f[1]) + '</label>' + (f[2] === 1 ? '<input id="unit-' + f[0] + '" data-unit="' + f[0] + '" type="text" maxlength="60" autocomplete="off" value="' + v + '"' + ph + '>'
        : '<textarea id="unit-' + f[0] + '" data-unit="' + f[0] + '" rows="' + f[2] + '" maxlength="4000"' + ph + '>' + v + '</textarea>');
    });
    h += '</div><p class="exfine" id="unitSaved" role="status" aria-live="polite"></p>' +
      '<div class="btnrow"><button type="button" class="btn alt" data-act="unitclear">Clear all</button></div>';
    page.innerHTML = '<div id="content" class="terms about review unit">' + h + '</div><div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0'; window.scrollTo(0, 0);
  }
  let unitT = 0;
  document.addEventListener('input', (e) => {
    const f = e.target.closest && e.target.closest('[data-unit]'); if (!f) return;
    const u = unitGet(); u[f.dataset.unit] = f.value; const ok = store.set(K_UNIT, u); clearTimeout(unitT);   // saved at once, so nothing is lost on leaving
    if (f.dataset.unit === 'name' || f.dataset.unit === 'type') unitRefresh();
    unitT = setTimeout(() => { const s = $('#unitSaved'); if (s) s.textContent = ok ? 'Saved on this device.' : 'Could not save. Storage may be full or blocked.'; }, 400);
  });
  // ---------- scenario self-checks (#/scenarios, build F10): a list of the book's own scenario cards ----------
  // Rows come from qzIndex (label and question copied from the card); a row opens the card in the book (id rv-<key>,
  // set by addReview), where the answer stays hidden until Show answer. Status comes from Quiz and Review grades.
  function renderScen(scrollY) {
    cur = -1;
    $('#bartitle').textContent = 'Scenario self-checks'; document.title = 'Scenario self-checks | Bedside Ref';
    const sc = qzIndex().filter((y) => y.sc), groups = [];
    sc.forEach((y) => { let g = groups[groups.length - 1]; if (!g || g.sub !== y.sub) groups.push(g = { sub: y.sub, ci: y.ci, items: [] }); g.items.push(y); });
    let h = '<h2><span class="h2ttl">Scenario self-checks</span></h2>' +
      '<p>' + sc.length + ' short bedside cases from the book, each with a question and a hidden answer. Tap a case to open it in the book, think it through, then tap <em>Show answer</em>. Or practice them as a quiz, 10 at a time; anything you miss goes to <a href="#/review" data-go="review">Review</a>.</p>' +
      (sc.length ? '<button type="button" class="btn qzgo" data-act="qzscen">Scenario quiz</button>' : '');
    groups.forEach((g) => {
      const c = CH[g.ci], x = (c.subs || []).find((z) => z.id === g.sub);
      h += '<h3 class="qzh">' + esc(x ? (x.num ? x.num + ' ' : '') + x.t : c.title) + '</h3><p class="scsub">' + esc(label(c)) + '</p>';
      h += g.items.map((y) => {
        const m = /^Scenario\s+(\d+)\s*[·\-:]\s*(.*)$/.exec(y.lab) || [null, '', y.lab], t = TRY[y.k];
        const st = inRev(y.k) ? 'In Review' : t ? t.r + ' of ' + t.a + ' right' : 'Not tried yet';
        return '<div class="prow"><button class="pitem" data-act="rvopen" data-ch="' + y.ci + '" data-id="rv-' + esc(y.k) + '"><span class="n">' + (m[1] ? esc(m[1]) : '&bull;') + '</span><span class="pt"><b>' + esc(m[2] || y.lab) + '</b><small>' + esc(y.q) + '<br>' + esc(st) + '</small></span></button></div>';
      }).join('');
    });
    h += '<p class="rvhow">The cases and answers are the book&rsquo;s own, with sources in their sections. &ldquo;Right&rdquo; counts your own grades in Quiz and Review on this device.</p>';
    page.innerHTML = '<div id="content" class="terms about review quiz scen">' + h + '</div><div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0';
    if (typeof scrollY === 'number') requestAnimationFrame(() => window.scrollTo(0, scrollY)); else window.scrollTo(0, 0);
  }
  // ---------- Quick versus Deep: Quick hides the running prose and keeps headings, tables, boxes, lists, ----------
  // Check yourself, scenarios and sources. Nothing is rewritten: each hidden stretch gets a .ui "Show text" button,
  // so the text (and every search and highlight offset) is unchanged.
  let qrun = 0;
  const QLBL = (open, n) => open ? 'Hide text' : 'Show text (' + n + (n === 1 ? ' paragraph)' : ' paragraphs)');
  function hideable(el) {
    if (el.tagName !== 'P' || el.className) return false;
    const par = el.parentNode;
    if (!par || !(par.tagName === 'SECTION' || (par.classList && par.classList.contains('keeptogether')))) return false;
    return !el.querySelector('img,svg,table,figure');
  }
  function addQuick(sec, i) {
    if (CH[i].kind !== 'sec') return;
    const runs = [];
    [sec].concat($$('.keeptogether', sec)).forEach((par) => {
      let run = null;
      Array.from(par.children).forEach((el) => {
        if (hideable(el)) { if (!run) { run = []; runs.push(run); } run.push(el); } else run = null;
      });
    });
    runs.forEach((r) => {
      const id = 'q' + (++qrun);
      r.forEach((el) => { el.classList.add('qx'); el.dataset.qr = id; });
      const b = document.createElement('button'); b.type = 'button'; b.className = 'qbtn ui'; b.dataset.qr = id;
      b.setAttribute('aria-expanded', 'false'); b.dataset.n = r.length; b.textContent = QLBL(false, r.length);
      r[0].parentNode.insertBefore(b, r[0]);
    });
  }
  function setRun(btn, open) {
    if (!btn) return;
    $$('.qx[data-qr="' + btn.dataset.qr + '"]', page).forEach((el) => el.classList.toggle('qopen', open));
    btn.setAttribute('aria-expanded', String(open)); btn.textContent = QLBL(open, +btn.dataset.n);
  }
  function openQuick(el) {          // a search hit, highlight or link inside hidden text: show that stretch first
    const q = el && el.closest && el.closest('.qx');
    if (q && !q.classList.contains('qopen')) setRun($('.qbtn[data-qr="' + q.dataset.qr + '"]', page), true);
  }
  page.addEventListener('click', (e) => {
    const b = e.target.closest('.qbtn'); if (b) { setRun(b, b.getAttribute('aria-expanded') !== 'true'); return; }
    const d = e.target.closest('.depthseg button'); if (!d) return;
    const want = d.dataset.depth; if ((settings.depth === 'quick' ? 'quick' : 'deep') === want) return;
    const sub = cur >= 0 ? subAt(cur, (el) => el.getBoundingClientRect().top <= 90) : null;   // keep the reader's place
    const anchor = (sub && document.getElementById(sub.id)) || d;
    settings.depth = want; applySettings();
    requestAnimationFrame(() => { anchor.scrollIntoView({ block: 'start' }); if (anchor === d) window.scrollBy(0, -80); onScroll(); });
    toast(want === 'quick' ? 'Quick: headings, tables, boxes, and lists. Tap Show text for the full prose.' : 'Deep: the full text.');
  });
  // ---------- DA: Advanced blocks. Book markup <div class="adv"><h4 class="advh">Advanced...</h4> ... </div> ----------
  // Collapsed by default; open by default when Settings > Show Advanced sections open is On, or Follow my level with
  // My level Experienced or CCRN prep. Hidden in Quick mode (a search hit, highlight or link inside one shows it).
  // Printed only when open. Only a wrapper div and a .ui button are added, so the text model (search, highlights,
  // flashcards) and the section's citations are unchanged: the block is part of its section like any other box.
  const advLevel = () => level() === 'experienced' || level() === 'ccrn';
  const advDefault = () => settings.advopen === 'on' ? true : settings.advopen === 'off' ? false : advLevel();
  const ADVLBL = (open) => '<span aria-hidden="true">' + (open ? '&minus;' : '+') + '</span>' + (open ? 'Hide' : 'Show') + ' Advanced';
  let advrun = 0;
  function setAdv(box, open) {
    if (!box) return;
    box.classList.toggle('advopen', open);
    const b = $(':scope > .advbtn', box); if (b) { b.setAttribute('aria-expanded', String(open)); b.innerHTML = ADVLBL(open); }
  }
  function addAdv(sec) {
    $$('div.adv', sec).forEach((box) => {
      if ($(':scope > .advbody', box)) return;
      const h = $(':scope > .advh', box), body = document.createElement('div');
      body.className = 'advbody'; body.id = 'advb' + (++advrun);
      Array.from(box.childNodes).forEach((n) => { if (n !== h) body.appendChild(n); });
      const b = document.createElement('button'); b.type = 'button'; b.className = 'advbtn ui'; b.setAttribute('aria-controls', body.id);
      if (h) h.after(b); else box.appendChild(b);
      box.appendChild(body);
      setAdv(box, advDefault());
    });
  }
  function openAdv(el) {            // a search hit, highlight or link inside a closed (or, in Quick mode, hidden) Advanced block
    const box = el && el.closest && el.closest('div.adv'); if (!box) return;
    setAdv(box, true);
    if (settings.depth === 'quick') box.classList.add('advq');
  }
  function syncAdv() {              // from applySettings: a changed default (setting or My level) applies to every block on the page
    const d = advDefault(), q = settings.depth === 'quick';
    if (advEff !== null && d !== advEff) $$('#content div.adv', page).forEach((x) => setAdv(x, d));
    if (advDepth !== null && q !== advDepth) $$('#content div.adv.advq', page).forEach((x) => x.classList.remove('advq'));
    advEff = d; advDepth = q;
    const n = $('#advNote'); if (n) n.textContent = 'Advanced sections now open ' + (d ? 'expanded' : 'collapsed') + (settings.advopen === 'auto' ? ' (My level: ' + LEVELS[level()].name + ').' : '.');
  }
  page.addEventListener('click', (e) => {
    const b = e.target.closest('.advbtn');
    const h = !b && e.target.closest('div.adv > .advh');
    if (h) { const sel = window.getSelection && window.getSelection(); if (sel && String(sel).trim()) return; }
    const box = (b || h) && (b || h).parentNode; if (!box || !box.classList.contains('adv')) return;
    setAdv(box, !box.classList.contains('advopen'));
  });
  function openAns(el) {           // a search hit, highlight or link inside a closed answer: open it first
    openAdv(el);
    openQuick(el);
    for (let b = el && el.closest && el.closest('.ansbox.closed'); b; b = b.parentNode.closest('.ansbox.closed')) setAns(b.previousElementSibling, true);
  }
  function setAns(btn, open) {
    if (!btn || !btn.classList.contains('ansbtn')) return;
    btn.nextElementSibling.classList.toggle('closed', !open);
    btn.setAttribute('aria-expanded', String(open)); btn.innerHTML = ANSLBL(open, btn.dataset.one === '1');
  }
  page.addEventListener('click', (e) => { const b = e.target.closest('.ansbtn'); if (b) setAns(b, b.getAttribute('aria-expanded') !== 'true'); });
  function readLine(id) {
    const r = READ[id] || {};
    return '<span class="rdtxt">' + (r.f ? 'Finished ' + esc(dayStr(r.f)) + (r.o && r.o > r.f ? ', last opened ' + esc(dayStr(r.o)) : '') : r.o ? 'Last opened ' + esc(dayStr(r.o)) : 'Not read yet on this device') + '</span>' +
      '<button type="button" class="rdbtn" data-act="readmark" data-id="' + esc(id) + '" aria-pressed="' + !!r.f + '">Mark as read</button>';
  }
  // D6 build (Nov 30, 2026): the per-section revision line under each section title was removed at Hanniel's request;
  // the Revision History section itself is unchanged.
  function addRead(sec, i) {        // U5: when you last read this section (.ui, so the text and offsets are unchanged)
    const c = CH[i]; if (c.kind !== 'sec') return;
    const row = $('.pinrow', sec); if (!row) return;
    const p = document.createElement('p'); p.className = 'lastread ui'; p.dataset.rd = c.id; p.innerHTML = readLine(c.id); row.after(p);
  }
  function syncRead(id) { $$('.lastread[data-rd="' + id + '"]', page).forEach((p) => { p.innerHTML = readLine(id); }); }
  const ENTER = { i: -1, t: 0 };
  function noteRead(i, sec) {        // opened today; finished once its end is on screen after READ_SECS seconds in it
    const c = CH[i]; if (!c || c.kind !== 'sec') return;
    if (ENTER.i !== i) { ENTER.i = i; ENTER.t = Date.now(); setTimeout(onScroll, READ_SECS * 1000 + 300); }
    const t = today(), x = READ[c.id] || (READ[c.id] = {}); let ch = false;
    if (x.o !== t) { x.o = t; ch = true; }
    if (!x.f && Date.now() - ENTER.t >= READ_SECS * 1000 && sec.getBoundingClientRect().bottom <= window.innerHeight + 4) { x.f = t; ch = true; }
    if (ch) { saveRead(); syncRead(c.id); }
  }
  function readMark(id) {
    const x = READ[id] || (READ[id] = {}), was = Object.assign({}, x);
    if (x.f) delete x.f; else x.f = today();
    saveRead(); syncRead(id);
    toast(x.f ? 'Marked as read.' : 'Marked as not read.', 'Undo', () => { READ[id] = was; saveRead(); syncRead(id); });
  }
  // ---------- QG1 Quick Guide: key points under a subsection, each with its source numbers and an arrow to the paragraph ----------
  // Added as .ui, so the book text, search, and every highlight offset are unchanged. Checks: bref.qg, cleared after 12 hours.
  const QG = {"x27-9":[["dx","Diagnosis takes 2 of 3: typical pain, a lipase or amylase level over 3 times the upper limit of normal, or typical imaging.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Diagnosis needs 2 of 3 findings"],["dx","Lipase is preferred. It does not track severity, so there is no need to trend it.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Diagnosis needs 2 of 3 findings"],["dx","Pain intensity does not show how severe it is.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Pain intensity and location do not correlate"],["dx","Early CT only for an unclear diagnosis or no improvement in 48 to 72 hours.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Pain intensity and location do not correlate"],["rf","Organ failure: systolic pressure under 90 mm Hg, Pao<sub>2<\/sub> under 60 mm Hg, creatinine over 2 mg/dL after fluids, or GI bleeding over 500 mL in 24 hours.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Organ failure means shock"],["rf","Organ failure lasting over 48 hours means severe disease.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","In the revised Atlanta classification"],["rf","BUN 20 mg/dL or more, hematocrit 44% or more, or either one rising.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Risk factors for severe disease"],["rf","SIRS or organ failure: monitored bed. Watch even mild disease closely for 48 hours.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Risk factors for severe disease"],["rf","Flank or periumbilical bruising (Grey Turner or Cullen sign): poor prognosis.<sup class=\"cite\"><a href=\"#r-s27-27\">27<\/a><\/sup>","Flank bruising (Grey Turner sign)"],["do","Moderate fluids, lactated Ringer preferred: up to 1.5 mL/kg per hour, or a 10 mL/kg bolus if hypovolemic.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","moderately aggressive fluid resuscitation"],["do","Reassess volume often in the first 6 hours, then over 24 to 48 hours. Aim for a falling BUN.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Most patients may need about 3 to 4 L"],["do","Aggressive fluids after 24 hours, or once disease turns severe, may be harmful.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","Most patients may need about 3 to 4 L"],["do","Pain: parenteral opioids.<sup class=\"cite\"><a href=\"#r-s27-27\">27<\/a><\/sup>","pain relief requires parenteral opioids"],["do","Feed early: by mouth within 24 to 48 hours if mild; enteral over parenteral if severe (nasogastric is safe).<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","In mild disease the ACG suggests early oral feeding"],["do","No prophylactic antibiotics, even in severe disease.<sup class=\"cite\"><a href=\"#r-s27-28\">28<\/a><\/sup>","suggests against prophylactic antibiotics"],["do","Check glucose and calcium.<sup class=\"cite\"><a href=\"#r-s27-27\">27<\/a><\/sup>","Hyperglycemia and hypocalcemia may occur"]],"x20-1":[["dx","Sepsis: organ dysfunction (SOFA up 2 or more points) from a dysregulated response to infection.<sup class=\"cite\"><a href=\"#r-s20-1\">1<\/a><\/sup>","Sepsis is life-threatening organ dysfunction"],["dx","Septic shock: pressors needed for a MAP of 65 mm Hg or more, plus lactate over 2 mmol/L despite fluids.<sup class=\"cite\"><a href=\"#r-s20-1\">1<\/a><\/sup>","Sepsis is life-threatening organ dysfunction"],["dx","Do not screen with qSOFA alone; use NEWS2, MEWS or SIRS.<sup class=\"cite\"><a href=\"#r-s20-2\">2<\/a>,<a href=\"#r-s20-3\">3<\/a><\/sup>","proposed as a bedside prompt"],["dx","No alert never rules sepsis out: one common model missed about two-thirds of cases.<sup class=\"cite\"><a href=\"#r-s20-4\">4<\/a><\/sup>","Treat any alert as a prompt to look"],["rf","Hypotension or lactate 4 mmol/L or more: at least 30 mL/kg crystalloid within 3 hours.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a>,<a href=\"#r-s20-7\">7<\/a><\/sup>","At least 30 mL/kg crystalloid within the first 3 hours"],["rf","MAP under 65 mm Hg (60 to 65 is suggested for age 65 and older).<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","initial target 65 mm Hg"],["rf","Norepinephrine climbing: vasopressin is added, then epinephrine if the MAP is still low.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","norepinephrine first; add vasopressin"],["rf","Shock or probable sepsis: antibiotics now, ideally within 1 hour.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","immediately, ideally within 1 hour"],["do","Lactate drawn; repeat if high.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a>,<a href=\"#r-s20-7\">7<\/a><\/sup>","Measure lactate; remeasure if elevated"],["do","At least 2 blood culture sets from different sites, before antibiotics if that causes no delay.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a>,<a href=\"#r-s20-5\">5<\/a><\/sup>","at least 2 sets from different sites"],["do","Antibiotics on time; beta-lactams as prolonged infusions after the loading dose.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","Prolonged infusions of beta-lactams"],["do","Balanced crystalloid over saline; adjusted or ideal weight if BMI is over 30.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","crystalloids alone over adding albumin"],["do","Norepinephrine first; start it peripherally rather than wait for a central line.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","norepinephrine first; add vasopressin"],["do","Trend lactate and capillary refill time.<sup class=\"cite\"><a href=\"#r-s20-3\">3<\/a><\/sup>","Serial lactate and capillary refill time"]],"x20-5":[["dx","Hypotension, bronchospasm or laryngeal involvement after a likely allergen counts, even with no rash.<sup class=\"cite\"><a href=\"#r-s20-14\">14<\/a><\/sup>","Skin findings can be absent"],["rf","Never sit or stand the patient up suddenly: death can follow within seconds.<sup class=\"cite\"><a href=\"#r-s20-14\">14<\/a><\/sup>","fatality can occur within seconds"],["rf","Antihistamines and steroids are adjuncts; they never replace or delay epinephrine.<sup class=\"cite\"><a href=\"#r-s20-15\">15<\/a><\/sup>","Antihistamines and corticosteroids are adjuncts"],["rf","Severe reaction or more than 1 dose of epinephrine: higher risk of a biphasic return.<sup class=\"cite\"><a href=\"#r-s20-15\">15<\/a><\/sup>","Observe for biphasic reactions"],["do","Epinephrine first; no absolute contraindication.<sup class=\"cite\"><a href=\"#r-s20-15\">15<\/a>,<a href=\"#r-s20-16\">16<\/a><\/sup>","Epinephrine is first-line, and there is no absolute contraindication"],["do","0.01 mg/kg of 1 mg/mL IM in the mid-anterolateral thigh, up to 0.5 mg in adults; repeat every 5 to 15 minutes as needed.<sup class=\"cite\"><a href=\"#r-s20-14\">14<\/a><\/sup>","0.01 mg/kg of 1 mg/mL"],["do","IM, not subcutaneous: subcutaneous absorption is less reliable.<sup class=\"cite\"><a href=\"#r-s20-16\">16<\/a><\/sup>","0.01 mg/kg of 1 mg/mL"],["do","Supine with legs up, or position of comfort if short of breath.<sup class=\"cite\"><a href=\"#r-s20-14\">14<\/a><\/sup>","Position supine with legs elevated"],["do","Wide-bore IV (14 to 16 gauge); 1 to 2 L of 0.9% saline fast, 5 to 10 mL/kg in the first 5 to 10 minutes.<sup class=\"cite\"><a href=\"#r-s20-14\">14<\/a><\/sup>","wide-bore IV (14 to 16 gauge)"],["do","Observe until symptoms fully resolve; the team sets how long.<sup class=\"cite\"><a href=\"#r-s20-15\">15<\/a><\/sup>","Observe for biphasic reactions"]],"x22-14":[["dx","Sustained hypotension (systolic under 90 mm Hg for 30 minutes or more, or needing support) with signs of poor perfusion and adequate or raised filling pressures.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Working definition"],["dx","Poor perfusion: cool extremities, mottling, urine under 30 mL/h, altered mentation, rising lactate.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Working definition"],["dx","Acute MI, usually a large anterior infarction, is the most common cause.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Acute MI (typically a large"],["rf","A lactate that does not clear is linked to higher mortality.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Serial lactate is checked"],["rf","Warm hands and a low SVR do not rule it out: warm patients carry a higher risk of sepsis and death.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Some patients present warm and wet"],["do","Serial lactate every 1 to 4 hours.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Serial lactate is checked"],["do","Urine output hourly.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Serial lactate is checked"],["do","A PA catheter is suggested when the diagnosis or management is unclear, or the shock does not respond.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","A pulmonary artery (PA) catheter is suggested"]],"x22-27":[["rf","A MAP under 65 mm Hg or a systolic pressure under 90 mm Hg.<sup class=\"cite\"><a href=\"#r-s22-78\">78<\/a><\/sup>","Avoid hypotension"],["do","Titrate Fio<sub>2<\/sub> to a saturation of 90% to 98%.<sup class=\"cite\"><a href=\"#r-s22-78\">78<\/a><\/sup>","Titrate Fio2"],["do","Comatose survivors: a constant temperature of 32 to 37.5 °C for at least 36 hours, then active fever prevention.<sup class=\"cite\"><a href=\"#r-s22-78\">78<\/a>,<a href=\"#r-s22-79\">79<\/a><\/sup>","Current AHA guidance supports"],["do","Fever prevention still matters: hypothermia was no better than normothermia in TTM2.<sup class=\"cite\"><a href=\"#r-s22-80\">80<\/a><\/sup>","The TTM2 trial found no benefit"],["do","Score shivering hourly with the Bedside Shivering Assessment Scale (0 to 3).<sup class=\"cite\"><a href=\"#r-s22-81\">81<\/a><\/sup>","Bedside Shivering Assessment Scale hourly"],["do","Shivering, per order: acetaminophen, buspirone, IV magnesium and skin counterwarming first.<sup class=\"cite\"><a href=\"#r-s22-82\">82<\/a><\/sup>","Columbia anti-shivering protocol"]],"x22-28":[["dx","The rate of accumulation matters more than the volume.<sup class=\"cite\"><a href=\"#r-s22-38\">38<\/a><\/sup>","the rate of accumulation"],["dx","Pulsus paradoxus over 10 mm Hg.<sup class=\"cite\"><a href=\"#r-s22-38\">38<\/a><\/sup>","Pulsus paradoxus over 10"],["dx","Echo is the diagnostic test: effusion with diastolic chamber collapse.<sup class=\"cite\"><a href=\"#r-s22-38\">38<\/a><\/sup>","Echocardiography is the diagnostic test"],["rf","Diuretics, nitrates and aggressive sedation can precipitate arrest.<sup class=\"cite\"><a href=\"#r-s22-38\">38<\/a><\/sup>","Avoid anything that drops preload"],["do","Definitive treatment is drainage: pericardiocentesis or a surgical window.<sup class=\"cite\"><a href=\"#r-s22-38\">38<\/a><\/sup>","Definitive treatment is drainage"]],"x29-3":[["dx","HIT: platelets fall 30% or more from baseline (over 50% is typical).<sup class=\"cite\"><a href=\"#r-s29-6\">6<\/a><\/sup>","Fall of 30% or more from baseline"],["dx","DIC over weeks or months causes mainly clots; DIC over hours or days causes mainly bleeding.<sup class=\"cite\"><a href=\"#r-s29-8\">8<\/a><\/sup>","DIC that evolves slowly"],["rf","Suspected HIT: every heparin source stops, flushes and heparin-coated lines included.<sup class=\"cite\"><a href=\"#r-s29-7\">7<\/a><\/sup>","In suspected heparin-induced thrombocytopenia"],["rf","HIT: warfarin waits until the platelets recover.<sup class=\"cite\"><a href=\"#r-s29-7\">7<\/a><\/sup>","In suspected heparin-induced thrombocytopenia"],["do","HIT: start a non-heparin anticoagulant (argatroban, bivalirudin, fondaparinux or a DOAC).<sup class=\"cite\"><a href=\"#r-s29-7\">7<\/a><\/sup>","start a non-heparin"],["do","DIC with severe bleeding: platelets when the count is falling fast or below 10 000 to 20 000/µL.<sup class=\"cite\"><a href=\"#r-s29-8\">8<\/a><\/sup>","With severe bleeding, platelets are given"],["do","Cryoprecipitate when fibrinogen is below 100 mg/dL or falling fast.<sup class=\"cite\"><a href=\"#r-s29-8\">8<\/a><\/sup>","With severe bleeding, platelets are given"],["do","Heparin for slow DIC with clots; usually not for fast DIC with bleeding.<sup class=\"cite\"><a href=\"#r-s29-8\">8<\/a><\/sup>","Heparin is used for slowly evolving DIC"]],"x37-5":[["dx","Neutropenic fever: one temperature of 38.3 °C or more, or 38.0 °C or more for an hour.<sup class=\"cite\"><a href=\"#r-s37-14\">14<\/a><\/sup>","A single temperature of 38.3"],["dx","Inflammation may be absent, and fever may be the only warning before septic shock.<sup class=\"cite\"><a href=\"#r-s37-14\">14<\/a><\/sup>","The inflammatory response is absent"],["dx","Tumor lysis: high potassium, phosphate and uric acid, with low calcium and acute kidney injury.<sup class=\"cite\"><a href=\"#r-s37-16\">16<\/a><\/sup>","The laboratory triad"],["rf","Tumor lysis can cause arrhythmia, tetany, seizure and death.<sup class=\"cite\"><a href=\"#r-s37-16\">16<\/a><\/sup>","The laboratory triad"],["rf","Calcium in tumor lysis only for symptoms: it precipitates with the high phosphate.<sup class=\"cite\"><a href=\"#r-s37-16\">16<\/a><\/sup>","treat hypocalcemia only"],["do","Neutropenic fever: cultures and broad-spectrum antibiotics within 1 hour; do not wait for a source.<sup class=\"cite\"><a href=\"#r-s37-15\">15<\/a><\/sup>","Draw cultures and give broad-spectrum"],["do","Tumor lysis: aggressive IV hydration is the mainstay.<sup class=\"cite\"><a href=\"#r-s37-16\">16<\/a><\/sup>","aggressive IV hydration is the mainstay"],["do","Allopurinol to prevent; rasburicase for established or high-risk disease.<sup class=\"cite\"><a href=\"#r-s37-16\">16<\/a><\/sup>","aggressive IV hydration is the mainstay"],["do","Dialysis for refractory derangement.<sup class=\"cite\"><a href=\"#r-s37-16\">16<\/a><\/sup>","aggressive IV hydration is the mainstay"]],"x30-5":[["rf","Never give a calcium channel blocker with dantrolene: hyperkalemia and collapse can follow.<sup class=\"cite\"><a href=\"#r-s30-45\">45<\/a><\/sup>","Avoid calcium channel blockers with dantrolene"],["do","Call the MHAUS hotline, 1-800-644-9737, staffed 24/7.<sup class=\"cite\"><a href=\"#r-s30-45\">45<\/a><\/sup>","MHAUS) hotline"],["do","Dantrolene 2.5 mg/kg IV, repeated until the episode resolves.<sup class=\"cite\"><a href=\"#r-s30-45\">45<\/a><\/sup>","Initial dosing is commonly"],["do","Classic dantrolene: each 20-mg vial needs 60 mL of sterile water and vigorous shaking.<sup class=\"cite\"><a href=\"#r-s30-45\">45<\/a><\/sup>","each 20-mg vial requires 60 mL"]],"x26-34":[["dx","GCS 13 or more points to mild injury, 9 to 12 moderate, 8 or less severe.<sup class=\"cite\"><a href=\"#r-s26-13\">13<\/a><\/sup>","A GCS of 13 or more points"],["dx","Frequent, serial GCS checks, with changes noted.<sup class=\"cite\"><a href=\"#r-s26-13\">13<\/a><\/sup>","A GCS of 13 or more points"],["dx","ICP monitoring for salvageable patients with a GCS of 3 to 8 after resuscitation and an abnormal CT.<sup class=\"cite\"><a href=\"#r-s26-10\">10<\/a><\/sup>","ICP should be monitored in salvageable"],["rf","Systolic pressure under 100 mm Hg (ages 50 to 69) or under 110 mm Hg (ages 15 to 49, or over 70).<sup class=\"cite\"><a href=\"#r-s26-10\">10<\/a><\/sup>","BTF fourth edition"],["rf","ICP above 22 mm Hg is treated.<sup class=\"cite\"><a href=\"#r-s26-10\">10<\/a><\/sup>","Treat ICP above 22"],["rf","No prophylactic hyperventilation to a Paco<sub>2<\/sub> of 25 mm Hg or less, and none in the first 24 hours.<sup class=\"cite\"><a href=\"#r-s26-10\">10<\/a><\/sup>","prolonged prophylactic hyperventilation"],["do","Spo<sub>2<\/sub> 94% or more; Pao<sub>2<\/sub> 80 to 100 mm Hg.<sup class=\"cite\"><a href=\"#r-s26-13\">13<\/a><\/sup>","ACS 2024 initial targets"],["do","CPP 60 to 70 mm Hg.<sup class=\"cite\"><a href=\"#r-s26-10\">10<\/a><\/sup>","Treat ICP above 22"],["do","Paco<sub>2<\/sub> 35 to 45 mm Hg to start.<sup class=\"cite\"><a href=\"#r-s26-13\">13<\/a><\/sup>","ACS 2024 starts at a Paco2"],["do","Head of bed 30 to 45 degrees; temperature 36 to 37.9 °C, with fever treated aggressively.<sup class=\"cite\"><a href=\"#r-s26-13\">13<\/a><\/sup>","raising the head of the bed"],["do","Sodium 135 to 145 mEq/L to start.<sup class=\"cite\"><a href=\"#r-s26-13\">13<\/a><\/sup>","ACS 2024 starts with sodium"],["do","No steroids: high-dose methylprednisolone raised mortality.<sup class=\"cite\"><a href=\"#r-s26-10\">10<\/a><\/sup>","Steroids are not recommended"]],"x27-16":[["dx","DKA: glucose 200 mg/dL or more (or known diabetes), pH below 7.30 or bicarbonate below 18 mmol/L, and beta-hydroxybutyrate 3.0 mmol/L or more.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a>,<a href=\"#r-s27-45\">45<\/a><\/sup>","200 mg/dL or more, or known diabetes"],["dx","HHS: glucose 600 mg/dL or more, pH 7.30 or higher, bicarbonate 15 mmol/L or more, effective osmolality above 300 mOsm/kg.<sup class=\"cite\"><a href=\"#r-s27-45\">45<\/a><\/sup>","600 mg/dL or more (2024 criteria)"],["dx","Correct the sodium: add 1.6 mmol/L for every 100 mg/dL of glucose above 100.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","adds 1.6 mmol/L"],["rf","Potassium below 3.5 mmol/L: insulin is held and potassium replaced first.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","holds insulin while K+"],["rf","HHS: glucose should fall no faster than 90 to 120 mg/dL per hour, and sodium no more than 10 mmol/L in 24 hours.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","Watch for cerebral edema"],["rf","Infection triggers 30% to 60% of HHS.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","look hard for infection"],["rf","Stopping the drip without overlap can send the patient back into DKA.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","subcutaneous basal insulin at least 1 to 2 hours"],["do","Isotonic fluid 500 to 1,000 mL/h for the first 2 to 4 hours; smaller boluses in older adults or with heart or kidney failure.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","Fluids first in both"],["do","Insulin 0.1 units/kg/h for DKA; 0.05 units/kg/h for HHS without acidosis.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","a fixed rate of 0.1 units/kg/h"],["do","Replace potassium once it is below 5.0 mmol/L.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","holds insulin while K+"],["do","Add dextrose when glucose falls below 250 mg/dL (about 300 in HHS).<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","Add dextrose to the fluids"],["do","DKA ends when the ketoacidosis resolves: beta-hydroxybutyrate under 0.6 mmol/L with pH 7.3 or more or bicarbonate 18 or more.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","The endpoint in DKA"],["do","Basal insulin at least 1 to 2 hours before the drip stops.<sup class=\"cite\"><a href=\"#r-s27-44\">44<\/a><\/sup>","subcutaneous basal insulin at least 1 to 2 hours"]],"x22-50":[["dx","4Ts score: 0 to 3 low, 4 to 5 intermediate, 6 to 8 high probability.<sup class=\"cite\"><a href=\"#r-s22-267\">267<\/a><\/sup>","the 4Ts total puts the probability"],["dx","Use the 4Ts, not gestalt; no testing or empiric treatment with a low score.<sup class=\"cite\"><a href=\"#r-s22-268\">268<\/a><\/sup>","strongly recommends using the 4Ts score"],["dx","PF4 immunoassay first; an optical density above 2.0 is strongly positive.<sup class=\"cite\"><a href=\"#r-s22-267\">267<\/a><\/sup>","optical density above 2.0"],["dx","On heparin, platelet counts from day 4 to day 14 (from day 0 if heparin in the last 30 days).<sup class=\"cite\"><a href=\"#r-s22-268\">268<\/a><\/sup>","suggests monitoring the platelet count from day 4"],["rf","No platelet transfusion for the count alone at average bleeding risk.<sup class=\"cite\"><a href=\"#r-s22-267\">267<\/a><\/sup>","suggests against routine platelet transfusion"],["rf","No warfarin before the platelets recover.<sup class=\"cite\"><a href=\"#r-s22-267\">267<\/a><\/sup>","recommends against starting warfarin"],["do","High-probability score or acute HIT: stop heparin and start a non-heparin anticoagulant at therapeutic intensity.<sup class=\"cite\"><a href=\"#r-s22-268\">268<\/a><\/sup>","For patients with a high-probability 4Ts score"],["do","Argatroban 2 mcg/kg/min (0.5 in moderate or severe liver impairment); aPTT 1.5 to 3 times baseline, not over 100 seconds.<sup class=\"cite\"><a href=\"#r-s22-269\">269<\/a><\/sup>","The recommended initial argatroban dose"],["do","Check the aPTT 2 hours after starting and after every change.<sup class=\"cite\"><a href=\"#r-s22-269\">269<\/a><\/sup>","advises checking the aPTT 2 hours"],["do","Warfarin only after platelets reach about 150 × 10<sup>9<\/sup>/L, overlapped at least 5 days; a DOAC is suggested instead.<sup class=\"cite\"><a href=\"#r-s22-267\">267<\/a><\/sup>","recommends against starting warfarin"]],"x22-35":[["dx","ECG: irregularly irregular rhythm with no distinct, repeating P waves.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","The diagnosis rests on an ECG"],["dx","New AF in sepsis was linked to more in-hospital strokes and deaths.<sup class=\"cite\"><a href=\"#r-s22-128\">128<\/a><\/sup>","Compared with septic patients who stayed out of AF"],["dx","AF that starts during an acute illness often comes back and needs follow-up.<sup class=\"cite\"><a href=\"#r-s22-125\">125<\/a><\/sup>","New AF that starts during an acute illness"],["rf","Unstable from AF: immediate cardioversion is the treatment of choice.<sup class=\"cite\"><a href=\"#r-s22-125\">125<\/a><\/sup>","For a patient made unstable by AF"],["rf","No diltiazem or verapamil when the ejection fraction is under 40%.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","avoids diltiazem and verapamil when the ejection fraction"],["rf","AF for 48 hours or more: 3 weeks of anticoagulation, or imaging that excludes clot, before an elective cardioversion.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","recommends that AF lasting 48 hours or more"],["do","Acute rate control: a beta blocker or a nondihydropyridine calcium channel blocker.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","recommends a beta blocker or a nondihydropyridine"],["do","Stable without heart failure: resting rate under 100 to 110, guided by symptoms.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","guides the rate target by symptoms"],["do","Esmolol half-life is about 9 minutes, so it wears off quickly if not tolerated.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","elimination half-life is about 9 minutes"],["do","Digoxin or IV magnesium can be added; IV amiodarone in critical illness or decompensated heart failure.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","Digoxin can be considered when beta blockers"],["do","Every shock: confirm it is synchronized to the QRS; start biphasic at 200 J or more.<sup class=\"cite\"><a href=\"#r-s22-4\">4<\/a><\/sup>","Confirm that the energy delivery is synchronized"]],"x22-38":[["dx","Sustained VT: more than 30 seconds, or ended sooner because of instability.<sup class=\"cite\"><a href=\"#r-s22-11\">11<\/a><\/sup>","VT is called sustained when"],["dx","Polymorphic VT with a normal QT is most often acute ischemia.<sup class=\"cite\"><a href=\"#r-s22-11\">11<\/a>,<a href=\"#r-s22-13\">13<\/a><\/sup>","Polymorphic VT with a normal QT is most often"],["dx","Torsades risk: QTc over 500 ms or up more than 60 ms, pauses, low potassium or magnesium, 2 or more QT-prolonging drugs.<sup class=\"cite\"><a href=\"#r-s22-3\">3<\/a><\/sup>","Risk climbs with a QTc over 500"],["rf","QT lengthening after a pause, T-wave alternans, or new couplets: torsades warning signs.<sup class=\"cite\"><a href=\"#r-s22-3\">3<\/a><\/sup>","Warning signs on the monitor include"],["rf","Electrical storm: 3 or more episodes of sustained VT or VF, or appropriate ICD shocks, in 24 hours.<sup class=\"cite\"><a href=\"#r-s22-13\">13<\/a><\/sup>","Electrical storm is three or more"],["rf","Do not chase PVCs with drugs: suppressing them after MI increased deaths in CAST.<sup class=\"cite\"><a href=\"#r-s22-10\">10<\/a><\/sup>","In CAST, suppressing PVCs"],["do","Pulseless VT: defibrillate as VF. Unstable VT with a pulse: synchronized cardioversion.<sup class=\"cite\"><a href=\"#r-s22-12\">12<\/a><\/sup>","Pulseless VT is treated as VF"],["do","Torsades: magnesium sulfate 2 g IV, even with a normal magnesium level.<sup class=\"cite\"><a href=\"#r-s22-107\">107<\/a><\/sup>","Magnesium sulfate 2 g IV ended torsades"],["do","Torsades: keep potassium about 4.5 to 5.0 mmol/L.<sup class=\"cite\"><a href=\"#r-s22-3\">3<\/a><\/sup>","Potassium is kept in the upper part"],["do","Storm: look for ischemia, heart failure, low potassium or magnesium, QT-prolonging drugs, thyroid disease, infection, fever.<sup class=\"cite\"><a href=\"#r-s22-13\">13<\/a><\/sup>","Look for the trigger: acute ischemia"],["do","Storm: beta blockade, usually with IV amiodarone, is the backbone.<sup class=\"cite\"><a href=\"#r-s22-11\">11<\/a>,<a href=\"#r-s22-13\">13<\/a><\/sup>","Sympathetic blockade with beta blockers"]],"x22-44":[["dx","A GRACE score over 140 marks high risk.<sup class=\"cite\"><a href=\"#r-s22-18\">18<\/a><\/sup>","GRACE estimates the risk of death"],["dx","Very high risk (shock, refractory pain, life-threatening arrhythmia, acute heart failure, recurrent dynamic ST changes): immediate angiography.<sup class=\"cite\"><a href=\"#r-s22-18\">18<\/a><\/sup>","The ESC lists the very high-risk features"],["dx","Accelerated idioventricular rhythm after reperfusion is common and usually needs no treatment.<sup class=\"cite\"><a href=\"#r-s22-14\">14<\/a><\/sup>","accelerated idioventricular rhythm is common after reperfusion"],["rf","ST elevation down by less than half on the ECG 60 to 90 minutes after fibrinolysis: failed lysis, rescue PCI.<sup class=\"cite\"><a href=\"#r-s22-18\">18<\/a><\/sup>","An ECG 60 to 90 minutes after the bolus"],["rf","Pain returning after PCI: stent thrombosis is a recognized type of MI.<sup class=\"cite\"><a href=\"#r-s22-19\">19<\/a><\/sup>","stent thrombosis is a recognized type"],["do","Primary PCI within 90 minutes of first medical contact, or 120 minutes with transfer.<sup class=\"cite\"><a href=\"#r-s22-17\">17<\/a><\/sup>","Primary PCI is preferred when it can be done within 90"],["do","Fibrinolysis: door to needle in 30 minutes or less.<sup class=\"cite\"><a href=\"#r-s22-29\">29<\/a><\/sup>","the door-to-needle goal is 30 minutes"],["do","DAPT with aspirin and an oral P2Y12 inhibitor for at least 12 months unless bleeding risk is high.<sup class=\"cite\"><a href=\"#r-s22-17\">17<\/a><\/sup>","Aspirin is loaded at 162 to 325 mg"],["do","Oral beta blocker within 24 hours if no heart failure, low output or shock risk; high-intensity statin for all.<sup class=\"cite\"><a href=\"#r-s22-17\">17<\/a><\/sup>","An oral beta blocker within the first 24 hours"],["do","Radial access over femoral, to cut bleeding and death.<sup class=\"cite\"><a href=\"#r-s22-17\">17<\/a><\/sup>","Radial access is recommended over femoral"]],"x22-47":[["dx","Bedside profiles: warm or cold, wet or dry; the wet profiles carry a higher risk of death or urgent transplant.<sup class=\"cite\"><a href=\"#r-s22-231\">231<\/a><\/sup>","Nohria and Stevenson showed"],["dx","Look for the cause: ACS, hypertensive emergency, arrhythmia, an acute mechanical cause, PE, infection, tamponade.<sup class=\"cite\"><a href=\"#r-s22-69\">69<\/a><\/sup>","The ESC guideline lists the acute causes"],["rf","Poor diuretic response: urine sodium under 50 to 70 mEq/L at 2 hours, or urine under 100 to 150 mL/h over 6 hours.<sup class=\"cite\"><a href=\"#r-s22-69\">69<\/a>,<a href=\"#r-s22-236\">236<\/a><\/sup>","Diuretic response should be checked early"],["rf","Systolic under 90 mm Hg for 30 minutes or more with poor perfusion: cardiogenic shock.<sup class=\"cite\"><a href=\"#r-s22-39\">39<\/a><\/sup>","Cardiogenic shock is commonly defined"],["rf","High-dose IV furosemide no faster than 4 mg/min: rapid injection is linked to ototoxicity.<sup class=\"cite\"><a href=\"#r-s22-239\">239<\/a><\/sup>","at a rate not greater than 4 mg per minute"],["do","Oxygen when Spo<sub>2<\/sub> is under 90% or Pao<sub>2<\/sub> under 60 mm Hg; NIV for respiratory distress, started early.<sup class=\"cite\"><a href=\"#r-s22-69\">69<\/a><\/sup>","Oxygen is recommended in acute heart failure"],["do","IV furosemide 20 to 40 mg if new; 1 to 2 times the daily oral dose if already on a loop diuretic.<sup class=\"cite\"><a href=\"#r-s22-69\">69<\/a><\/sup>","an IV furosemide dose of 20 to 40 mg"],["do","Vasodilators may be considered for symptoms when systolic pressure is above 110 mm Hg.<sup class=\"cite\"><a href=\"#r-s22-69\">69<\/a><\/sup>","IV vasodilators may be considered"],["do","Mild kidney worsening during effective decongestion is not, by itself, a reason to stop.<sup class=\"cite\"><a href=\"#r-s22-74\">74<\/a><\/sup>","A mild to moderate worsening of kidney function"],["do","Before discharge: follow-up within about 7 days, and kidney function and electrolytes checked.<sup class=\"cite\"><a href=\"#r-s22-65\">65<\/a><\/sup>","For patients hospitalized with heart failure, the 2022 guideline"]],"x22-48":[["dx","Wells: 3 points each for DVT signs and PE as the likeliest diagnosis; 1.5 for heart rate over 100, recent immobilization or surgery, prior DVT or PE; 1 for hemoptysis and cancer.<sup class=\"cite\"><a href=\"#r-s22-248\">248<\/a><\/sup>","The Wells score for pulmonary embolism"],["dx","Proximal DVT on compression ultrasound with suspected PE is enough to start treatment.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a><\/sup>","finding proximal DVT on compression ultrasound"],["dx","No shock, but RV dysfunction plus a raised troponin: intermediate-high risk, which can decompensate in the first days.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a><\/sup>","patients without shock who have both RV dysfunction"],["rf","RV failure: only a modest fluid challenge (500 mL or less over 15 to 30 minutes) if CVP is low; more volume can lower output.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a><\/sup>","when the central venous pressure is low"],["rf","RV failure is prone to severe hypotension, so induction drugs that drop pressure are avoided.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a><\/sup>","when the central venous pressure is low"],["rf","Lysis is contraindicated with any hemorrhagic stroke, ischemic stroke in 6 months, CNS tumor, major trauma, surgery or head injury in 3 weeks, or active bleeding.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a>,<a href=\"#r-s22-257\">257<\/a><\/sup>","lists these as absolute contraindications to fibrinolysis"],["do","Intermediate or high probability: start parenteral anticoagulation (LMWH or fondaparinux preferred) while confirming.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a>,<a href=\"#r-s22-249\">249<\/a><\/sup>","recommends starting parenteral anticoagulation"],["do","Heparin infusion: 80 units/kg bolus, then 18 units/kg/h, adjusted to the laboratory target.<sup class=\"cite\"><a href=\"#r-s22-250\">250<\/a><\/sup>","80 units/kg bolus, then 18 units/kg/h"],["do","Alteplase: 100 mg over 2 hours, or 0.6 mg/kg over 15 minutes (maximum 50 mg).<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a><\/sup>","lists the usual alteplase regimens"],["do","High-risk PE with lysis contraindicated or failed: surgical embolectomy.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a>,<a href=\"#r-s22-249\">249<\/a><\/sup>","recommends surgical pulmonary embolectomy"],["do","No routine IVC filter; consider one only with an absolute contraindication to anticoagulation or recurrence on it.<sup class=\"cite\"><a href=\"#r-s22-83\">83<\/a>,<a href=\"#r-s22-249\">249<\/a><\/sup>","advises against routine IVC filters"]],"x22-52":[["dx","Severe hypertension: above 180/120 mm Hg without acute target organ damage.<sup class=\"cite\"><a href=\"#r-s22-275\">275<\/a><\/sup>","retires the term hypertensive urgency"],["dx","Hypertensive emergency: severe hypertension with acute organ damage; ICU, continuous monitoring, staged lowering.<sup class=\"cite\"><a href=\"#r-s22-275\">275<\/a><\/sup>","For hypertensive emergency (severe hypertension"],["rf","No intermittent IV or oral doses to drop a number fast when there is no organ damage.<sup class=\"cite\"><a href=\"#r-s22-275\">275<\/a><\/sup>","recommends against intermittent IV or oral"],["rf","Treating high inpatient pressures without symptoms was linked to more kidney and heart injury.<sup class=\"cite\"><a href=\"#r-s22-283\">283<\/a><\/sup>","In a propensity-matched cohort"],["rf","ICH: lowering systolic pressure below 130 mm Hg may be harmful.<sup class=\"cite\"><a href=\"#r-s22-278\">278<\/a><\/sup>","For spontaneous intracerebral hemorrhage of mild"],["do","Emergency: systolic down no more than 25% in the first hour, then under 160/100 mm Hg over 2 to 6 hours, then 130 to 140 over 24 to 48 hours.<sup class=\"cite\"><a href=\"#r-s22-275\">275<\/a><\/sup>","The 2025 AHA/ACC guideline keeps these steps"],["do","Aortic dissection: systolic under 120 mm Hg, IV beta blocker before any vasodilator.<sup class=\"cite\"><a href=\"#r-s22-275\">275<\/a>,<a href=\"#r-s22-277\">277<\/a><\/sup>","recommends IV beta blockers for acute aortic dissection"],["do","ICH: aim for 140 mm Hg, kept within 130 to 150, with smooth control.<sup class=\"cite\"><a href=\"#r-s22-278\">278<\/a><\/sup>","For spontaneous intracerebral hemorrhage of mild"],["do","Stroke with thrombolysis: under 185/110 before and under 180/105 for 24 hours after.<sup class=\"cite\"><a href=\"#r-s22-279\">279<\/a><\/sup>","keeps blood pressure below 185/110"],["do","Pregnancy or postpartum, 160/110 or more for 15 minutes: first-line drug within 30 to 60 minutes.<sup class=\"cite\"><a href=\"#r-s22-280\">280<\/a><\/sup>","American College of Obstetricians and Gynecologists (ACOG) advises"]],"x23-18":[["dx","<i>Staphylococcus aureus<\/i> is the most common cause (31% in a large cohort).<sup class=\"cite\"><a href=\"#r-s23-66\">66<\/a><\/sup>","Staphylococcus aureus was the most common cause"],["dx","Transthoracic echo first; TEE if it is negative and suspicion remains, with a prosthetic valve or device, or before an oral switch.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a><\/sup>","Transthoracic echocardiography is the first imaging test"],["dx","Echo is recommended in <i>S aureus<\/i> bacteremia.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a><\/sup>","Echocardiography is recommended in patients with Staphylococcus"],["rf","Aortic valve endocarditis with a new AV block or lengthening PR: think abscess.<sup class=\"cite\"><a href=\"#r-s23-69\">69<\/a><\/sup>","a new AV block or a prolonging PR interval"],["rf","Emboli (brain, spleen, lungs) are most likely before and in the first 2 weeks of antibiotics.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a><\/sup>","Embolic events are a frequent complication"],["rf","Severe headache, seizure or new deficit: think mycotic aneurysm; imaging should include the vessels.<sup class=\"cite\"><a href=\"#r-s23-69\">69<\/a><\/sup>","Intracranial infectious (mycotic) aneurysms"],["rf","Heart failure or uncontrolled infection (abscess, enlarging vegetation, new AV block): surgery is recommended.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a><\/sup>","recommends surgery for aortic or mitral"],["do","At least 3 blood culture sets, 30 minutes apart, from separate venipunctures, before antibiotics.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a><\/sup>","at least 3 sets of blood cultures drawn at 30-minute"],["do","Empirical antibiotics after the cultures, then narrowed with infectious diseases guidance.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a>,<a href=\"#r-s23-69\">69<\/a><\/sup>","Empirical therapy for suspected endocarditis"],["do","Antibiotics usually 2 to 6 weeks for a native valve, at least 6 weeks for a prosthetic valve.<sup class=\"cite\"><a href=\"#r-s23-68\">68<\/a><\/sup>","Antibiotic treatment of native valve endocarditis"],["do","People who inject drugs: treat the substance use disorder too, including opioid use disorder medicines started in the hospital.<sup class=\"cite\"><a href=\"#r-s23-73\">73<\/a><\/sup>","emphasizes treating the substance use disorder"]],"x25-26":[["dx","Hypoactive delirium is the most common type in ICU patients, and easy to miss.<sup class=\"cite\"><a href=\"#r-s25-79\">79<\/a><\/sup>","The most common type in adult ICU patients"],["dx","Hyperactive delirium is the least common: about 4% of adult ICU patients.<sup class=\"cite\"><a href=\"#r-s25-79\">79<\/a><\/sup>","Easily recognized, and the least common"],["dx","Drugs are a leading cause, especially anticholinergics and opioids; risk rises with 3 or more new drugs.<sup class=\"cite\"><a href=\"#r-s25-80\">80<\/a><\/sup>","Drugs are a leading precipitating cause"],["rf","Longer delirium was linked to worse cognition at 3 and 12 months.<sup class=\"cite\"><a href=\"#r-s25-81\">81<\/a><\/sup>","A longer duration of delirium in the hospital"],["rf","30% to 50% of hospitalized patients with delirium die within 1 year.<sup class=\"cite\"><a href=\"#r-s25-80\">80<\/a><\/sup>","Among hospitalized patients with delirium, 30% to 50%"],["rf","Avoid benzodiazepines outside alcohol or benzodiazepine withdrawal.<sup class=\"cite\"><a href=\"#r-s25-80\">80<\/a><\/sup>","Outside alcohol or benzodiazepine withdrawal"],["do","Analgesia first, with as little sedation as possible.<sup class=\"cite\"><a href=\"#r-s25-52\">52<\/a><\/sup>","Minimize sedation, especially benzodiazepines"],["do","Enhanced mobilization or rehabilitation over usual care.<sup class=\"cite\"><a href=\"#r-s25-62\">62<\/a><\/sup>","suggests enhanced mobilization or rehabilitation"],["do","Melatonin is suggested (conditional, low certainty).<sup class=\"cite\"><a href=\"#r-s25-62\">62<\/a><\/sup>","giving melatonin over no melatonin"],["do","Antipsychotics only for distress or danger: in MIND-USA, haloperidol and ziprasidone did not reduce days with delirium.<sup class=\"cite\"><a href=\"#r-s25-82\">82<\/a><\/sup>","The median number of days alive without delirium"]],"x26-19":[["dx","ICH: sudden headache, often during activity, with sudden, progressive deficits; small bleeds can mimic ischemic stroke.<sup class=\"cite\"><a href=\"#r-s26-49\">49<\/a><\/sup>","Symptoms typically begin with a sudden headache"],["dx","SAH: severe headache that peaks within seconds; a ruptured berry aneurysm causes about 85% of spontaneous SAH.<sup class=\"cite\"><a href=\"#r-s26-48\">48<\/a><\/sup>","The headache is usually severe and peaks within seconds"],["dx","A chronic subdural can build over weeks; contusions can enlarge over hours and days.<sup class=\"cite\"><a href=\"#r-s26-32\">32<\/a><\/sup>","A chronic subdural hematoma may appear"],["rf","Blood in the ventricles can cause acute hydrocephalus, which predicts a worse outcome.<sup class=\"cite\"><a href=\"#r-s26-49\">49<\/a><\/sup>","When the blood ruptures into the ventricles"],["rf","Cerebellar hematoma over 3 cm: risk of midline shift or herniation.<sup class=\"cite\"><a href=\"#r-s26-49\">49<\/a><\/sup>","Posterior fossa hemorrhages cause cerebellar"],["rf","SAH: rebleeding is most common within 7 days; vasospasm risk peaks from 72 hours to 10 days.<sup class=\"cite\"><a href=\"#r-s26-48\">48<\/a><\/sup>","Rebleeding occurs most often within 7 days"],["rf","Cerebellar ICH with decline, brainstem compression, hydrocephalus or 15 mL or more: immediate surgical removal.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","For a cerebellar ICH with neurologic deterioration"],["do","Frequent neuro checks for up to 72 hours after admission.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","It calls frequent neurologic assessments"],["do","Treat low glucose; treat high glucose above 180 to 200 mg/dL.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","Glucose monitoring and treating hypoglycemia"],["do","Continuous EEG for at least 24 hours is reasonable; no prophylactic antiseizure drugs.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","Continuous electroencephalogram (EEG) for at least 24 hours"],["do","No corticosteroids for raised ICP.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","Corticosteroids should not be given for raised ICP"],["do","With a DNAR order, limiting other treatment unasked is linked to higher mortality.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","Limiting other medical and surgical treatment"]],"x26-28":[["dx","Status epilepticus: seizure activity for 5 minutes or more, or repeated seizures without return to baseline.<sup class=\"cite\"><a href=\"#r-s26-58\">58<\/a><\/sup>","Status epilepticus is seizure activity lasting 5"],["do","First line at 5 to 20 minutes: lorazepam 0.1 mg/kg IV (max 4 mg, may repeat once), midazolam 10 mg IM (over 40 kg), or diazepam 0.15 to 0.2 mg/kg IV (max 10 mg).<sup class=\"cite\"><a href=\"#r-s26-58\">58<\/a><\/sup>","Lorazepam 0.1 mg/kg IV"],["do","Second line at 20 to 40 minutes: fosphenytoin, valproate or levetiracetam, equally effective in ESETT.<sup class=\"cite\"><a href=\"#r-s26-58\">58<\/a>,<a href=\"#r-s26-74\">74<\/a><\/sup>","Fosphenytoin 20 mg PE/kg"]],"x26-30":[["rf","ICH: avoid dropping systolic pressure below 130 mm Hg, and avoid large swings.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","lowering to a target of 140"],["rf","SAH: do not fluid-restrict; it worsens delayed cerebral ischemia.<sup class=\"cite\"><a href=\"#r-s26-43\">43<\/a><\/sup>","Do not fluid-restrict after SAH"],["do","ICH with systolic 150 to 220 mm Hg: target 140 (range 130 to 150), started within 2 hours.<sup class=\"cite\"><a href=\"#r-s26-21\">21<\/a><\/sup>","lowering to a target of 140"],["do","Reverse anticoagulants fast: vitamin K plus 4-factor PCC for warfarin, 4-factor PCC for factor Xa inhibitors, idarucizumab for dabigatran, protamine for heparin.<sup class=\"cite\"><a href=\"#r-s26-77\">77<\/a><\/sup>","Reverse anticoagulants fast"],["do","SAH: the aneurysm is secured within 24 hours.<sup class=\"cite\"><a href=\"#r-s26-43\">43<\/a><\/sup>","Secure the aneurysm within 24 hours"],["do","Nimodipine 60 mg every 4 hours for 21 days, by mouth or tube only, never IV.<sup class=\"cite\"><a href=\"#r-s26-43\">43<\/a>,<a href=\"#r-s26-78\">78<\/a><\/sup>","Nimodipine 60 mg every 4 hours"]],"x27-22":[["dx","Hypernatremia: sodium above 145 mEq/L, in the ICU usually a shortage of free water.<sup class=\"cite\"><a href=\"#r-s27-58\">58<\/a>,<a href=\"#r-s27-59\">59<\/a><\/sup>","Hypernatremia is a serum sodium level above 145"],["dx","Risk factors: invasive ventilation, fever, a diuretic, and more crystalloid.<sup class=\"cite\"><a href=\"#r-s27-59\">59<\/a><\/sup>","Risk factors for moderate or severe ICU-acquired"],["dx","Central DI: 3 to 30 L of urine a day, osmolality usually under 200 mOsm/kg, specific gravity under 1.005.<sup class=\"cite\"><a href=\"#r-s27-64\">64<\/a><\/sup>","Central DI makes 3 to 30 L"],["rf","Brain injury: a high sodium may be the plan (155 to 160 mEq/L may be reasonable); ask the target first.<sup class=\"cite\"><a href=\"#r-s27-66\">66<\/a><\/sup>","The Neurocritical Care Society guideline says"],["rf","0.9% saline carries 154 mmol/L of chloride; large loads cause a normal-gap acidosis.<sup class=\"cite\"><a href=\"#r-s27-62\">62<\/a><\/sup>","0.9% saline carries 154 mmol/L of chloride"],["rf","Chronic or unknown duration: correct over 48 hours, osmolality falling no faster than 0.5 mOsm/L an hour.<sup class=\"cite\"><a href=\"#r-s27-58\">58<\/a><\/sup>","When it is chronic or its duration is unknown"],["do","Water deficit (L) = total body water × (sodium − target) ÷ target; recalculate with each new sodium.<sup class=\"cite\"><a href=\"#r-s27-67\">67<\/a>,<a href=\"#r-s27-68\">68<\/a><\/sup>","Water deficit in liters"],["do","Shock first: restore volume before free water.<sup class=\"cite\"><a href=\"#r-s27-60\">60<\/a><\/sup>","Shock comes first"],["do","Euvolemic: free water as D5W or 0.45% saline.<sup class=\"cite\"><a href=\"#r-s27-58\">58<\/a><\/sup>","Euvolemic: free water as D5W"],["do","Correct the sodium for hyperglycemia before judging it.<sup class=\"cite\"><a href=\"#r-s27-60\">60<\/a><\/sup>","Measure sodium, potassium, and glucose often"],["do","Neuro checks: thirst, confusion, hyperreflexia, seizures.<sup class=\"cite\"><a href=\"#r-s27-58\">58<\/a><\/sup>","Neuro checks: thirst"]],"x30-1":[["dx","PAWSS of 4 or more: high risk of seizures or DTs.<sup class=\"cite\"><a href=\"#r-s30-2\">2<\/a><\/sup>","A score of 4 or more means high risk"],["dx","CIWA-Ar measures severity and response; it does not diagnose withdrawal.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","It measures how severe withdrawal is"],["dx","CIWA-Ar: under 10 mild, 10 to 18 moderate, 19 or more severe.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","Medication now and closer monitoring"],["rf","Severe withdrawal with seizures or delirium is complicated withdrawal.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","Medication now and closer monitoring"],["rf","Never hold glucose for thiamine: give them in any order or together.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","thiamine and glucose can be given in any order"],["rf","Dexmedetomidine is an adjunct for autonomic signs, not for withdrawal delirium.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","Alpha-2 agonists are adjuncts"],["do","Score every 1 to 4 hours for the first 24 hours in moderate or severe withdrawal, then every 4 to 8 hours.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","ASAM suggests every 1 to 4 hours"],["do","Benzodiazepines first line: they reduce seizures and delirium.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","Benzodiazepines are first-line because"],["do","Thiamine for every ICU withdrawal patient, typically 100 mg IV or IM daily for 3 to 5 days.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","Prophylaxis is typically 100 mg"],["do","Suspected Wernicke encephalopathy: thiamine 200 mg 3 times daily, preferably IV.<sup class=\"cite\"><a href=\"#r-s30-5\">5<\/a><\/sup>","Suspected Wernicke encephalopathy gets 200 mg"],["do","Withdrawal seizure: a fast-acting IV benzodiazepine.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","A fast-acting IV benzodiazepine"],["do","A quiet, evenly lit room.<sup class=\"cite\"><a href=\"#r-s30-1\">1<\/a><\/sup>","quiet, evenly lit room"]]};
  const QG_G = {"dx": "Recognize It", "rf": "Red Flags", "do": "Bedside Checklist"}, K_QG = 'bref.qg', QG_TTL = 12 * 3600 * 1000;
  const QG_ICO = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6h11"/><path d="M9 12h11"/><path d="M9 18h11"/><path d="M3.5 6l1.2 1.2L7 4.8"/><path d="M3.5 12l1.2 1.2L7 10.8"/><path d="M3.5 18l1.2 1.2L7 16.8"/></svg>', QG_CHEV = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>';
  function qgLoad() {
    const o = store.get(K_QG, {}), now = Date.now(); if (!o || typeof o !== 'object') return {};
    Object.keys(o).forEach((k) => { if (!o[k] || !Array.isArray(o[k].k) || now - o[k].t > QG_TTL) delete o[k]; });
    return o;
  }
  function qgSave(o) { if (Object.keys(o).length) store.set(K_QG, o); else try { localStorage.removeItem(K_QG); } catch (e) {} }
  function qgSync() {
    const o = qgLoad();
    $$('.qg', page).forEach((q) => {
      const on = (o[q.dataset.qg] || {}).k || [];
      $$('.qgi', q).forEach((li) => { const v = on.indexOf(li.dataset.k) >= 0; li.classList.toggle('on', v); $('.qgck', li).setAttribute('aria-checked', v ? 'true' : 'false'); });
      $('.qgclr', q).hidden = !on.length;
    });
  }
  function addQG(sec) {
    $$('h3[id]', sec).forEach((h) => {
      const rows = QG[h.id]; if (!rows) return;
      const els = [];
      for (let n = h.nextElementSibling; n && !/^H[23]$/.test(n.tagName); n = n.nextElementSibling) { if (n.matches('p, li, td, th, .box')) els.push(n); els.push(...$$('p, li, td, th, .box', n)); }
      const txt = (e) => e.textContent.replace(/\s+/g, ' ');
      let nid = 0;
      const target = (ph) => {
        const e = els.find((x) => txt(x).indexOf(ph) >= 0); if (!e) return '';
        if (!e.id) e.id = 'qg-' + h.id + '-' + (++nid);
        return e.id;
      };
      const box = document.createElement('div'); box.className = 'qg ui'; box.dataset.qg = h.id;
      box.setAttribute('role', 'group'); box.setAttribute('aria-labelledby', 'qgh-' + h.id);
      let html = '<div class="qghd"><span class="qgic">' + QG_ICO + '</span><p class="qgtitle" role="heading" aria-level="4" id="qgh-' + h.id + '">Quick Guide</p>' +
        '<button type="button" class="qgclr" hidden>Clear checks</button></div><p class="qgnote">Key points from this subsection, with its sources. Checks clear after 12 hours.</p>';
      Object.keys(QG_G).forEach((g) => {
        const rs = rows.map((r, k) => [r, k]).filter((x) => x[0][0] === g); if (!rs.length) return;
        html += '<div class="qgcard qg-' + g + '"><p class="qgch" role="heading" aria-level="5">' + QG_G[g] + '</p><ul class="qgl">' + rs.map(([r, k]) => {
          const t = target(r[2]), lid = 'qgt-' + h.id + '-' + k;
          return '<li class="qgi" data-k="' + k + '"><button type="button" class="qgck" role="checkbox" aria-checked="false" aria-labelledby="' + lid + '"></button>' +
            '<span class="qgtx" id="' + lid + '">' + r[1] + '</span>' + (t ? '<a class="qggo" href="#' + t + '" aria-label="Read this in the text">' + QG_CHEV + '</a>' : '<span></span>') + '</li>';
        }).join('') + '</ul></div>';
      });
      box.innerHTML = html;
      const j = h.nextElementSibling; (j && j.classList.contains('jump') ? j : h).after(box);
    });
    qgSync();
  }
  page.addEventListener('click', (e) => {
    const q = e.target.closest && e.target.closest('.qg'); if (!q) return;
    if (e.target.closest('.qgclr')) {
      const o = qgLoad(), was = o[q.dataset.qg]; delete o[q.dataset.qg]; qgSave(o); qgSync();
      if (was) toast('Checks cleared.', 'Undo', () => { const p = qgLoad(); p[q.dataset.qg] = was; qgSave(p); qgSync(); });
      return;
    }
    if (e.target.closest('a')) return;
    const li = e.target.closest('.qgi'); if (!li) return;
    const sel = window.getSelection && window.getSelection(); if (sel && !sel.isCollapsed && String(sel).trim() && !e.target.closest('.qgck')) return;
    const o = qgLoad(), r = o[q.dataset.qg] || { t: 0, k: [] }, i = r.k.indexOf(li.dataset.k);
    if (i >= 0) r.k.splice(i, 1); else r.k.push(li.dataset.k);
    r.t = Date.now(); if (r.k.length) o[q.dataset.qg] = r; else delete o[q.dataset.qg];
    qgSave(o); qgSync();
  });
  function mountSection(sec, i) {      // call once the section is in the page
    $$('img', sec).forEach((im) => { im.loading = 'lazy'; im.decoding = 'async'; });
    addStars(sec, i); syncStars(); addRead(sec, i); addJumps(sec, i); addQG(sec);
    SECTXT[i] = textOf(sec);
    applyHighlights(sec, i);
  }
  function chNav(i) {
    const nav = document.createElement('div'); nav.className = 'chnav ui';
    const p = i > 0 ? CH[i - 1] : null, n = i < CH.length - 1 ? CH[i + 1] : null;
    nav.innerHTML = (p ? '<button data-go="' + p.id + '"><small>&larr; Previous</small><b>' + esc(label(p)) + '</b></button>' : '<button data-act="home"><small>&larr; Back to</small><b>Home</b></button>') +
      (n ? '<button class="nx" data-go="' + n.id + '"><small>Next &rarr;</small><b>' + esc(label(n)) + '</b></button>' : '');
    return nav;
  }
  function copyLine() {
    const cr = document.createElement('p'); cr.className = 'copy ui'; cr.innerHTML = COPY + ' &middot; <a href="#/terms" data-go="terms">Disclaimer</a> &middot; <a href="#" data-act="feedback">Contact the author</a>'; return cr;
  }
  // continuous scrolling: the next chapter is added below as you near the end; far-behind chapters are removed
  let sentinel = null;
  const io = ('IntersectionObserver' in window) ? new IntersectionObserver((es) => { if (es.some((x) => x.isIntersecting)) fillAhead(); }, { rootMargin: '0px 0px 1600px 0px' }) : null;
  function prevTop() {          // updated in place, so the page above the reader never changes height
    let box = $('#prevtop');
    if (!box) { box = document.createElement('div'); box.id = 'prevtop'; box.className = 'chnav ui'; page.insertBefore(box, page.firstChild); }
    const first = $('section.chap', page); const i = first ? +first.dataset.ci : 0;
    if (box.dataset.ci === String(i)) return;
    const before = first ? first.getBoundingClientRect().top : 0;
    box.dataset.ci = i;
    box.innerHTML = i > 0 ? '<button data-go="' + CH[i - 1].id + '"><small>&uarr; Previous</small><b>' + esc(label(CH[i - 1])) + '</b></button>' : '';
    if (first) window.scrollBy(0, first.getBoundingClientRect().top - before);
  }
  function appendNext() {
    const secs = $$('section.chap', page); if (!secs.length) return false;
    const n = +secs[secs.length - 1].dataset.ci + 1;
    if (n >= CH.length) {
      if (sentinel) { if (io) io.unobserve(sentinel); sentinel.replaceWith(chNav(CH.length - 1)); sentinel = null; }
      return false;
    }
    const sec = makeSection(n); $('#content').appendChild(sec); mountSection(sec, n);
    sec.appendChild(copyLine());
    // keep the page light: drop chapters that are well behind the reader
    let all = $$('section.chap', page);
    while (all.length > 4) {
      const f = all[0], fi = +f.dataset.ci;
      if (fi === cur || f.getBoundingClientRect().bottom > -200) break;
      const ref = all[1], before = ref.getBoundingClientRect().top;
      f.remove(); delete SECTXT[fi];
      window.scrollBy(0, ref.getBoundingClientRect().top - before);
      all = all.slice(1);
    }
    prevTop();
    return true;
  }
  function fillAhead() {
    let k = 0;
    while (sentinel && k < 3 && sentinel.getBoundingClientRect().top < window.innerHeight + 1600) { if (!appendNext()) break; k++; }
  }
  function renderChapter(i) {
    cur = i;
    if (io && sentinel) io.unobserve(sentinel);
    sentinel = null;
    Object.keys(SECTXT).forEach((k) => delete SECTXT[k]);
    page.innerHTML = '';
    const root = document.createElement('div'); root.id = 'content';
    page.appendChild(root);
    const sec = makeSection(i); root.appendChild(sec); mountSection(sec, i);
    if (continuous()) {
      sec.appendChild(copyLine());
      prevTop();
      sentinel = document.createElement('div'); sentinel.className = 'sentinel ui'; page.appendChild(sentinel);
      if (io) io.observe(sentinel);
      requestAnimationFrame(fillAhead);
    } else {
      page.appendChild(chNav(i));
      page.appendChild(copyLine());
    }
    setBar(i); markToc(i); renderQuick();
  }
  function reflow() {           // the scrolling setting changed: redraw the current chapter at the same place
    if (cur < 0) return;
    const pos = store.get(K_POS, null), i = cur;
    renderChapter(i);
    requestAnimationFrame(() => requestAnimationFrame(() => { if (pos && pos.ch === CH[i].id) restoreRatio(i, pos.r || 0); onScroll(); }));
  }
  function secTop(el) { return el.getBoundingClientRect().top + window.scrollY; }
  function restoreRatio(i, r) {
    const sec = secOf(i); if (!sec) return;
    window.scrollTo(0, Math.max(0, secTop(sec) + r * sec.offsetHeight - window.innerHeight * 0.3));
  }

  // ---------- routing ----------
  // #/<chapterId> or #/<chapterId>/<targetId>; empty = home
  let pending = null;            // {hit:[s,e]} or {hl:id} applied after render
  const backStack = [];
  function parse() {
    const h = decodeURIComponent(location.hash.replace(/^#\/?/, ''));
    if (!h) return { ch: -1 };
    if (h === 'terms') return { ch: -2 };
    if (h === 'about') return { ch: -3 };
    if (h === 'faq') return { ch: -4 };
    if (h === 'tools') return { ch: -5 };
    if (h === 'lookup') return { ch: -6 };
    if (h === 'review') return { ch: -7 };
    if (h === 'quiz') return { ch: -8 };
    if (h === 'exam') return { ch: -9 };
    if (h === 'scenarios') return { ch: -10 };
    if (h === 'news') return { ch: -11 };
    if (h === 'unit') return { ch: -12 };
    if (h === 'mock') return { ch: -13 };
    const [a, b] = h.split('/');
    if (BYID[a] != null) return { ch: BYID[a], t: b || null };
    if (IDMAP[a] != null) return { ch: IDMAP[a], t: a };
    return { ch: -1 };
  }
  function route(scrollY) {
    NAV.href = location.href;
    a11yNav();
    if (!pinned()) drawer.classList.remove('open');
    if (!$('#search').hidden || !$('#notes').hidden || !$('#hlpop').hidden || !$('#settings').hidden || !$('#outline').hidden || !scrim.hidden) closeAll();
    $('#fab').hidden = true;
    const r = parse();
    if (r.ch === -2) { renderTerms(); updateBack(); return; }
    if (r.ch === -3) { renderAbout('about', 'About this app'); updateBack(); return; }
    if (r.ch === -4) { renderAbout('faq', 'Questions and answers'); updateBack(); return; }
    if (r.ch === -5) { renderTools(); updateBack(); return; }
    if (r.ch === -6) { renderLookup(scrollY); updateBack(); return; }
    if (r.ch === -7) { rvShow = false; renderReview(); window.scrollTo(0, 0); updateBack(); return; }
    if (r.ch === -8) { renderQuiz(); window.scrollTo(0, 0); updateBack(); return; }
    if (r.ch === -9) { renderExam(); window.scrollTo(0, 0); updateBack(); return; }
    if (r.ch === -10) { renderScen(scrollY); updateBack(); return; }
    if (r.ch === -11) { renderNews(); updateBack(); return; }
    if (r.ch === -12) { renderUnit(); updateBack(); return; }
    if (r.ch === -13) { renderMock(); window.scrollTo(0, 0); updateBack(); return; }
    if (r.ch < 0) { renderHome(); updateBack(); return; }
    const loaded = continuous() && secOf(r.ch);
    if (r.ch !== cur && !loaded) renderChapter(r.ch);
    else { unwrap('mark.hit', page); if (r.ch !== cur) { cur = r.ch; setBar(cur); markToc(cur); } }
    const done = () => {
      if (pending && pending.hit) {
        const ms = wrapRange(secOf(r.ch), pending.hit[0], pending.hit[1], () => { const m = document.createElement('mark'); m.className = 'hit flash'; return m; });
        if (ms[0]) { openAns(ms[0]); ms[0].scrollIntoView({ block: 'center' }); }
      } else if (pending && pending.hl) {
        const m = $('mark.hl[data-h="' + pending.hl + '"]');
        if (m) { openAns(m); m.scrollIntoView({ block: 'center' }); $$('mark.hl[data-h="' + pending.hl + '"]').forEach((x) => x.classList.add('flash')); }
      } else if (pending && pending.ratio != null) {
        restoreRatio(r.ch, pending.ratio);
      } else if (r.t && document.getElementById(r.t)) {
        const el = document.getElementById(r.t);
        openAns(el); el.scrollIntoView({ block: 'start' });
        if (el.tagName !== 'H2' && !el.classList.contains('partdiv')) { el.classList.add('flash'); }
      } else if (typeof scrollY === 'number') window.scrollTo(0, scrollY);
      else if (secOf(r.ch) && secOf(r.ch) !== $('section.chap', page)) window.scrollTo(0, secTop(secOf(r.ch)));
      else window.scrollTo(0, 0);
      pending = null; onScroll();
    };
    requestAnimationFrame(() => requestAnimationFrame(done));
    updateBack();
  }
  function go(hash, opts) {
    opts = opts || {};
    try { history.replaceState({ y: window.scrollY }, '', location.href); } catch (e) {}
    if (opts.back) backStack.push({ hash: location.hash, label: cur >= 0 ? label(CH[cur]) : ($('#content', page) ? $('#bartitle').textContent : 'Home') });
    else if (!opts.keep) backStack.length = 0;   // moving on through the menu or chapter buttons clears the Back button
    pending = opts.pending || null;
    if (location.hash === hash) { route(); return; }
    history.pushState({}, '', hash || location.pathname + location.search);
    route();
  }
  window.addEventListener('popstate', (e) => {
    if (!$('#fcPop').hidden && ($('#fcQ').value.trim() || $('#fcA').value.trim())) {   // B5: a back swipe would lose the card
      history.pushState({}, '', NAV.href); toast('Your card is still open. Save it, or tap Cancel to discard it.'); return;
    }
    const top = backStack[backStack.length - 1];
    if (top && top.hash === location.hash) backStack.pop();
    route(e.state && typeof e.state.y === 'number' ? e.state.y : undefined);
  });
  function updateBack() {
    syncBbar();
    const b = $('#backchip'); const top = backStack[backStack.length - 1];
    if (top && top.hash !== location.hash) { b.hidden = false; b.textContent = '← Back to ' + top.label; }
    else b.hidden = true;
    document.body.classList.toggle('hasback', !b.hidden);
  }
  $('#backchip').addEventListener('click', () => history.back());
  const chHash = (i, t) => '#/' + CH[i].id + (t ? '/' + t : '');

  // ---------- clicks in content and UI ----------
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]:not([data-go]):not([data-act])');
    if (a && page.contains(a)) {
      const id = decodeURIComponent(a.getAttribute('href').slice(1));
      if (IDMAP[id] != null) { e.preventDefault(); const i = IDMAP[id]; go(CH[i].id === id ? chHash(i) : chHash(i, id), { back: true }); }
      else if (id && document.getElementById(id) && page.contains(document.getElementById(id))) { e.preventDefault(); const t = document.getElementById(id); t.scrollIntoView({ block: 'start' }); t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 1600); }
      return;
    }
    const pb = e.target.closest('[data-pin]');
    if (pb) { e.preventDefault(); setPin(pb.dataset.pin, !isPinned(pb.dataset.pin)); return; }
    const m = e.target.closest('mark.hl');
    if (m && page.contains(m)) { const s = window.getSelection(); if (!s || s.isCollapsed) { openHl(m.dataset.h); return; } }
    const g = e.target.closest('[data-go]');
    if (g) { e.preventDefault(); closeAll(); if (g.dataset.go === 'terms') { const m = $('#discModal'); if (!m.hidden) return; } go('#/' + g.dataset.go, (g.dataset.go === 'terms' || g.dataset.go === 'about' || g.dataset.go === 'faq' || g.dataset.go === 'tools' || g.dataset.go === 'lookup' || g.dataset.go === 'review' || g.dataset.go === 'quiz' || g.dataset.go === 'exam' || g.dataset.go === 'scenarios' || g.dataset.go === 'news' || g.dataset.go === 'unit' || g.dataset.go === 'mock') ? { back: cur >= 0 } : (cur < 0 && page.contains(g) && $('#content', page)) ? { back: true } : {}); return; }
    const act = e.target.closest('[data-act]');
    if (act) {
      const k = act.dataset.act;
      if (k === 'feedback' || k === 'notes') e.preventDefault();
      if (k === 'toc') openDrawer(); else if (k === 'search') openSearch(); else if (k === 'home') { closeAll(); go(''); }
      else if (k === 'notes') openNotes(); else if (k === 'feedback') { closeAll(); sendFeedback(null); }
      else if (k === 'openpin') { const w = place(act.dataset.id); if (w) { closeAll(); go(chHash(w.i, w.sub ? w.sub.id : null)); } }
      else if (k === 'recent') { const r = REC.find((x) => x.ch === act.dataset.ch); if (r && BYID[r.ch] != null) { closeAll(); go(chHash(BYID[r.ch]), { pending: { ratio: r.r || 0 } }); } }
      else if (k === 'unpin') setPin(act.dataset.id, false);
      else if (k === 'pinedit') { shelfEdit = !shelfEdit; renderShelf(); }
      else if (k === 'level') {
        setLevel(act.dataset.v);
        if (!$('#tourSheet').hidden) { $$('#tourBody [data-act="level"]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.v === level()))); const n = $('#tourLvlNote'); if (n) n.textContent = lvNote(level()); }
      }
      else if (k === 'readmark') readMark(act.dataset.id);
      else if (k === 'recommend') { closeAll(); recommend(); }
      else if (k === 'printpart') printPart(+act.dataset.ci, act.dataset.sub || null);
      else if (k === 'topicsheet') printPart(+act.dataset.ci, act.dataset.sub || null, true);
      else if (k === 'printchoice') prOpen(act);
      else if (k === 'calcback') { const cj = $('#calc-jump'); if (cj) { cj.scrollIntoView({ block: 'start' }); const a1 = $('a', cj); if (a1) a1.focus({ preventScroll: true }); } }
      else if (k === 'backlist') { const bl = act.closest('.backlist'); if (bl && bl._box) { bl._box.scrollIntoView({ block: 'start' }); const s1 = $('select', bl._box); if (s1) s1.focus({ preventScroll: true }); } }
      else if (k === 'alldrugs') { const dv = $('details.drugov', page); if (dv) { dv.open = true; dv.scrollIntoView({ block: 'start' }); const sm = $('summary', dv); if (sm) sm.focus({ preventScroll: true }); } }
      else if (k === 'ovjump') { const dv = act.closest('details.drugov'); if (dv && dv._groups) jumpTo(dv._groups[+act.dataset.g].items[+act.dataset.k]); }
      else if (k === 'tour') { closeAll(); showTour(); }
      else if (k === 'settings') $('#setBtn').click();
      else if (k === 'unitclear') { const was = unitGet(); if (!Object.keys(was).some((x) => String(was[x] || '').trim())) return; store.set(K_UNIT, {}); renderUnit(); unitRefresh(); toast('My unit notes cleared.', 'Undo', () => { store.set(K_UNIT, was); if ($('.unit', page)) renderUnit(); unitRefresh(); }); }
      else if (k === 'rvmark') { const sc = act.closest('section.chap'); if (sc) rvMark(act.dataset.k, +sc.dataset.ci); }
      else if (k === 'rvshow') { rvShow = true; renderReview(); const a = $('.rvans', page); if (a) a.scrollIntoView({ block: 'nearest' }); }
      else if (k === 'rvgot' || k === 'rvmiss') rvGrade(k === 'rvgot');
      else if (k === 'qzshow') { if (qz) { qz.show = true; renderQuiz(); const a = $('.rvans', page); if (a) a.scrollIntoView({ block: 'nearest' }); } }
      else if (k === 'qzgot' || k === 'qzmiss') qzGrade(k === 'qzgot');
      else if (k === 'qzweak') qzStart('weak');
      else if (k === 'qzmix') qzStart('mix');
      else if (k === 'qzsec') qzStart('sec', +act.dataset.ci);
      else if (k === 'qzscen') { if (location.hash !== '#/quiz') go('#/quiz', { back: true }); qzStart('scen'); }
      else if (k === 'qzdom') { if (location.hash !== '#/quiz') go('#/quiz', { back: true }); qzStart('dom', +act.dataset.d); }
      else if (k === 'exsave') exSave();
      else if (k === 'exclear') { const was = store.get(K_EXAM, ''); store.set(K_EXAM, ''); renderExam(); toast('Examination date cleared.', 'Undo', () => { store.set(K_EXAM, was); if ($('.exam', page)) renderExam(); }); }
      else if (k === 'qzagain') { if (qz) { if (qz.tm) qzStartTimed(qz.cnt); else qzStart(qz.mode, qz.ci); } }
      else if (k === 'qzend') { if (qz) { if (!qz.n) qz = null; else qz.items = qz.items.slice(0, qz.n); renderQuiz(); window.scrollTo(0, 0); } }
      else if (k === 'qzhome') { qz = null; renderQuiz(); window.scrollTo(0, 0); }
      else if (k === 'qztimed' || k === 'qzpause' || k === 'qzclockoff' || k.indexOf('mk') === 0) mqAct(k, act);
      else if (k === 'rvdel') { const k2 = act.dataset.k, was = REV.slice(); REV = REV.filter((r) => r.k !== k2); saveRev(); rvShow = false; renderReview(); toast('Removed from Review.', 'Undo', () => { REV = was; saveRev(); if ($('.review', page)) renderReview(); }); }
      else if (k === 'fcedit') { const c = fcGet(act.dataset.id); if (c) openFc({ id: c.id, q: c.q, a: c.a, w: c.w }); }
      else if (k === 'fcdel') fcDelete(act.dataset.id);
      else if (k === 'fcback') { const c = fcGet(act.dataset.id); if (c && !inRev('fc.' + c.id)) { REV.push({ k: 'fc.' + c.id, ch: c.ch || '', box: 0, due: today(), add: Date.now() }); saveRev(); rvShow = false; renderReview(); toast('Back in Review. It is due today.'); } }
      else if (k === 'rvopen') { e.preventDefault(); go(chHash(+act.dataset.ch, act.dataset.id), { back: true }); }
      else if (k === 'nextpearl') { pearlShift++; renderPearl($('.home', page)); }
      else if (k === 'opensearch') openSearch();
      else if (k === 'lktab') { lk.tab = act.dataset.v === 'inf' ? 'inf' : 'labs'; lk.q = ''; lk.spec = 'all'; go('#/lookup'); }
      else if (k === 'recclear') { const was = REC; REC = []; store.set(K_REC, REC); renderShelf(); renderQuick(); toast('Recently viewed cleared.', 'Undo', () => { REC = was; store.set(K_REC, REC); renderShelf(); renderQuick(); }); }
      else if (k === 'resume') { const pos = store.get(K_POS, null); if (pos && BYID[pos.ch] != null) go(chHash(BYID[pos.ch]), { pending: { ratio: pos.r || 0 } }); }
    }
  });

  // ---------- contents drawer ----------
  const drawer = $('#drawer'), scrim = $('#scrim');
  const pinned = () => window.matchMedia('(min-width: 1100px)').matches;
  function buildToc() {
    // one collapsible group per part (plus front and back matter), so the menu stays short
    const list = $('#toclist'); let html = '', grp, open = false, g = 0;
    const chev = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 6 15 12 9 18"/></svg>';
    const start = (head, navy) => {
      html += (open ? '</div></div>' : '') + '<div class="tgrp" data-g="' + g + '"><button class="tocgrp tg" aria-expanded="false"' + (navy ? ' style="background:var(--navy)"' : '') + '>' +
        '<span class="tgt">' + head + '</span>' + chev + '</button><div class="tgbody" hidden>';
      open = true; g++;
    };
    const row = (i, num, title) => '<div class="tocrow" data-i="' + i + '"><a href="' + chHash(i) + '" data-go="' + CH[i].id + '"><span class="n">' + num + '</span><span>' + title + '</span></a>' +
      (CH[i].subs && CH[i].subs.length ? '<button class="exp" aria-expanded="false" aria-label="Show subsections">' + chev + '</button>' : '') + '</div>';
    CH.forEach((c, i) => {
      if (c.kind === 'part') { start('<span>' + esc(c.label) + '</span>' + esc(c.title)); grp = undefined; html += row(i, '', '<i>Part overview</i>'); return; }
      if (c.group && c.group !== grp) { grp = c.group; start(esc(grp), true); }
      html += row(i, esc(c.num || ''), esc(c.title));
    });
    list.innerHTML = html + (open ? '</div></div>' : '');
    list.addEventListener('click', (e) => {
      const t = e.target.closest('.tg');
      if (t) { e.preventDefault(); e.stopPropagation(); toggleGroup(t.parentNode); return; }
      const b = e.target.closest('.exp'); if (!b) return;
      e.preventDefault(); e.stopPropagation();
      toggleSubs(b.closest('.tocrow'));
    });
    $$('#toclist a[data-go]').forEach((a) => a.addEventListener('click', (e) => e.preventDefault()));
  }
  function toggleGroup(gr, force) {
    const b = $('.tg', gr), body = $('.tgbody', gr);
    const on = force != null ? force : b.getAttribute('aria-expanded') !== 'true';
    b.setAttribute('aria-expanded', String(on)); body.hidden = !on;
  }
  function toggleSubs(row, force) {
    const b = $('.exp', row); if (!b) return;
    let ul = row.nextElementSibling && row.nextElementSibling.classList.contains('subs') ? row.nextElementSibling : null;
    const open = force != null ? force : b.getAttribute('aria-expanded') !== 'true';
    if (open && !ul) {
      const i = +row.dataset.i; ul = document.createElement('ul'); ul.className = 'subs';
      ul.innerHTML = CH[i].subs.map((s) => '<li><a href="' + chHash(i, s.id) + '" data-sub="' + s.id + '" data-ci="' + i + '"><b>' + esc(s.num) + '</b>' + esc(s.t) + '</a></li>').join('');
      row.after(ul);
      ul.addEventListener('click', (e) => { const a = e.target.closest('a'); if (!a) return; e.preventDefault(); closeAll(); go(chHash(+a.dataset.ci, a.dataset.sub)); });
    }
    if (ul) ul.hidden = !open;
    b.setAttribute('aria-expanded', String(open));
  }
  function markToc(i) {
    const mine = i >= 0 ? $('#toclist .tocrow[data-i="' + i + '"]') : null, g = mine ? mine.closest('.tgrp') : null;
    if (g !== markToc.g) { $$('#toclist .tgrp').forEach((x) => toggleGroup(x, x === g)); markToc.g = g; }   // open the part being read
    $$('#toclist .tocrow').forEach((r) => { const on = +r.dataset.i === i; r.classList.toggle('cur', on); if (!on && $('.exp[aria-expanded="true"]', r)) toggleSubs(r, false); });
    const row = $('#toclist .tocrow[data-i="' + i + '"]');
    if (row) { toggleSubs(row, true); if (pinned()) row.scrollIntoView({ block: 'nearest' }); }
  }
  function setCollapsed(on) {
    document.body.classList.toggle('collapsed', on);
    store.set('bref.sidebar', on ? 'hidden' : 'shown');
    $('#menuBtn').setAttribute('aria-label', pinned() ? (on ? 'Show contents' : 'Hide contents') : 'Contents');
  }
  function openDrawer() {
    if (pinned()) { setCollapsed(!document.body.classList.contains('collapsed')); return; }
    renderQuick(); drawer.classList.add('open'); scrim.hidden = false;
    // with pins or history, open at the top so they show first; otherwise at the section being read
    if ($('#tocquick .pitem')) drawer.scrollTop = 0;
    else { const row = $('#toclist .tocrow.cur'); if (row) row.scrollIntoView({ block: 'center' }); }
  }
  function closeAll() {
    if (!pinned()) drawer.classList.remove('open');
    scrim.hidden = true; $('#settings').hidden = true; $('#tsSheet').hidden = true; $('#hlpop').hidden = true; $('#outline').hidden = true; $('#newsSheet').hidden = true; $('#tourSheet').hidden = true; $('#fcPop').hidden = true; $('#bkPop').hidden = true; $('#prPop').hidden = true;
    $('#search').hidden = true; $('#notes').hidden = true; $('#fbModal').hidden = true; $('#fbScrim').hidden = true;
    { const v = $('#zoomView'); if (v && !v.hidden) { v.hidden = true; $('#zmCard').innerHTML = ''; } }
    document.body.style.overflow = '';
  }
  scrim.addEventListener('click', closeAll);
  // UI1a: the bottom toolbar marks where you are: Search, Notes or Aa while that panel is open, Contents while the menu is
  // open or a chapter is on screen, Home on Home. aria-current="page" for Home and Contents in a chapter; "true" for a panel.
  function syncBbar() {
    const bb = $('#bbar'); if (!bb) return;
    const r = parse(), open = (id) => !$(id).hidden;
    const on = (open('#settings') || open('#tsSheet')) ? 'settings' : open('#search') ? 'search' : open('#notes') ? 'notes'
      : (drawer.classList.contains('open') && !pinned()) ? 'toc' : r.ch === -1 ? 'home' : r.ch >= 0 ? 'toc' : '';
    const pageLike = on === 'home' || (on === 'toc' && r.ch >= 0 && !drawer.classList.contains('open'));
    $$('button', bb).forEach((b) => {
      const me = b.dataset.act === on;
      b.classList.toggle('on', me);
      if (me) b.setAttribute('aria-current', pageLike ? 'page' : 'true'); else b.removeAttribute('aria-current');
    });
  }
  try { const mo = new MutationObserver(syncBbar); ['#settings', '#search', '#notes'].forEach((id) => mo.observe($(id), { attributes: true, attributeFilter: ['hidden'] })); mo.observe(drawer, { attributes: true, attributeFilter: ['class'] }); } catch (e) {}
  window.addEventListener('hashchange', syncBbar);
  window.addEventListener('popstate', syncBbar);
  // UI1a: a short slide-in when a new page replaces the old one (CSS .pgin; none under prefers-reduced-motion). Transform only,
  // never opacity, so text contrast is never reduced while it runs.
  try { new MutationObserver(() => { page.classList.remove('pgin'); void page.offsetWidth; page.classList.add('pgin'); }).observe(page, { childList: true }); } catch (e) {}
  page.addEventListener('animationend', (e) => { if (e.target === page) page.classList.remove('pgin'); });

  // ---------- back to top, and the "On this page" outline ----------
  const fab = $('#fab'), outEl = $('#outline');
  const reduceMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function subsOf(i) {               // the subsections that are actually on the page for chapter i
    const sec = secOf(i); if (!sec) return [];
    return (CH[i].subs || []).filter((x) => { const el = document.getElementById(x.id); return el && sec.contains(el); });
  }
  function topOfSection(i) {         // the top of this chapter; tapped again while there, the very top of the page
    const sec = secOf(i); let y = sec && sec !== $('section.chap', page) ? secTop(sec) : 0;
    if (Math.abs(window.scrollY - y) < 40) y = 0;
    window.scrollTo({ top: y, behavior: reduceMotion() ? 'auto' : 'smooth' });
  }
  function syncFab() {               // show the round buttons once the reader is a screen or more down a chapter
    const show = window.scrollY > window.innerHeight;           // N1: every long page, not only the chapters
    fab.hidden = !show;
    if (show) {
      $('#fabOut').hidden = cur < 0 || subsOf(cur).length < 2;
      $('#fabTop').setAttribute('aria-label', cur >= 0 ? 'Back to top of this section' : 'Back to top of this page');
    }
  }
  function openOutline(i) {
    if (i == null || i < 0) return;
    const subs = subsOf(i); if (subs.length < 2) return;
    const line = window.innerHeight * 0.3, here = i === cur ? subAt(i, (el) => el.getBoundingClientRect().top <= line) : null;
    $('#outSec').textContent = label(CH[i]).replace(/\s+/g, ' ');
    let h = '<button class="oitem otop' + (i === cur && !here ? ' cur' : '') + '" type="button" data-top="' + i + '"' + (i === cur && !here ? ' aria-current="location"' : '') + '><span class="n">&uarr;</span><span class="t">Top of this section' + (i === cur && !here ? '<small>You are here</small>' : '') + '</span></button>';
    subs.forEach((x) => {
      const on = !!here && here.id === x.id;
      h += '<button class="oitem' + (on ? ' cur' : '') + '" type="button" data-i="' + i + '" data-id="' + esc(x.id) + '"' + (on ? ' aria-current="location"' : '') + '><span class="n">' + esc(x.num || '') + '</span><span class="t">' + esc(x.t) + (on ? '<small>You are here</small>' : '') + '</span></button>';
    });
    $('#outList').innerHTML = h;
    closeAll(); outEl.hidden = false; scrim.hidden = false;
    outEl.scrollTop = 0;
    const c = $('.oitem.cur', outEl); if (c) outEl.scrollTop = Math.max(0, c.offsetTop - outEl.clientHeight / 2 + c.offsetHeight / 2);
  }
  $('#fabTop').addEventListener('click', () => { if (cur >= 0) topOfSection(cur); else window.scrollTo({ top: 0, behavior: reduceMotion() ? 'auto' : 'smooth' }); });
  $('#fabOut').addEventListener('click', () => openOutline(cur));
  $('#outClose').addEventListener('click', closeAll);
  page.addEventListener('click', (e) => {
    const b = e.target.closest('.outbtn'); if (!b) return;
    const sec = b.closest('section.chap'); openOutline(sec ? +sec.dataset.ci : cur);
  });
  $('#outList').addEventListener('click', (e) => {
    const b = e.target.closest('.oitem'); if (!b) return;
    closeAll();
    if (b.dataset.top != null) { topOfSection(+b.dataset.top); return; }
    go(chHash(+b.dataset.i, b.dataset.id), { back: true });
  });
  $('#menuBtn').addEventListener('click', openDrawer);
  $('#bartitle').addEventListener('click', () => (pinned() ? window.scrollTo({ top: 0, behavior: reduceMotion() ? 'auto' : 'smooth' }) : openDrawer()));
  function syncPinned() {
    document.body.classList.toggle('pinned', pinned());
    if (pinned()) drawer.classList.add('open'); else if (scrim.hidden) drawer.classList.remove('open');
    setCollapsed(pinned() && store.get('bref.sidebar', 'shown') === 'hidden');
  }
  window.matchMedia('(min-width: 1100px)').addEventListener('change', syncPinned);

  // ---------- reading position and progress ----------
  let ticking = false;
  function onScroll() {
    if (ticking) return; ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      syncFab();
      if (cur < 0) return;
      const line = window.innerHeight * 0.3;
      if (continuous()) {           // which chapter is the reader in now?
        const secs = $$('section.chap', page);
        let at = secs.find((x) => { const b = x.getBoundingClientRect(); return b.top <= line && b.bottom > line; });
        if (!at && secs.length) at = secs[secs[0].getBoundingClientRect().top > line ? 0 : secs.length - 1];
        const i = at ? +at.dataset.ci : cur;
        if (i !== cur) {
          cur = i; setBar(i); markToc(i);
          try { history.replaceState(history.state, '', chHash(i)); } catch (e) {}
          updateBack();
        }
        fillAhead();
      }
      const sec = secOf(cur); if (!sec) return;
      const b = sec.getBoundingClientRect();
      const r = Math.max(0, Math.min(1, (line - b.top) / Math.max(1, b.height)));
      $('#prog i').style.width = (r * 100).toFixed(1) + '%';
      store.set(K_POS, { ch: CH[cur].id, r: r });
      noteRecent(cur, r);
      noteRead(cur, sec);
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  // ---------- search ----------
  const sIn = $('#q'), sOut = $('#results');
  function openSearch() {
    closeAll(); hxClose(true); $('#search').hidden = false; document.body.style.overflow = 'hidden';
    setTimeout(() => sIn.focus(), 30);
    filt = 'all'; loose = false; secView = false;
    runSearch();
    syncClr();
  }
  $('#searchBtn').addEventListener('click', openSearch);
  $('#searchClose').addEventListener('click', closeAll);
  let sT = 0;
  const qClr = $('#qClear');
  const syncClr = () => { qClr.hidden = !sIn.value; };
  sIn.addEventListener('input', () => { loose = false; syncClr(); clearTimeout(sT); sT = setTimeout(runSearch, 180); });
  qClr.addEventListener('click', () => { sIn.value = ''; loose = false; syncClr(); clearTimeout(sT); runSearch(); sIn.focus(); });
  // smarter search: Glossary abbreviations + bedside nicknames (META.syn), any-order words, typo help, recent searches
  const SYN = META.syn || {}, GLOSS = META.gloss;
  const K_RS = 'bref.searches', RS_MAX = 40, RS_CHIPS = 8, K_RST = 'bref.searchtimes', K_RSK = 'bref.searchkeep';   // SH1: up to 40 past searches, with the time of each
  let RS = store.get(K_RS, []); if (!Array.isArray(RS)) RS = [];
  let RST = store.get(K_RST, {}); if (!RST || typeof RST !== 'object') RST = {};
  let rsKeep = store.get(K_RSK, true) !== false;
  let loose = false, rsUndo = null, secView = false;
  const isW = (c) => !!c && /[a-z0-9]/i.test(c);
  function findAll(L, p, whole, cap) {      // L lower-cased text; whole: only where p is a whole word
    const out = []; if (!p) return out;
    let i = L.indexOf(p);
    while (i >= 0 && out.length < cap) {
      if (!whole || (!isW(L[i - 1]) && !isW(L[i + p.length]))) out.push([i, i + p.length]);
      i = L.indexOf(p, i + 1);
    }
    return out;
  }
  const wordIn = (t, p) => findAll(t.toLowerCase(), p, true, 1).length > 0;
  function synFor(q) { return SYN[q] || (q.length > 3 && /s$/.test(q) && SYN[q.slice(0, -1)]) || null; }
  function saveRecent(s) {
    s = s.trim(); if (!s || !rsKeep) return;
    RS = [s].concat(RS.filter((x) => x.toLowerCase() !== s.toLowerCase())).slice(0, RS_MAX);
    RST[s.toLowerCase()] = Date.now(); rsSave();
  }
  // SH1: Search history panel
  function rsSave() {
    store.set(K_RS, RS);
    const keep = {}; RS.forEach((s) => { const k = s.toLowerCase(); if (RST[k]) keep[k] = RST[k]; }); RST = keep; store.set(K_RST, RST);
  }
  function hxDay(t) {
    if (!t) return 'Earlier';
    const d = new Date(t), n = new Date(), day = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
    const diff = Math.round((day(n) - day(d)) / 864e5);
    if (diff <= 0) return 'Today'; if (diff === 1) return 'Yesterday'; if (diff < 7) return 'This week';
    return d.toLocaleDateString(undefined, { month: 'long', day: 'numeric' });
  }
  const HX_CLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><polyline points="3 3.5 3.5 7.5 7.5 7"/><polyline points="12 7.5 12 12 15 14"/></svg>', HX_X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>';
  function hxRender() {
    const L = $('#hxList');
    if (!RS.length) {
      L.innerHTML = '<p class="hxnone">' + HX_CLOCK + '<b>' + (rsKeep ? 'No searches yet' : 'Search history is off') + '</b>' +
        (rsKeep ? 'When you open a search result, the words you searched for are saved here so you can run them again.' : 'Turn on Keep search history to save searches on this device.') + '</p>';
    } else {
      let h = '', last = null;
      RS.forEach((s) => {
        const g = hxDay(RST[s.toLowerCase()]);
        if (g !== last) { h += (last === null ? '' : '</ul>') + '<h3 class="hxday">' + esc(g) + '</h3><ul class="hxgrp">'; last = g; }
        h += '<li><button class="hxgo" type="button" data-hq="' + esc(s) + '">' + HX_CLOCK + '<span>' + esc(s) + '</span></button><button class="hxdel" type="button" data-hx="' + esc(s) + '" aria-label="Remove ' + esc(s) + '">' + HX_X + '</button></li>';
      });
      L.innerHTML = h + '</ul>';
    }
    $('#hxKeep').checked = rsKeep; $('#hxClear').disabled = !RS.length;
  }
  function hxOpen() {
    const S = $('#search'); hxRender(); $('#hxPanel').hidden = false; $('#hxScrim').hidden = false; sIn.blur();
    requestAnimationFrame(() => requestAnimationFrame(() => S.classList.add('hxopen')));
    $('#hxBtn').setAttribute('aria-expanded', 'true'); setTimeout(() => $('#hxClose').focus({ preventScroll: true }), 60);
  }
  function hxClose(now) {
    const S = $('#search'); if (!S) return; S.classList.remove('hxopen'); $('#hxBtn').setAttribute('aria-expanded', 'false');
    const done = () => { if (!S.classList.contains('hxopen')) { $('#hxPanel').hidden = true; $('#hxScrim').hidden = true; } };
    if (now === true) done(); else setTimeout(done, 280);
  }
  $('#hxBtn').addEventListener('click', () => { if ($('#search').classList.contains('hxopen')) { hxClose(); $('#hxBtn').focus(); } else hxOpen(); });
  $('#hxClose').addEventListener('click', () => { hxClose(); $('#hxBtn').focus(); });
  $('#hxScrim').addEventListener('click', () => hxClose());
  $('#hxPanel').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); hxClose(); $('#hxBtn').focus(); } });
  $('#hxList').addEventListener('click', (e) => {
    const g = e.target.closest('[data-hq]');
    if (g) { sIn.value = g.dataset.hq; loose = false; syncClr(); hxClose(); runSearch(); return; }
    const d = e.target.closest('[data-hx]'); if (!d) return;
    const s = d.dataset.hx, wasRS = RS.slice(), wasT = Object.assign({}, RST);
    RS = RS.filter((x) => x !== s); rsSave(); hxRender(); if (!sIn.value) runSearch();
    toast('Removed “' + s + '”.', 'Undo', () => { RS = wasRS; RST = wasT; rsSave(); hxRender(); if (!sIn.value) runSearch(); });
  });
  $('#hxClear').addEventListener('click', () => {
    const wasRS = RS.slice(), wasT = Object.assign({}, RST);
    RS = []; rsSave(); hxRender(); if (!sIn.value) runSearch();
    toast('Search history cleared.', 'Undo', () => { RS = wasRS; RST = wasT; rsSave(); hxRender(); if (!sIn.value) runSearch(); });
  });
  $('#hxKeep').addEventListener('change', (e) => {
    rsKeep = e.target.checked; store.set(K_RSK, rsKeep);
    if (!rsKeep && RS.length) {
      const wasRS = RS.slice(), wasT = Object.assign({}, RST);
      RS = []; rsSave(); hxRender(); if (!sIn.value) runSearch();
      toast('Search history is off and cleared.', 'Undo', () => { rsKeep = true; store.set(K_RSK, true); RS = wasRS; RST = wasT; rsSave(); hxRender(); if (!sIn.value) runSearch(); });
    } else hxRender();
  });
  function snippet(text, s, e, marks) {      // marks: ranges to highlight inside the window (default [s, e])
    marks = (marks || [[s, e]]).slice().sort((x, y) => x[0] - y[0]);
    const a = Math.max(0, Math.min(s, marks[0][0]) - 70), b = Math.min(text.length, Math.max(e, marks[marks.length - 1][1]) + 90);
    let h = a > 0 ? '…' : '', p = a;
    marks.forEach((m) => { if (m[0] < p) return; h += esc(text.slice(p, m[0])) + '<mark>' + esc(text.slice(m[0], m[1])) + '</mark>'; p = m[1]; });
    return h + esc(text.slice(p, b)) + (b < text.length ? '…' : '');
  }
  function emptyState() {
    let h = '';
    if (RS.length) {
      h += '<div class="rgrp rshead">Recent searches <button class="txt rsclr" type="button">Clear</button></div><div class="chips">' +
        RS.slice(0, RS_CHIPS).map((s) => '<button class="chip" type="button" data-q="' + esc(s) + '">' + esc(s) + '</button>').join('') + '</div>';
    } else if (rsUndo) {
      h += '<p class="rsdone">Recent searches cleared. <button class="txt rsundo" type="button">Undo</button></p>';
    }
    const rec = recentRows().slice(0, 4);     // UI1b: places you opened lately, one tap away
    if (rec.length) {
      h += '<div class="rgrp">Recently viewed</div>' + rec.map((r) => {
        const i = BYID[r.ch], c = CH[i], sub = r.sub ? (c.subs || []).find((x) => x.id === r.sub) : null;
        return '<button class="res recres" data-ch="' + i + '"' + (sub ? ' data-t="' + esc(sub.id) + '"' : '') + '><b>' + esc(sub ? (sub.num ? sub.num + ' ' : '') + sub.t : label(c)) + '</b><span class="loc">' + (sub ? esc(label(c)) + ' &middot; ' : '') + esc(when(r.t)) + '</span></button>';
      }).join('');
    }
    const ex = ['levo', 'DKA', 'SBT'].filter((x) => synFor(x.toLowerCase()));
    h += '<p class="empty">Type at least 2 letters. Searches the whole book and your notes.' +
      (ex.length ? '<span class="tip">Abbreviations and nicknames work too, like ' + ex.map((x) => '<button class="qlink" type="button" data-q="' + x + '">' + x + '</button>').join(', ') + '.</span>' : '') + '</p>';
    return h;
  }
  function bestCard(raw, syn) {
    const ql = raw.toLowerCase();
    let h = '<div class="rgrp">Best match</div><div class="best">';
    syn.forEach((m) => {
      const label = m[0], ph = m[1].concat(ql.length > 1 ? [ql] : []), g = m[2];
      const drug = DRUGS.find((d) => ph.some((p) => wordIn(d.t, p)));
      const secs = [];
      CH.forEach((c, i) => {
        if (c.kind === 'part') return;
        if (ph.some((p) => wordIn(c.title, p))) secs.push({ i: i, t: null, lab: (c.num ? c.num + ' ' : '') + c.title });
        (c.subs || []).forEach((s) => { if (ph.some((p) => wordIn(s.t, p))) secs.push({ i: i, t: s.id, lab: s.num + ' ' + s.t }); });
      });
      h += '<div class="bm"><div class="bmt"><b>' + esc(raw) + '</b><span class="arr" aria-label="means"> → </span>' + esc(drug ? drug.t : label) + '</div><div class="bmbs">';
      if (drug) h += '<button class="res bmb" data-ch="' + drug.ci + '" data-t="' + drug.id + '">Monograph</button>';
      secs.slice(0, drug ? 1 : 2).forEach((x) => { h += '<button class="res bmb" data-ch="' + x.i + '"' + (x.t ? ' data-t="' + x.t + '"' : '') + '>' + esc(x.lab) + '</button>'; });
      if (!drug && !secs.length && g && GLOSS != null) h += '<button class="res bmb" data-ch="' + GLOSS + '">Glossary</button>';
      h += '</div></div>';
    });
    return h + '</div>';
  }
  // UI1b: answers in the results. A lab, infusion or calculator whose name matches shows its key fields right in the list,
  // from the same rows Quick lookup reads (the book's own text; the citation numbers are in the chapter row); tap to open it.
  const CALCS = [['calc-map', 'MAP', 'mean arterial pressure map'], ['calc-pf', 'P/F ratio', 'pf p/f ratio pao2 fio2 oxygenation'],
    ['calc-ag', 'Anion gap', 'anion gap ag'], ['calc-ca', 'Corrected calcium', 'corrected calcium albumin'], ['calc-ibw', 'Ideal body weight', 'ideal body weight ibw tidal volume'],
    ['calc-drip', 'Drip rate', 'drip rate infusion rate dose mcg/kg/min ml/hr'], ['calc-cpp', 'CPP', 'cpp cerebral perfusion pressure'],
    ['calc-burn', 'Burn fluids', 'burn fluids parkland tbsa'], ['calc-na', 'Corrected sodium', 'corrected sodium hyperglycemia glucose'], ['calc-fw', 'Free water deficit', 'free water deficit hypernatremia'],
    ['calc-crcl', 'Creatinine clearance', 'creatinine clearance crcl cockcroft-gault cockcroft gault'], ['calc-qtc', 'QTc', 'qtc qt corrected qt bazett'], ['calc-aa', 'A-a gradient', 'a-a gradient aa gradient alveolar-arterial'], ['calc-gcs', 'GCS', 'gcs glasgow coma scale'], ['calc-rass', 'RASS', 'rass richmond agitation sedation scale'],
    ['calc-cam', 'CAM-ICU', 'cam-icu cam delirium'], ['calc-ciwa', 'CIWA-Ar', 'ciwa ciwa-ar alcohol withdrawal'], ['calc-sofa', 'SOFA', 'sofa sequential organ failure score']]
    .filter((c) => document.body.dataset.store !== '1' || !/^calc-(drip|burn)$/.test(c[0]));   // ED5: App Store build (Apple 1.4.2) has no dose calculators
  function ansCards(raw) {
    const w = lkWords(raw); if (!w) return '';
    const has = (t, x) => { const L = norm(t); return x.length >= 3 ? L.includes(x) : findAll(L, x, true, 1).length > 0; };
    const hit = (t) => w.all.every((x) => has(t, x)) || w.alt.some((x) => x && x.length >= 2 && has(t, x));
    const labs = (LK.labs || []).filter((x) => hit(x.t) && IDMAP[x.id] != null).slice(0, 3);
    const inf = (LK.inf || []).filter((x) => hit(x.t) && IDMAP[x.id] != null).slice(0, 3);
    const calcs = CALCS.filter((c) => hit(c[1] + ' ' + c[2])).slice(0, 2);
    const n = labs.length + inf.length + calcs.length; if (!n) return '';
    let h = '<div class="rgrp">Answers <small>(' + n + ')</small></div>';
    labs.forEach((x) => { h += '<button class="res ans" data-ch="' + IDMAP[x.id] + '" data-t="' + esc(x.id) + '"><span class="ak">Lab value</span><b>' + esc(x.t) + '</b><span class="lkkv"><i>Usual adult range</i> ' + esc(x.n) + '</span><span class="lkkv"><i>Action threshold</i> ' + esc(x.c) + '</span><span class="loc">Open the row and its sources</span></button>'; });
    inf.forEach((x) => { h += '<button class="res ans" data-ch="' + IDMAP[x.id] + '" data-t="' + esc(x.id) + '"><span class="ak">Infusion</span><b>' + esc(x.t) + '</b>' + ((x.f || []).filter((f) => /dos/i.test(f[0])).slice(0, 1).length ? (x.f || []).filter((f) => /dos/i.test(f[0])).slice(0, 1) : (x.f || []).slice(0, 1)).map((f) => '<span class="lkkv"><i>' + esc(f[0]) + '</i> ' + esc(f[1]) + '</span>').join('') + '<span class="loc">Open the row and its sources</span></button>'; });
    calcs.forEach((c) => { h += '<button class="res ans" data-calc="' + c[0] + '"><span class="ak">Calculator</span><b>' + esc(c[1]) + '</b><span class="loc">Open it in Bedside calculators</span></button>'; });
    return h;
  }
  // typo help: closest word the book actually uses
  let VOCAB = null;
  function vocab() {
    if (VOCAB) return VOCAB;
    VOCAB = new Map();
    for (let i = 0; i < CH.length; i++) { chText(i); const m = LOW[i].match(/[a-z][a-z0-9-]{3,}/g) || []; m.forEach((w) => VOCAB.set(w, (VOCAB.get(w) || 0) + 1)); }
    Object.keys(SYN).forEach((k) => { if (!VOCAB.has(k) && k.length >= 4 && !/\s/.test(k)) VOCAB.set(k, 1); });
    return VOCAB;
  }
  function dist(a, b, max) {                 // Damerau (optimal string alignment) distance, stops early past max
    const n = a.length, m = b.length; if (Math.abs(n - m) > max) return max + 1;
    let p2 = null, p1 = Array.from({ length: m + 1 }, (_, j) => j);
    for (let i = 1; i <= n; i++) {
      const c = [i]; let lo = i;
      for (let j = 1; j <= m; j++) {
        let v = Math.min(p1[j] + 1, c[j - 1] + 1, p1[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
        c.push(v); if (v < lo) lo = v;
      }
      if (lo > max) return max + 1;
      p2 = p1; p1 = c;
    }
    return p1[m];
  }
  function sugWord(w) {
    const V = vocab();
    if (w.length < 4 || V.has(w) || SYN[w]) return null;
    const lim = w.length <= 5 ? 1 : 2; let best = null, bd = lim + 1, bc = 0;
    V.forEach((c, k) => { if (Math.abs(k.length - w.length) > lim || k[0] !== w[0] && lim < 2) return; const d = dist(w, k, lim); if (d <= lim && (d < bd || (d === bd && c > bc))) { best = k; bd = d; bc = c; } });
    return best;
  }
  function suggest(q) {
    let changed = false;
    const out = q.split(' ').map((w) => { const b = sugWord(w); if (b) { changed = true; return b; } return w; });
    return changed ? out.join(' ') : null;
  }

  // ---------- advanced search: "exact phrase", -exclude, OR, and filter chips ----------
  const NEAR = 200;                                   // characters: "near each other" and the exclusion window
  const DRUGCH = new Set(DRUGS.map((d) => d.ci));
  const FILT = { all: 'All', drugs: 'Drugs', heads: 'Section titles', notes: 'My notes', here: 'This section' };
  let filt = 'all';
  function syncChips() {
    $$('.fchip').forEach((b) => {
      if (b.dataset.f === 'here') b.hidden = cur < 0;
      b.setAttribute('aria-pressed', String(b.dataset.f === filt));
    });
  }
  // Parse the box. Anything it cannot read as syntax is searched as plain words, like before.
  //   "exact phrase"   -word   -"exact phrase"   a OR b   (OR in capitals splits the search into alternatives)
  function parseQ(raw) {
    const out = { alts: [], ex: [], ops: false, bad: false };
    const s = raw.replace(/[“”„‟]/g, '"').replace(/(^|\s)[−‒–—](?=[a-z"])/gi, '$1-');
    if ((s.match(/"/g) || []).length % 2) { out.bad = true; return out; }
    let toks = [], m; const re = /(-?)"([^"]*)"|(\S+)/g;
    while ((m = re.exec(s))) {
      if (m[3] != null) { if (m[3].indexOf('"') >= 0) { out.bad = true; return out; } if (m[3] !== '-') toks.push({ w: m[3] }); }
      else { const p = m[2].trim().replace(/\s+/g, ' '); if (p) toks.push({ ph: p, neg: m[1] === '-' }); }
    }
    while (toks.length && toks[toks.length - 1].w === 'OR') toks.pop();       // still typing "a OR"
    let alt = [];
    for (let k = 0; k < toks.length; k++) {
      const t = toks[k];
      if (t.w === 'OR') { if (!alt.length) { out.bad = true; return out; } out.alts.push(alt); alt = []; out.ops = true; continue; }
      if (t.ph != null) { out.ops = true; if (t.neg) out.ex.push({ t: t.ph, ph: true }); else alt.push({ t: t.ph, ph: true }); continue; }
      if (/^-[a-z]/i.test(t.w)) { out.ops = true; out.ex.push({ t: t.w.slice(1), ph: false }); continue; }
      alt.push({ t: t.w, ph: false });
    }
    if (alt.length) out.alts.push(alt);
    else if (out.alts.length) { out.bad = true; return out; }                 // "a OR -b": an empty side
    if (!out.alts.length && !out.ex.length) out.bad = true;
    return out;
  }
  function mkSpec(items) {                            // one side of an OR: what to look for in a passage
    const plain = items.every((x) => !x.ph);
    if (plain) {
      const raw = items.map((x) => x.t).join(' '), q = raw.toLowerCase(), syn = synFor(q);
      const terms = [[q, q.length <= 3 || (!!syn && !loose)]];
      if (syn) syn.forEach((m) => m[1].forEach((p) => { if (!terms.some((t) => t[0] === p)) terms.push([p, p.length <= 3]); }));
      const ws = q.split(' ').filter((w) => w.length > 1);
      return { raw: raw, q: q, syn: syn, terms: terms, its: ws.length > 1 && !syn ? ws.map((w) => [w, w.length <= 3]) : null, mixed: false };
    }
    if (items.length === 1) { const p = items[0].t.toLowerCase(); return { raw: items[0].t, q: p, syn: null, terms: [[p, true]], its: null, mixed: false }; }
    const its = items.map((x) => [x.t.toLowerCase(), x.ph || x.t.length <= 3]);
    return { raw: items.map((x) => x.t).join(' '), q: '', syn: null, terms: [], its: its, mixed: true };
  }
  function exTerms(ex) {                              // excluded words also drop their abbreviation or spelled-out form
    const out = [];
    ex.forEach((x) => {
      const w = x.t.toLowerCase();
      if (x.ph) { out.push([w, true]); return; }
      const syn = synFor(w);
      out.push([w, w.length <= 3 || !!syn]);
      if (syn) syn.forEach((m) => m[1].forEach((p) => { if (!out.some((t) => t[0] === p)) out.push([p, p.length <= 3]); }));
    });
    return out;
  }
  const showItem2 = (x) => (x.ph ? '"' + x.t + '"' : x.t);
  const showItem = (x) => (x.ph ? '“' + x.t + '”' : x.t);
  function runSearch() {
    if (filt === 'here' && cur < 0) filt = 'all';
    syncChips();
    const raw = sIn.value.trim().replace(/\s+/g, ' ');
    if (raw.length < 2 && !synFor(raw.toLowerCase())) { sOut.innerHTML = emptyState(); return; }
    let P = parseQ(raw);
    if (P.bad) {
      const pl = raw.replace(/["“”„‟]/g, ' ').trim().replace(/\s+/g, ' ');
      if (pl.length < 2 && !synFor(pl.toLowerCase())) { sOut.innerHTML = emptyState(); return; }
      P = { alts: [[{ t: pl, ph: false }]], ex: [], ops: false, bad: false };
    }
    if (!P.alts.length) { sOut.innerHTML = '<p class="empty">Add a word to search for, then -word to leave something out.<span class="tip">For example: heparin -HIT</span></p>'; return; }
    const specs = P.alts.map(mkSpec), one = specs.length === 1 ? specs[0] : null, syn = one ? one.syn : null;
    const exT = exTerms(P.ex);
    const exHas = (text) => { if (!exT.length) return false; const L = text.toLowerCase(); return exT.some((t) => findAll(L, t[0], t[1], 1).length > 0); };
    const hasT = (text) => {
      const L = text.toLowerCase();
      return specs.some((s) => s.terms.some((t) => findAll(L, t[0], t[1], 1).length > 0) || (!!s.its && s.its.every((t) => findAll(L, t[0], t[1], 1).length > 0))) && !exHas(text);
    };
    // filter chips: which groups to show
    const wantMono = filt === 'all' || filt === 'drugs' || (filt === 'here' && DRUGCH.has(cur));
    const wantHeads = filt === 'all' || filt === 'heads' || filt === 'here';
    const wantNotes = filt === 'all' || filt === 'notes' || filt === 'here';
    const wantText = filt === 'all' || filt === 'here' || filt === 'drugs';
    const inScope = (i) => (filt === 'here' ? i === cur : filt === 'drugs' ? DRUGCH.has(i) : true);
    // a line that says what was understood, when the box used any syntax
    let lead = '';
    if (filt === 'here' && cur >= 0) lead += '<p class="hint qecho">Only in <b>' + esc(label(CH[cur])) + '</b>.</p>';
    if (P.ops) {
      lead += '<p class="hint qecho">Looking for <b>' + P.alts.map((a) => a.map(showItem).join(' ')).map(esc).join('</b> or <b>') + '</b>' +
        (P.ex.length ? ', leaving out <b>' + P.ex.map(showItem).map(esc).join('</b>, <b>') + '</b>' : '') + '.</p>';
    }
    let html = '', total = 0;
    if (filt === 'all' && !P.ops && !P.ex.length) html += ansCards(raw);
    if (syn && filt === 'all') html += bestCard(one.raw, syn);
    // drug monographs first: searching a drug name should land on its full entry
    if (wantMono) {
      const mono = DRUGS.filter((d) => (filt !== 'here' || d.ci === cur) && hasT(d.t));
      if (mono.length) {
        html += '<div class="rgrp">Drug monographs <small>(' + mono.length + ')</small></div>';
        mono.forEach((d) => { html += '<button class="res mono" data-ch="' + d.ci + '" data-t="' + d.id + '"><b>' + esc(d.t) + '</b><span class="loc">Full monograph &middot; ' + esc(label(CH[d.ci])) + '</span></button>'; });
      }
    }
    // headings: any meaning, or every word in any order
    if (wantHeads) {
      const heads = [];
      CH.forEach((c, i) => {
        if (filt === 'here' && i !== cur) return;
        if (hasT(c.title)) heads.push({ i: i, t: null, lab: (c.num ? c.num + ' ' : '') + c.title });
        (c.subs || []).forEach((s) => { if (hasT(s.t)) heads.push({ i: i, t: s.id, lab: s.num + ' ' + s.t }); });
      });
      if (heads.length) {
        html += '<div class="rgrp">Section titles <small>(' + heads.length + ')</small></div>';
        heads.slice(0, 30).forEach((h) => { html += '<button class="res" data-ch="' + h.i + '"' + (h.t ? ' data-t="' + h.t + '"' : '') + '><b>' + esc(h.lab) + '</b></button>'; });
      }
    }
    // notes
    if (wantNotes) {
      const notes = HL.filter((h) => (filt !== 'here' || BYID[h.ch] === cur) && hasT(h.text + ' ' + (h.note || '')));
      if (notes.length) {
        html += '<div class="rgrp">Your highlights and notes <small>(' + notes.length + ')</small></div>';
        notes.slice(0, 30).forEach((h) => { const i = BYID[h.ch]; html += '<button class="res" data-hl="' + h.id + '">' + esc(h.text.slice(0, 160)) + (h.note ? '<span class="loc">Note: ' + esc(h.note.slice(0, 120)) + '</span>' : '') + '<span class="loc">' + esc(i != null ? label(CH[i]) : '') + '</span></button>'; });
      }
    }
    // full text: every meaning, merged in reading order; a hit with an excluded word close by is dropped
    const MAXPER = 25, MAXALL = 400; let body = '', near = '', nearN = 0, nSec = 0, secList = '';
    const exNear = (ex, a, b) => ex.some((x) => x[1] > a - NEAR && x[0] < b + NEAR);
    for (let i = 0; wantText && i < CH.length && total < MAXALL; i++) {
      if (!inScope(i)) continue;
      const T = chText(i), L = LOW[i], cap = exT.length ? 3000 : MAXALL;
      let ex = null; if (exT.length) { ex = []; exT.forEach((t) => { ex = ex.concat(findAll(L, t[0], t[1], 5000)); }); }
      let hits = [];
      specs.forEach((s) => s.terms.forEach((t) => { hits = hits.concat(findAll(L, t[0], t[1], cap)); }));
      hits.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
      let keep = []; hits.forEach((h) => { if (!keep.length || h[0] >= keep[keep.length - 1][1]) keep.push(h); });
      if (ex) keep = keep.filter((h) => !exNear(ex, h[0], h[1]));
      let n = 0, part = '';
      keep.forEach((h) => { if (total >= MAXALL) return; if (n < MAXPER) part += '<button class="res" data-ch="' + i + '" data-s="' + h[0] + '" data-e="' + h[1] + '">' + snippet(T, h[0], h[1]) + '</button>'; n++; total++; });
      if (n) {
        nSec++;
        body += '<div class="rgrp">' + esc(label(CH[i])) + ' <small>(' + n + (n > MAXPER ? ', first ' + MAXPER + ' shown' : '') + ')</small></div>' + part;
        // section view: one row per section; tap a row to see its matches
        secList += '<div class="rsec"><button class="res secrow" type="button" aria-expanded="false"><b>' + esc(label(CH[i])) + '</b><span class="loc">' + n + (n === 1 ? ' match' : ' matches') + (n > MAXPER ? ', first ' + MAXPER + ' shown' : '') + '</span></button><div class="rsecb" hidden>' + part + '</div></div>';
      }
      // all the words, near each other, when the exact phrase isn't there
      let m = 0, np = ''; const used = [];
      specs.forEach((s) => {
        if (!s.its || nearN >= 60) return;
        const pos = s.its.map((w) => findAll(L, w[0], w[1], 2000));
        if (!pos.every((p) => p.length)) return;
        let ai = 0; pos.forEach((p, k) => { if (p.length < pos[ai].length) ai = k; });
        pos[ai].forEach((a) => {
          if (m >= 10 || keep.some((h) => a[0] >= h[0] - NEAR && a[0] <= h[1] + NEAR) || used.some((u) => Math.abs(u - a[0]) < NEAR)) return;
          const marks = [a];
          const ok = pos.every((p, k) => {
            if (k === ai) return true;
            let best = null; p.forEach((x) => { if (Math.abs(x[0] - a[0]) <= NEAR && (!best || Math.abs(x[0] - a[0]) < Math.abs(best[0] - a[0]))) best = x; });
            if (best) marks.push(best); return !!best;
          });
          if (!ok) return;
          if (ex && exNear(ex, Math.min.apply(null, marks.map((x) => x[0])), Math.max.apply(null, marks.map((x) => x[1])))) return;
          used.push(a[0]); m++; nearN++;
          np += '<button class="res" data-ch="' + i + '" data-s="' + a[0] + '" data-e="' + a[1] + '">' + snippet(T, a[0], a[1], marks) + '</button>';
        });
      });
      if (m) near += '<div class="rgrp">' + esc(label(CH[i])) + ' <small>(' + m + ')</small></div>' + np;
    }
    // several sections match: offer a short list of sections first
    if (nSec >= 3) {
      html += '<p class="hint secbar"><button class="txt secbtn" type="button" aria-pressed="' + secView + '">' + (secView ? 'Show every match' : 'Show sections (' + nSec + ')') + '</button></p>';
      html += secView ? '<div class="rgrp">Sections with matches <small>(' + nSec + ')</small></div>' + secList : body;
    } else if (body) html += body;
    if (near) html += '<div class="rgrp near">All your words, near each other</div><p class="hint">' +
      (specs.some((s) => s.its && !s.mixed) ? 'These passages have every word, but not as one phrase.' : 'These passages have everything you asked for, close together.') + '</p>' + near;
    if (syn && !loose && one.q.length > 1 && !/\s/.test(one.q) && wantText) {       // the nickname letters inside longer words (levo in levofloxacin)
      let extra = 0; for (let i = 0; i < CH.length && extra < 999; i++) { if (!inScope(i)) continue; chText(i); extra += findAll(LOW[i], one.q, false, 999).length - findAll(LOW[i], one.q, true, 999).length; }
      if (extra > 0) html += '<p class="hint"><button class="txt loosebtn" type="button">Also show “' + esc(one.raw) + '” inside longer words (' + (extra >= 999 ? '999+' : extra) + ')</button></p>';
    }
    if (!html) {
      let s = null;
      if (!P.ops) s = suggest(one.q);
      else {
        let ch = false;
        const fix = (x) => { if (x.ph) return x; const b = sugWord(x.t.toLowerCase()); if (b) { ch = true; return { t: b, ph: false }; } return x; };
        const rebuilt = P.alts.map((a) => a.map(fix).map(showItem2).join(' ')).join(' OR ') + P.ex.map((x) => ' -' + (x.ph ? '"' + x.t + '"' : x.t)).join('');
        if (ch) s = rebuilt;
      }
      html = '<p class="empty">No matches for “' + esc(raw) + '”' + (filt === 'all' ? '' : ' in ' + esc(FILT[filt])) + '.' +
        (s ? '<span class="tip">Did you mean <button class="qlink" type="button" data-q="' + esc(s) + '">' + esc(s) + '</button>?</span>' : '<br>' + (P.ops ? 'Try fewer words, or take out a quote mark or a -word.' : 'Try a shorter word or a different spelling.')) +
        (filt === 'all' ? '' : '<span class="tip"><button class="qlink" type="button" data-f="all">Search everything</button></span>') + '</p>';
    } else if (total >= MAXALL) html += '<p class="empty">Showing the first ' + MAXALL + ' matches. Add a word to narrow it down.</p>';
    sOut.innerHTML = lead + html;
  }
  sOut.addEventListener('click', (e) => {
    const fb = e.target.closest('[data-f]');
    if (fb) { filt = fb.dataset.f; runSearch(); sOut.parentNode.scrollTop = 0; return; }
    const qb = e.target.closest('[data-q]');
    if (qb) { sIn.value = qb.dataset.q; loose = false; syncClr(); runSearch(); sOut.scrollTop = 0; return; }
    if (e.target.closest('.rsclr')) { rsUndo = RS; RS = []; rsSave(); runSearch(); return; }
    if (e.target.closest('.rsundo')) { RS = rsUndo || []; rsUndo = null; rsSave(); runSearch(); return; }
    if (e.target.closest('.loosebtn')) { loose = true; runSearch(); return; }
    if (e.target.closest('.secbtn')) { secView = !secView; runSearch(); return; }
    const sr = e.target.closest('.secrow');
    if (sr) { const bd = sr.nextElementSibling, open = bd.hidden; bd.hidden = !open; sr.setAttribute('aria-expanded', String(open)); sr.parentNode.classList.toggle('open', open); return; }
    const b = e.target.closest('.res'); if (!b) return;
    saveRecent(sIn.value); rsUndo = null;
    closeAll();
    if (b.dataset.calc) {      // UI1b: a calculator answer opens Bedside calculators at that calculator
      const id = b.dataset.calc; go('#/tools', { back: cur >= 0 });
      setTimeout(() => { const el = document.getElementById(id); if (el) { el.scrollIntoView({ block: 'start' }); window.scrollBy(0, -70); const f = el.querySelector('h2, h3'); if (f) { f.setAttribute('tabindex', '-1'); f.focus({ preventScroll: true }); } } }, 250);
      return;
    }
    if (b.dataset.hl) { gotoHl(b.dataset.hl); return; }
    const i = +b.dataset.ch;
    if (b.dataset.t) { go(chHash(i, b.dataset.t), { back: cur >= 0 }); return; }
    if (b.dataset.s == null) { go(chHash(i), { back: cur >= 0 }); return; }
    go(chHash(i), { back: cur >= 0, pending: { hit: [+b.dataset.s, +b.dataset.e] } });
  });
  sIn.addEventListener('keydown', (e) => { if (e.key === 'Enter') { const f = $('.res', sOut); if (f) f.click(); } if (e.key === 'Escape') closeAll(); });
  $('#sFilt').addEventListener('click', (e) => { const b = e.target.closest('.fchip'); if (!b) return; filt = b.dataset.f; runSearch(); sOut.parentNode.scrollTop = 0; });

  // ---------- highlights ----------
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  function locate(h, text) {
    if (text.slice(h.s, h.e) === h.text) return [h.s, h.e];
    // content changed (book update): find the nearest copy of the quoted text
    let best = -1, d = Infinity, idx = text.indexOf(h.text);
    while (idx >= 0) { const dd = Math.abs(idx - h.s); if (dd < d) { d = dd; best = idx; } idx = text.indexOf(h.text, idx + 1); }
    return best >= 0 ? [best, best + h.text.length] : null;
  }
  function paint(root, h, at) {
    wrapRange(root, at[0], at[1], () => { const m = document.createElement('mark'); m.className = 'hl' + (h.note ? ' nt' : ''); m.dataset.h = h.id; m.dataset.c = h.c; return m; });
  }
  function applyHighlights(root, i) {
    const id = CH[i].id; let moved = false;
    HL.filter((h) => h.ch === id).sort((a, b) => a.s - b.s).forEach((h) => {
      const at = locate(h, txt(i));
      if (!at) { h.orphan = true; return; }
      if (at[0] !== h.s) { h.s = at[0]; h.e = at[1]; moved = true; }
      if (h.orphan) { delete h.orphan; moved = true; }
      paint(root, h, at);
    });
    if (moved) saveHL();
  }
  function repaint(id) {
    const h = HL.find((x) => x.id === id); if (!h || BYID[h.ch] == null) return;
    const i = BYID[h.ch], root = secOf(i); if (!root) return;
    unwrap('mark.hl[data-h="' + id + '"]', root);
    const at = locate(h, txt(i)); if (at) paint(root, h, at);
  }
  // selection toolbar
  const selbar = $('#selbar');
  let selRange = null, lastSel = null, lastColor = store.get('bref.lastcolor', 'y');
  function selInfo() {
    const s = window.getSelection();
    if (!s || s.isCollapsed || s.rangeCount === 0) return null;
    const r = s.getRangeAt(0);
    let c = r.commonAncestorContainer; if (c.nodeType !== 1) c = c.parentElement;
    const root = c && c.closest ? c.closest('section.chap') : null;
    if (!root || !page.contains(root)) return null;
    const ci = +root.dataset.ci, T = txt(ci);
    const a = pointToOffset(root, r.startContainer, r.startOffset), b = pointToOffset(root, r.endContainer, r.endOffset);
    if (a < 0 || b <= a) return null;
    let s0 = a, e0 = b;
    while (s0 < e0 && /\s/.test(T[s0])) s0++;
    while (e0 > s0 && /\s/.test(T[e0 - 1])) e0--;
    if (e0 <= s0) return null;
    return { s: s0, e: e0, ci: ci };
  }
  document.addEventListener('selectionchange', () => {
    clearTimeout(selbar._t);
    const now = selInfo(); if (now) { lastSel = now; lastSel.at = Date.now(); }
    selbar._t = setTimeout(() => { selRange = selInfo(); selbar.hidden = !selRange; if (selRange) $$('.dot', selbar).forEach((d) => d.setAttribute('aria-pressed', String(d.dataset.c === lastColor))); }, now ? 120 : 400);
  });
  function addHighlight(c, withNote) {
    const r = selInfo() || selRange || (lastSel && Date.now() - lastSel.at < 2500 ? lastSel : null); if (!r || r.ci == null || !secOf(r.ci)) return;
    const h = { id: uid(), ch: CH[r.ci].id, s: r.s, e: r.e, text: txt(r.ci).slice(r.s, r.e), c: c, note: '', t: Date.now() };
    HL.push(h); saveHL(); lastColor = c; store.set('bref.lastcolor', c);
    try { window.getSelection().removeAllRanges(); } catch (e) {}
    selbar.hidden = true; selRange = null; lastSel = null;
    paint(secOf(r.ci), h, [h.s, h.e]);
    if (withNote) openHl(h.id, true);
  }
  selbar.addEventListener('mousedown', (e) => e.preventDefault());   // keep the selection when tapping the bar
  selbar.addEventListener('click', (e) => {
    const d = e.target.closest('.dot'); if (d) { addHighlight(d.dataset.c); return; }
    if (e.target.closest('#selNote')) addHighlight(lastColor, true);
    if (e.target.closest('#selCopy')) { const t = window.getSelection().toString(); try { navigator.clipboard.writeText(t); toast('Copied'); } catch (er) {} }
    if (e.target.closest('#selCard')) {
      const sel = window.getSelection(), r = selInfo() || selRange || (lastSel && Date.now() - lastSel.at < 2500 ? lastSel : null);
      if (!r || r.ci == null || !secOf(r.ci)) return;
      let text = '', sub = null;
      if (sel && sel.rangeCount && !sel.isCollapsed) {
        const rg = sel.getRangeAt(0), box = document.createElement('div'); box.appendChild(rg.cloneContents());
        $$('.ui, sup.cite, svg, style, script', box).forEach((x) => x.remove());
        $$('p, li, td, th, h1, h2, h3, h4, div, br', box).forEach((x) => x.after(document.createTextNode(' ')));
        text = box.textContent;
        const start = rg.startContainer;
        sub = subAt(r.ci, (el) => el === start || el.contains(start) || !!(el.compareDocumentPosition(start) & Node.DOCUMENT_POSITION_FOLLOWING));
      }
      if (!text.trim()) text = txt(r.ci).slice(r.s, r.e);
      try { if (sel) sel.removeAllRanges(); } catch (er) {}
      selbar.hidden = true; selRange = null; lastSel = null;
      openFc({ q: '', a: text, ch: CH[r.ci].id, sub: sub ? sub.id : '', w: whereLabel(r.ci, sub) });
      return;
    }
    if (e.target.closest('#selReport')) {
      const sel = window.getSelection(), r = selInfo() || selRange || lastSel;
      if (!r || !sel || !sel.rangeCount) return;
      const start = sel.getRangeAt(0).startContainer;
      const sub = subAt(r.ci, (el) => el === start || el.contains(start) || !!(el.compareDocumentPosition(start) & Node.DOCUMENT_POSITION_FOLLOWING));
      let text = txt(r.ci).slice(r.s, r.e).replace(/\s+/g, ' ').trim();
      if (text.length > 500) text = text.slice(0, 500) + '\u2026';
      try { sel.removeAllRanges(); } catch (er) {}
      selbar.hidden = true; selRange = null; lastSel = null;
      sendFeedback({ text: text, where: whereLabel(r.ci, sub) });
    }
  });
  // highlight editor
  let editing = null;
  function openHl(id, focus) {
    const h = HL.find((x) => x.id === id); if (!h) return;
    editing = h; const pop = $('#hlpop');
    $('blockquote', pop).textContent = h.text;
    $('textarea', pop).value = h.note || '';
    $$('.dot', pop).forEach((d) => d.setAttribute('aria-pressed', String(d.dataset.c === h.c)));
    pop.hidden = false; scrim.hidden = false;
    if (focus) setTimeout(() => $('textarea', pop).focus(), 60);
  }
  $('#hlpop').addEventListener('click', (e) => {
    if (!editing) return;
    const d = e.target.closest('.dot');
    if (d) { editing.c = d.dataset.c; saveHL(); repaint(editing.id); $$('#hlpop .dot').forEach((x) => x.setAttribute('aria-pressed', String(x === d))); }
    if (e.target.closest('#hlDel')) { const id = editing.id; HL = HL.filter((x) => x.id !== id); saveHL(); unwrap('mark.hl[data-h="' + id + '"]', page); editing = null; closeAll(); toast('Highlight removed'); }
    if (e.target.closest('#hlDone')) { editing = null; closeAll(); }
    if (e.target.closest('#hlCard')) {
      const h = editing, i = BYID[h.ch], marks = $$('mark.hl[data-h="' + h.id + '"]', page).filter((m) => !m.closest('sup.cite'));
      let text = '', lastB = null;
      marks.forEach((m) => { const b = m.closest('p, li, td, th, h1, h2, h3, h4, div, tr'); if (lastB && b !== lastB) text += ' '; text += m.textContent; lastB = b; });
      if (!text.trim()) text = h.text;
      const m0 = marks[0], sub = i != null && m0 ? subAt(i, (el) => el === m0 || el.contains(m0) || !!(el.compareDocumentPosition(m0) & Node.DOCUMENT_POSITION_FOLLOWING)) : null;
      editing = null; closeAll();
      openFc({ q: '', a: text, ch: h.ch, sub: sub ? sub.id : '', w: i != null ? whereLabel(i, sub) : '' });
    }
  });
  $('#hlpop textarea').addEventListener('input', (e) => {
    if (!editing) return; editing.note = e.target.value; editing.t2 = Date.now(); saveHL();
    $$('mark.hl[data-h="' + editing.id + '"]').forEach((m) => m.classList.toggle('nt', !!editing.note));
  });
  function gotoHl(id) {
    const h = HL.find((x) => x.id === id); if (!h || BYID[h.ch] == null) return;
    go(chHash(BYID[h.ch]), { back: cur >= 0, pending: { hl: id } });
  }

  // ---------- flashcards (build N3): a card from any passage; front and back are yours to edit ----------
  let fcEd = null;
  function openFc(o) {
    fcEd = { id: o.id || null, ch: o.ch || '', sub: o.sub || '', w: o.w || '' };
    closeAll();
    let a = String(o.a || '').replace(/\s+/g, ' ').trim(), cut = false;
    if (a.length > FC_A) { a = a.slice(0, FC_A).replace(/\s+\S*$/, '') + '\u2026'; cut = true; }
    $('#fcH').textContent = o.id ? 'Edit flashcard' : 'Make a flashcard';
    $('#fcQ').value = o.q || ''; $('#fcA').value = o.id ? String(o.a || '') : a;
    $('#fcWhere').textContent = fcEd.w ? 'From ' + fcEd.w : ''; $('#fcWhere').hidden = !fcEd.w;
    $('#fcSave').textContent = o.id ? 'Save changes' : 'Save to Review';
    $('#fcDel').hidden = !o.id;
    $('#fcMsg').textContent = cut ? 'The passage was long, so it was shortened to ' + FC_A + ' characters. Trim it to what you want to remember.' : '';
    $('#fcPop').hidden = false; scrim.hidden = false;
    setTimeout(() => $('#fcQ').focus(), 60);
  }
  function fcSaveCard() {
    if (!fcEd) return;
    const q = $('#fcQ').value.trim(), a = $('#fcA').value.trim();
    if (!q || !a) { $('#fcMsg').textContent = !q ? 'Write the front of the card first.' : 'Write the back of the card first.'; $(!q ? '#fcQ' : '#fcA').focus(); return; }
    const ed = fcEd; let msg;
    if (ed.id) { const c = fcGet(ed.id); if (!c) { closeAll(); return; } c.q = q.slice(0, FC_Q); c.a = a.slice(0, FC_A); c.t2 = Date.now(); saveFC(); msg = 'Card saved.'; }
    else {
      const c = { id: uid(), q: q.slice(0, FC_Q), a: a.slice(0, FC_A), ch: ed.ch, sub: ed.sub, w: ed.w, t: Date.now() };
      FC.push(c); REV.push({ k: 'fc.' + c.id, ch: c.ch, box: 0, due: today(), add: Date.now() }); saveFC(); saveRev(); msg = 'Flashcard added to Review. It is due today.';
    }
    fcEd = null; closeAll(); toast(msg);
    if ($('.review', page)) { rvShow = false; renderReview(); }
    const hm = cur < 0 && $('.home', page); if (hm) renderPearl(hm);
  }
  function fcDelete(id) {
    const c = fcGet(id); if (!c) return;
    const wasFc = FC.slice(), wasRev = REV.slice();
    FC = FC.filter((x) => x.id !== id); REV = REV.filter((r) => r.k !== 'fc.' + id); saveFC(); saveRev();
    fcEd = null; closeAll(); rvShow = false;
    if ($('.review', page)) renderReview();
    toast('Card deleted.', 'Undo', () => { FC = wasFc; REV = wasRev; saveFC(); saveRev(); if ($('.review', page)) renderReview(); });
  }
  $('#fcSave').addEventListener('click', fcSaveCard);
  $('#fcCancel').addEventListener('click', () => { fcEd = null; closeAll(); });
  $('#fcClose').addEventListener('click', () => { fcEd = null; closeAll(); });
  $('#fcDel').addEventListener('click', () => { if (fcEd && fcEd.id) fcDelete(fcEd.id); });
  $('#fcPop').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); fcEd = null; closeAll(); } });
  $('#fcQ').addEventListener('input', () => { $('#fcMsg').textContent = ''; });
  $('#fcA').addEventListener('input', () => { $('#fcMsg').textContent = ''; });

  // ---------- notes page ----------
  let nFilter = 'all';
  function openNotes() { closeAll(); $('#notes').hidden = false; document.body.style.overflow = 'hidden'; renderNotes(); }
  $('#notesBtn').addEventListener('click', openNotes);
  $('#notesClose').addEventListener('click', closeAll);
  function renderNotes() {
    const list = HL.slice().filter((h) => nFilter === 'all' || (nFilter === 'notes' ? !!h.note : h.c === nFilter))
      .sort((a, b) => ((BYID[a.ch] || 0) - (BYID[b.ch] || 0)) || a.s - b.s);
    $$('#nfilt button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === nFilter)));
    const out = $('#nlist');
    $('#ncount').textContent = HL.length ? HL.length + ' highlight' + (HL.length === 1 ? '' : 's') + ', ' + HL.filter((h) => h.note).length + ' with notes' : '';
    if (!list.length) { out.innerHTML = '<p class="empty">' + (HL.length ? 'Nothing matches this filter.' : 'No highlights yet.<br>Select text in any section, then tap a color. Tap a highlight to add a note.') + '</p>'; return; }
    let html = '', last = null;
    list.forEach((h) => {
      const i = BYID[h.ch];
      if (h.ch !== last) { last = h.ch; html += '<div class="rgrp">' + esc(i != null ? label(CH[i]) : h.ch) + '</div>'; }
      html += '<button class="res note-item" data-c="' + h.c + '" data-hl="' + h.id + '"><q>' + esc(h.text.length > 400 ? h.text.slice(0, 400) + '…' : h.text) + '</q>' +
        (h.note ? '<span class="nt">' + esc(h.note) + '</span>' : '') +
        (h.orphan ? '<span class="loc orph">This passage changed in a book update. The text is kept here.</span>' : '') +
        '<span class="loc">' + new Date(h.t).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) + '</span></button>';
    });
    out.innerHTML = html;
  }
  $('#nfilt').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; nFilter = b.dataset.f; renderNotes(); });
  $('#nlist').addEventListener('click', (e) => { const b = e.target.closest('[data-hl]'); if (!b) return; closeAll(); gotoHl(b.dataset.hl); });
  const stamp = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  async function saveFile(name, text, type) {
    const blob = new Blob([text], { type: type });
    try {
      const f = new File([blob], name, { type: type });
      if (navigator.canShare && navigator.canShare({ files: [f] }) && /iPhone|iPad|Android/i.test(navigator.userAgent)) { await navigator.share({ files: [f], title: name }); return; }
    } catch (e) { if (e && e.name === 'AbortError') return; }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  }
  // (N4) Back up and Restore are further down, in the N4 block.
  $('#nText').addEventListener('click', () => {
    if (!HL.length) { toast('No highlights to export yet.'); return; }
    let md = '# Bedside Ref: highlights and notes\n\nExported ' + stamp() + '\n';
    let last = null;
    HL.slice().sort((a, b) => ((BYID[a.ch] || 0) - (BYID[b.ch] || 0)) || a.s - b.s).forEach((h) => {
      const i = BYID[h.ch];
      if (h.ch !== last) { last = h.ch; md += '\n## ' + (i != null ? label(CH[i]) : h.ch) + '\n'; }
      md += '\n> ' + h.text.replace(/\n+/g, ' ') + '\n' + (h.note ? '\nNote: ' + h.note + '\n' : '');
    });
    saveFile('bedside-ref-notes-' + stamp() + '.md', md, 'text/markdown');
  });
  // ---------- N4: back up and restore everything on this device ----------
  // One file (version 5) holds every setting and every piece of your own data. Device-only state is never in it: the
  // disclaimer, the what's-new marker, the tour and the offline flag. Older files (versions 1 to 4) still restore.
  const BK_KEYS = ['bref.highlights', 'bref.pins', 'bref.review', 'bref.reviewdone', 'bref.flash', 'bref.quizstats', 'bref.tried', 'bref.grades',
    'bref.examdate', 'bref.unit', 'bref.read', 'bref.settings', 'bref.recent', 'bref.searches', 'bref.position', 'bref.lastcolor', 'bref.sidebar', 'bref.sessions'];
  const isObj = (x) => !!x && typeof x === 'object' && !Array.isArray(x);
  const finite = (x) => typeof x === 'number' && isFinite(x);
  const BK_CLEAN = {        // each returns the cleaned value, or undefined when the value is unusable; bk.skip counts dropped elements
    'bref.highlights': (v, bk) => Array.isArray(v) ? v.filter((h) => { const g = h && h.id && typeof h.ch === 'string' && h.ch && typeof h.text === 'string'; if (!g) bk.skip++; return g; }) : undefined,
    'bref.pins': (v, bk) => Array.isArray(v) ? v.filter((p) => { const g = p && typeof p.id === 'string'; if (!g) bk.skip++; return g; }).map((p) => ({ id: p.id, t: +p.t || Date.now() })) : undefined,
    'bref.review': (v, bk) => Array.isArray(v) ? v.filter((r) => { const g = r && typeof r.k === 'string' && typeof r.ch === 'string' && finite(r.due); if (!g) bk.skip++; return g; })
      .map((r) => ({ k: r.k, ch: r.ch, box: Math.max(0, Math.min(RV_DAYS.length - 1, Math.floor(+r.box) || 0)), due: r.due, add: +r.add || Date.now() })) : undefined,
    'bref.reviewdone': (v) => finite(v) && v >= 0 ? Math.floor(v) : undefined,
    'bref.flash': (v, bk) => Array.isArray(v) ? v.filter((c) => { const g = c && typeof c.id === 'string' && typeof c.q === 'string' && typeof c.a === 'string' && c.q.trim() && c.a.trim(); if (!g) bk.skip++; return g; })
      .map((c) => ({ id: c.id, q: c.q.slice(0, FC_Q), a: c.a.slice(0, FC_A), ch: typeof c.ch === 'string' ? c.ch : '', sub: typeof c.sub === 'string' ? c.sub : '', w: typeof c.w === 'string' ? c.w : '', t: +c.t || Date.now(), t2: +c.t2 || 0 })) : undefined,
    'bref.quizstats': (v) => { if (!isObj(v)) return undefined; const o = {}; Object.keys(v).forEach((k) => { const x = v[k]; if (isObj(x) && finite(x.a) && x.a >= 0) o[k] = { a: Math.floor(x.a), m: Math.max(0, Math.min(Math.floor(+x.m || 0), Math.floor(x.a))) }; }); return o; },
    'bref.tried': (v) => { if (!isObj(v)) return undefined; const o = {}; Object.keys(v).forEach((k) => { const x = v[k]; if (isObj(x) && finite(x.a)) o[k] = { a: x.a, r: +x.r || 0, d: +x.d || 0 }; }); return o; },
    'bref.grades': (v) => Array.isArray(v) ? v.filter((x) => x === 0 || x === 1).slice(-GR_MAX) : undefined,
    'bref.examdate': (v) => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v) ? v : undefined,
    'bref.unit': (v) => { if (!isObj(v)) return undefined; const o = {}; UNIT_F.forEach((f) => { if (typeof v[f[0]] === 'string' && v[f[0]].trim()) o[f[0]] = v[f[0]].slice(0, 4000); }); return o; },
    'bref.read': (v) => { if (!isObj(v)) return undefined; const o = {}; Object.keys(v).forEach((id) => { const x = v[id]; if (isObj(x) && BYID[id] != null) o[id] = { o: +x.o || 0, f: +x.f || 0 }; }); return o; },
    'bref.settings': (v) => { if (!isObj(v)) return undefined; const o = {}; Object.keys(DEFAULTS).forEach((k) => { if (k in v && ((typeof v[k] === 'string' && v[k].length <= 40) || finite(v[k]))) o[k] = v[k]; }); return o; },
    'bref.recent': (v) => Array.isArray(v) ? v.filter((r) => r && typeof r.ch === 'string' && BYID[r.ch] != null).slice(0, REC_SHOW + 1) : undefined,
    'bref.searches': (v) => Array.isArray(v) ? v.filter((x) => typeof x === 'string' && x.trim()).map((x) => x.slice(0, 100)).slice(0, RS_MAX) : undefined,
    'bref.position': (v) => isObj(v) && typeof v.ch === 'string' && BYID[v.ch] != null ? { ch: v.ch, r: Math.max(0, Math.min(1, +v.r || 0)) } : undefined,
    'bref.lastcolor': (v) => ['y', 'g', 'b', 'p'].indexOf(v) >= 0 ? v : undefined,
    'bref.sidebar': (v) => v === 'hidden' || v === 'shown' ? v : undefined,
    'bref.sessions': (v, bk) => Array.isArray(v) ? v.filter((s) => { const g = isObj(s) && finite(s.t) && ['timed', 'mock', 'full'].indexOf(s.kind) >= 0 && finite(s.n) && finite(s.right) && finite(s.secs) && finite(s.allowed); if (!g) bk.skip++; return g; })
      .map((s) => ({ t: s.t, kind: s.kind, n: s.n, right: s.right, secs: s.secs, allowed: s.allowed, areas: Array.isArray(s.areas) ? s.areas.slice(0, 8).map((a) => Array.isArray(a) ? [+a[0] || 0, +a[1] || 0] : [0, 0]) : [] })).slice(-SES_MAX) : undefined
  };
  function bkClean(keys) {          // -> { map, skip }
    const bk = { skip: 0 }, map = {};
    BK_KEYS.forEach((k) => { if (!isObj(keys) || !(k in keys) || keys[k] == null) return; const v = BK_CLEAN[k](keys[k], bk); if (v === undefined) { bk.skip++; return; } map[k] = v; });
    return { map: map, skip: bk.skip };
  }
  function bkLegacy(d) {            // versions 1 to 4: arrays and named fields, turned into the same key map; null when it is not a backup
    const list = Array.isArray(d) ? d : (isObj(d) ? d.highlights : null);
    if (!Array.isArray(list)) return null;
    const k = { 'bref.highlights': list };
    if (isObj(d)) {
      if (d.pins) k['bref.pins'] = d.pins;
      if (d.review) k['bref.review'] = d.review;
      if (d.flash) k['bref.flash'] = d.flash;
      if (d.unit) k['bref.unit'] = d.unit;
      if (d.read) k['bref.read'] = d.read;
      if (isObj(d.exam)) { if (d.exam.date) k['bref.examdate'] = d.exam.date; if (d.exam.tried) k['bref.tried'] = d.exam.tried; }
    }
    return k;
  }
  const bkEmpty = (k, v) => v == null || (Array.isArray(v) && !v.length) || (isObj(v) && !Object.keys(v).length) || v === '' || v === 0;
  function bkDevice() {             // what this device holds now, cleaned by the same rules, empty values left out
    const raw = {}; BK_KEYS.forEach((k) => { const v = store.get(k, undefined); if (v !== undefined && !bkEmpty(k, v)) raw[k] = v; });
    return bkClean(raw).map;
  }
  function bkCounts(m) {
    const u = m['bref.unit'] || {}, n = (k) => (m[k] ? m[k].length : 0);
    const nz = (o) => (o ? Object.keys(o).length : 0);
    return [
      ['Highlights and notes', n('bref.highlights')], ['Pins', n('bref.pins')], ['Review items', n('bref.review')], ['Flashcards', n('bref.flash')],
      ['My unit notes', Object.keys(u).length], ['Sections you have read', nz(m['bref.read'])], ['Chapters with quiz results', nz(m['bref.quizstats'])],
      ['Practice questions tried', nz(m['bref.tried'])], ['Timed and mock sets', n('bref.sessions')], ['Examination date', m['bref.examdate'] ? 1 : 0], ['Reading settings', m['bref.settings'] ? 1 : 0]
    ];
  }
  function bkMerge(dev, file) {     // keeps everything on the device, adds what is new, and lets the newer or further-along item win
    const out = JSON.parse(JSON.stringify(dev)), g = (k) => file[k];
    if (g('bref.highlights')) { const a = out['bref.highlights'] || (out['bref.highlights'] = []);
      g('bref.highlights').forEach((h) => { const ex = a.find((x) => x.id === h.id); if (!ex) a.push(h); else if ((h.t2 || h.t || 0) > (ex.t2 || ex.t || 0)) Object.assign(ex, h); }); }
    if (g('bref.pins')) { const a = out['bref.pins'] || (out['bref.pins'] = []); g('bref.pins').forEach((p) => { if (a.length < PIN_MAX && !a.some((x) => x.id === p.id)) a.push(p); }); }
    if (g('bref.flash')) { const a = out['bref.flash'] || (out['bref.flash'] = []);
      g('bref.flash').forEach((c) => { const ex = a.find((x) => x.id === c.id); if (!ex) a.push(c); else if ((c.t2 || 0) > (ex.t2 || 0)) Object.assign(ex, c); }); }
    if (g('bref.review')) { const a = out['bref.review'] || (out['bref.review'] = []); const cards = out['bref.flash'] || [];
      g('bref.review').forEach((r) => { if (r.k.indexOf('fc.') === 0 && !cards.some((c) => c.id === r.k.slice(3))) return; const ex = a.find((x) => x.k === r.k); if (!ex) a.push(r); else if (r.box > ex.box) Object.assign(ex, r); }); }
    if (out['bref.review']) { const cards = out['bref.flash'] || []; out['bref.review'] = out['bref.review'].filter((r) => r.k.indexOf('fc.') !== 0 || cards.some((c) => c.id === r.k.slice(3))); }
    if (g('bref.reviewdone')) out['bref.reviewdone'] = Math.max(out['bref.reviewdone'] || 0, g('bref.reviewdone'));
    ['bref.quizstats', 'bref.tried'].forEach((k) => { if (g(k)) { const o = out[k] || (out[k] = {}); Object.keys(g(k)).forEach((x) => { if (!o[x] || o[x].a < g(k)[x].a) o[x] = g(k)[x]; }); } });
    if (g('bref.read')) { const o = out['bref.read'] || (out['bref.read'] = {}); Object.keys(g('bref.read')).forEach((id) => { const x = o[id] || (o[id] = { o: 0, f: 0 }); x.o = Math.max(x.o || 0, g('bref.read')[id].o); x.f = Math.max(x.f || 0, g('bref.read')[id].f); }); }
    if (g('bref.unit')) { const o = out['bref.unit'] || (out['bref.unit'] = {}); Object.keys(g('bref.unit')).forEach((f) => { if (!String(o[f] || '').trim()) o[f] = g('bref.unit')[f]; }); }
    if (g('bref.sessions')) { const a = out['bref.sessions'] || (out['bref.sessions'] = []); g('bref.sessions').forEach((s) => { if (!a.some((x) => x.t === s.t)) a.push(s); }); a.sort((p, q) => p.t - q.t); out['bref.sessions'] = a.slice(-SES_MAX); }
    ['bref.grades', 'bref.examdate', 'bref.settings', 'bref.recent', 'bref.searches', 'bref.position', 'bref.lastcolor', 'bref.sidebar'].forEach((k) => { if (g(k) !== undefined && out[k] === undefined) out[k] = g(k); });
    return out;
  }
  function bkExport() {
    const m = bkDevice();
    if (!Object.keys(m).length) { toast('There is nothing to back up yet.'); return; }
    saveFile('bedside-ref-backup-' + stamp() + '.json', JSON.stringify({ app: 'bedside-ref', version: 5, exported: new Date().toISOString(), build: BUILD, keys: m }, null, 1), 'application/json');
  }
  let bkFile = null;
  function bkOpen(map, skip, name, exported, legacy) {
    bkFile = map;
    const dev = bkDevice(), fc = bkCounts(map), dc = bkCounts(dev);
    $('#bkWhat').textContent = (name ? name : 'the file') + (exported ? ', saved ' + exported : '');
    $('#bkRows').innerHTML = fc.map((r, i) => (r[1] || dc[i][1]) ? '<tr><th scope="row">' + esc(r[0]) + '</th><td>' + r[1] + '</td><td>' + dc[i][1] + '</td></tr>' : '').join('');
    $('#bkSkip').textContent = (skip ? skip + ' item' + (skip === 1 ? ' in the file was' : 's in the file were') + ' not readable and will be skipped. ' : '') + (legacy ? 'This is an older backup. It holds only highlights, pins, Review items, flashcards, My unit notes and examination data, so Replace would also clear your quiz results and reading settings.' : '');
    $('#bkMsg').textContent = '';
    $('#bkMerge').checked = true; bkMode();
    closeAll(); $('#bkPop').hidden = false; scrim.hidden = false;
    setTimeout(() => $('#bkH').focus(), 50);
  }
  function bkMode() {
    const rep = $('#bkReplace').checked;
    $('#bkExplain').textContent = rep
      ? 'Replace makes this device match the file. Anything on this device that is not in the file is removed, including highlights, flashcards, Review items, and your unit notes. Save a copy of this device first if you are not sure. You can undo for a short time after the app restarts.'
      : 'Merge keeps everything on this device and adds what is new from the file. When both have the same highlight or flashcard, the newer edit is kept. For a Review item, the one further along is kept. Your reading settings and My unit notes on this device are not overwritten.';
    $('#bkGo').textContent = rep ? 'Replace this device with the file' : 'Merge the file in';
    $('#bkGo').classList.toggle('danger', rep);
  }
  function bkClose() { bkFile = null; closeAll(); }
  const BK_UNDO = 'bref.bkundo';     // in sessionStorage only; it holds the device as it was just before a restore
  function bkApply() {
    if (!bkFile) return;
    const rep = $('#bkReplace').checked, dev = bkDevice(), before = {};
    BK_KEYS.forEach((k) => { const v = localStorage.getItem(k); if (v != null) before[k] = v; });   // raw text, exactly as stored
    let undoOk = true;
    try { sessionStorage.setItem(BK_UNDO, JSON.stringify({ before: before, mode: rep ? 'replace' : 'merge' })); } catch (e) { undoOk = false; }
    const result = rep ? bkFile : bkMerge(dev, bkFile);
    if (result['bref.review']) { const cards = result['bref.flash'] || []; result['bref.review'] = result['bref.review'].filter((r) => r.k.indexOf('fc.') !== 0 || cards.some((c) => c.id === r.k.slice(3))); }   // no Review item for a card that is not there
    try {
      BK_KEYS.forEach((k) => { if (result[k] !== undefined && !bkEmpty(k, result[k])) localStorage.setItem(k, JSON.stringify(result[k])); else if (rep || k in dev) localStorage.removeItem(k); });
    } catch (e) {
      BK_KEYS.forEach((k) => { if (before[k] != null) try { localStorage.setItem(k, before[k]); } catch (x) {} else try { localStorage.removeItem(k); } catch (x) {} });
      try { sessionStorage.removeItem(BK_UNDO); } catch (x) {}
      $('#bkMsg').textContent = 'The device could not hold the restored data, so nothing was changed.'; return;
    }
    if (!undoOk) try { sessionStorage.setItem('bref.bknoundo', '1'); } catch (e) {}
    location.reload();
  }
  function bkAfter() {              // runs at start: after a restore, tell what happened and offer Undo
    let u = null; try { u = JSON.parse(sessionStorage.getItem(BK_UNDO) || 'null'); } catch (e) {}
    let undone = false; try { undone = !!sessionStorage.getItem('bref.bkundone'); sessionStorage.removeItem('bref.bkundone'); } catch (e) {}
    if (undone) { setTimeout(() => toast('Undone. This device is back as it was before the restore.'), 700); return; }
    let noU = false; try { noU = !!sessionStorage.getItem('bref.bknoundo'); sessionStorage.removeItem('bref.bknoundo'); } catch (e) {}
    if (!u && !noU) return;
    if (u) try { sessionStorage.removeItem(BK_UNDO); } catch (e) {}
    const word = u && u.mode === 'replace' ? 'Restored. This device now matches the file.' : 'Merged. Your device now has everything from the file.';
    if (!u || !isObj(u.before)) { toast(word); return; }
    setTimeout(() => toast(word, 'Undo', () => {
      BK_KEYS.forEach((k) => { if (typeof u.before[k] === 'string') localStorage.setItem(k, u.before[k]); else localStorage.removeItem(k); });
      try { sessionStorage.setItem('bref.bkundone', '1'); } catch (e) {}
      location.reload();
    }), 700);
  }
  $('#nBackup').addEventListener('click', bkExport);
  $('#setBackup').addEventListener('click', bkExport);
  $('#nImport').addEventListener('click', () => $('#nFile').click());
  $('#setRestore').addEventListener('click', () => $('#nFile').click());
  $('#nFile').addEventListener('change', async (e) => {
    const f = e.target.files[0]; e.target.value = ''; if (!f) return;
    try {
      if (f.size > 25 * 1024 * 1024) throw new Error('size');
      const d = JSON.parse(await f.text());
      let keys = null, when = '', legacy = false;
      if (isObj(d) && d.app === 'bedside-ref' && +d.version >= 5) { if (!isObj(d.keys)) throw new Error('format'); keys = d.keys; }
      else { keys = bkLegacy(d); legacy = true; }
      if (!keys) throw new Error('format');
      if (isObj(d) && typeof d.exported === 'string' && /^\d{4}-\d{2}-\d{2}/.test(d.exported)) when = d.exported.slice(0, 10);
      const c = bkClean(keys);
      if (Object.keys(c.map).every((k) => bkEmpty(k, c.map[k]))) { toast('That backup has nothing to restore.'); return; }
      bkOpen(c.map, c.skip, f.name.slice(0, 80), when, legacy);
    } catch (er) { toast('That file is not a Bedside Ref backup.'); }
  });
  $('#bkGo').addEventListener('click', bkApply);
  $('#bkCancel').addEventListener('click', bkClose);
  $('#bkClose').addEventListener('click', bkClose);
  $('#bkCopy').addEventListener('click', () => { bkExport(); $('#bkMsg').textContent = 'A copy of this device was sent to your downloads or share sheet.'; });
  $('#bkPop').addEventListener('change', (e) => { if (e.target.name === 'bkMode') bkMode(); });
  $('#bkPop').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); bkClose(); } });

  // ---------- settings sheet ----------
  $('#setBtn').addEventListener('click', () => { closeAll(); $('#settings').hidden = false; scrim.hidden = false; });
  $('#setClose').addEventListener('click', closeAll);
  // TS1: Text size sheet: a slider (70 to 200 percent, steps of 5) with a live preview of the text you were reading
  const tsS = $('#tsSheet'), tsR = $('#tsRange');
  const TS_FALLBACK = '<h3><span class="h3num">16.2</span>The Knee Mottling Score</h3><p>Mottling is patchy, reticulated skin discoloration reflecting microcirculatory failure. Ait-Oufella\'s mottling score grades it by how far the mottling extends from the knee. It\'s highly reproducible between observers, takes 5 seconds, and both the score and its <em>change during resuscitation</em> predict survival in septic shock.</p>';
  function tsClean(e) {
    const x = e.cloneNode(true); x.removeAttribute('id'); x.removeAttribute('tabindex');
    $$('[id]', x).forEach((y) => y.removeAttribute('id'));
    $$('button, .ui, input, mark.hit', x).forEach((y) => y.remove());
    $$('a', x).forEach((a) => { a.removeAttribute('href'); a.setAttribute('tabindex', '-1'); });
    return x.outerHTML;
  }
  function tsSample() {
    const c = $('#content'); if (!c || parse().ch < 0) return TS_FALLBACK;
    const hs = $$('h3', c).filter((h) => h.offsetParent && !h.classList.contains('secrefhead'));
    const h = hs.filter((x) => x.getBoundingClientRect().top < window.innerHeight * 0.45).pop() || hs[0];
    if (!h) return TS_FALLBACK;
    let out = tsClean(h), n = h.nextElementSibling, k = 0;
    while (n && k < 3 && !/^H[1-3]$/.test(n.tagName)) { if (n.matches('p, ul, ol') && !n.classList.contains('ui')) { out += tsClean(n); k++; } n = n.nextElementSibling; }
    return k ? out : TS_FALLBACK;
  }
  function tsSync() {
    const v = settings.fs; tsR.value = v;
    tsR.style.setProperty('--p', ((v - 70) / 130 * 100).toFixed(2) + '%');
    $('#tsOut').textContent = v + '%'; $('#tsStd').hidden = v !== 100;
    tsR.setAttribute('aria-valuetext', v + ' percent' + (v === 100 ? ', standard' : ''));
    $('#tsReset').disabled = v === 100; $('#tsSmall').disabled = v <= 70; $('#tsBig').disabled = v >= 200;
  }
  function tsSet(v) { v = Math.max(70, Math.min(200, Math.round(v / 5) * 5)); if (v !== settings.fs) { settings.fs = v; applySettings(); } tsSync(); }
  $('#tsOpen').addEventListener('click', () => {
    $('#settings').hidden = true; tsS.style.setProperty('--tsk', sysTextScale().toFixed(3));
    $('#tsPrev').innerHTML = tsSample(); $('#tsPrev').scrollTop = 0; tsSync();
    tsS.hidden = false; scrim.hidden = false; tsR.focus({ preventScroll: true });
  });
  $('#tsClose').addEventListener('click', closeAll);
  tsR.addEventListener('input', () => tsSet(+tsR.value));
  $('#tsSmall').addEventListener('click', () => tsSet(settings.fs - 5));
  $('#tsBig').addEventListener('click', () => tsSet(settings.fs + 5));
  $('#tsReset').addEventListener('click', () => tsSet(100));
  $$('#settings .seg, #settings .fontpick').forEach((seg) => seg.addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; const k = seg.dataset.key, was = settings[k]; settings[k] = b.dataset.v; applySettings(); if (k === 'flow' && was !== b.dataset.v) reflow();
    if (k === 'level' && was !== b.dataset.v) refreshLevel();
    if (k === 'bbar' && b.dataset.v === 'on' && was !== 'on' && !window.matchMedia('screen and (max-width: 760px), screen and (pointer: coarse)').matches) toast('The bottom toolbar shows on phones, tablets, and narrow windows.');
    if (k === 'tables' && b.dataset.v === 'cards' && was !== 'cards' && !window.matchMedia('screen and (max-width: 760px)').matches) toast('Cards show on phones and narrow windows.');
    if (k === 'awake' && b.dataset.v === 'on' && was !== 'on') toast(canWake() ? 'The screen stays on while the app is open.' : 'This browser cannot keep the screen on. Use your device\u2019s display settings.');
    if (k === 'nightsched' && b.dataset.v === 'on' && was !== 'on') toast(settings.theme === 'lowvision' ? 'Low vision stays on. The schedule works with the other themes.' : 'Night turns on from 19:00 to 07:00.'); }));
  $('#setReset').addEventListener('click', () => { const was = settings.flow; settings = Object.assign({}, DEFAULTS); applySettings(); if (was !== settings.flow) reflow(); refreshLevel(); });
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applySettings);

  // ---------- keyboard (desktop) ----------
  document.addEventListener('keydown', (e) => {
    if (e.target.closest('input,textarea')) return;
    if (e.key === 'Escape') closeAll();
    if ((e.key === '/' || (e.key === 'f' && (e.metaKey || e.ctrlKey)))) { e.preventDefault(); openSearch(); }
    if (cur >= 0 && !e.metaKey && !e.ctrlKey && !e.altKey && !e.target.closest('.tw, [role="region"], [role="group"], select')) {   // G4: arrows scroll a focused wide table
      if (e.key === 'ArrowRight' && cur < CH.length - 1) go(chHash(cur + 1));
      if (e.key === 'ArrowLeft' && cur > 0) go(chHash(cur - 1));
    }
  });

  // ---------- toast ----------
  // Every toast hides itself: 2.6 s for a plain message, 3 s when it has a button (Undo, Update; Hanniel, Dec 6). A tap on the
  // message (not the button) dismisses it at once. iOS freezes timers while the app is in the background or the
  // screen is locked, so the toast also keeps its own deadline and hides on return if that has passed (fix Dec 6).
  const toastEl = $('#toast');
  function toastHide() { clearTimeout(toastEl._t); toastEl._t = 0; toastEl._until = 0; toastEl.hidden = true; }
  function toast(msg, btn, fn) {
    const t = toastEl; t.innerHTML = esc(msg) + (btn ? '<button>' + esc(btn) + '</button>' : ''); t.hidden = false;
    if (btn) $('button', t).onclick = (e) => { e.stopPropagation(); toastHide(); fn(); };
    const ms = btn ? 3000 : 2600;
    clearTimeout(t._t); t._until = Date.now() + ms; t._t = setTimeout(toastHide, ms);
  }
  toastEl.addEventListener('click', toastHide);
  const toastLate = () => { if (!toastEl.hidden && toastEl._until && Date.now() >= toastEl._until) toastHide(); };
  document.addEventListener('visibilitychange', toastLate);
  window.addEventListener('pageshow', toastLate);
  window.addEventListener('focus', toastLate);

  // ---------- What's new and offline status (build G1) ----------
  // META.news comes from app-src/whatsnew.py, newest first; each entry's 'since' is a build version (YYYY-MM-DD.HHMM).
  // bref.seenver holds the newest app version this device has opened. After an update, the entries newer than it show
  // once in #newsSheet; a first visit shows nothing; someone who used the app before this feature sees the latest entry.
  const BUILD = document.body.dataset.build || '', NEWS = META.news || [], K_SEEN = 'bref.seenver';
  const revCh = CH.findIndex((c) => /revision history/i.test(c.title || ''));
  const newsHtml = (list) => list.map((n) => '<h3 class="newsd">' + esc(n.date) + '</h3><ul class="newsl">' + n.items.map((i) => '<li>' + esc(i) + '</li>').join('') + '</ul>').join('');
  function newsDue() {
    const seen = store.get(K_SEEN, null);
    let list = [];
    if (seen == null) list = store.get('bref.disclaimer', '') ? NEWS.slice(0, 1) : [];
    else if (seen < BUILD) list = NEWS.filter((n) => n.since > seen);
    if (BUILD && (seen == null || seen < BUILD)) store.set(K_SEEN, BUILD);   // never moves back to an older copy's version
    return list;
  }
  function showNews(list) {
    if (!list.length) return;
    closeAll();
    $('#newsVer').textContent = 'Version ' + BUILD;
    $('#newsBody').innerHTML = newsHtml(list.slice(0, 2)) + (list.length > 2 ? '<p class="fine">Earlier changes are on the What&rsquo;s new page.</p>' : '');
    $('#newsSheet').hidden = false; scrim.hidden = false;
    setTimeout(() => $('#newsH').focus(), 50);
  }
  $('#newsClose').addEventListener('click', closeAll);
  $('#newsOk').addEventListener('click', closeAll);
  $('#newsAll').addEventListener('click', () => { closeAll(); go('#/news', { back: cur >= 0 }); });
  function renderNews() {
    cur = -1;
    $('#bartitle').textContent = 'What’s new'; document.title = 'What’s new | Bedside Ref';
    const rev = revCh >= 0 ? ' Changes to the book&rsquo;s own text are listed in the <a href="' + chHash(revCh) + '">Revision History</a> at the end of the book.' : '';
    page.innerHTML = '<div id="content" class="terms about news"><h2><span class="h2ttl">What&rsquo;s new</span></h2>' +
      '<h3 class="newsd">Offline copy and updates</h3><div class="offcard" data-off role="status" aria-live="polite"></div>' +
      '<p>Changes to the app, newest first.' + rev + '</p>' + newsHtml(NEWS) + '</div>' +
      '<div class="chnav ui"><button data-act="home"><small>&larr; Back to</small><b>Home</b></button></div>';
    markToc(-1); $('#prog i').style.width = '0'; window.scrollTo(0, 0);
    drawOff();
  }

  // Offline status. States: checking, file (opened as a file), none (no service worker), error, saving (first save),
  // ready, old (an older version is the saved copy), downloading (a new version is coming), update (a new version waits).
  const SWOK = /^https?:$/.test(location.protocol) && 'serviceWorker' in navigator && !!window.caches;
  const hadCtl = SWOK && !!navigator.serviceWorker.controller;
  let swReg = null, offState = 'checking', offVer = '', offErr = false, lastUpd = 0, asked = false, offRun = 0, updating = false;
  const OFFTXT = {
    checking: 'Checking…',
    file: 'Not available here. The app saves itself for offline use only when it is opened from its web address, not as a file.',
    none: 'This browser cannot save the book for offline use. It still works online.',
    error: 'Could not be set up in this browser. The app still works online.',
    saving: 'Saving the book on this device. Keep the app open and online for about a minute.',
    ready: 'Ready. The whole book works without a connection.',
    old: 'Version %v is saved for offline use. This version will be saved the next time you open the app online.',
    downloading: 'A new version is downloading. Your saved copy still works offline.',
    update: 'A new version is ready. Tap Update now to switch to it. Your highlights, notes, and pins carry over.'
  };
  const OFFDOT = { ready: 'ok', update: 'up', downloading: 'up', old: 'up', saving: 'up', file: 'no', none: 'no', error: 'no' };
  function drawOff() {
    const away = !navigator.onLine && /ready|old|update|downloading/.test(offState) ? ' You are offline now.' : '';
    const btns = offState === 'update' ? '<button class="btn" type="button" data-offact="update">Update now</button>' :
      (swReg && offState !== 'downloading' && offState !== 'saving' ? '<button class="btn alt" type="button" data-offact="check">Check for updates</button>' : '');
    const h = '<p class="offst"><span class="offdot ' + (OFFDOT[offState] || '') + '" aria-hidden="true"></span><span>' + esc(OFFTXT[offState].replace('%v', offVer) + away) + '</span></p>' +
      '<p class="offver">App version ' + esc(BUILD) + '</p>' + (btns ? '<div class="offbtns">' + btns + '</div>' : '');
    $$('[data-off]').forEach((el) => { if (el.innerHTML !== h) el.innerHTML = h; el.dataset.state = offState; });
    $('#updBtn').hidden = offState !== 'update';
  }
  async function offCheck() {
    const run = ++offRun;
    let st;
    if (!/^https?:$/.test(location.protocol)) st = 'file';
    else if (!SWOK) st = 'none';
    else if (!swReg) st = offErr ? 'error' : 'checking';
    else if (swReg.waiting && navigator.serviceWorker.controller) st = 'update';
    else if (swReg.installing && navigator.serviceWorker.controller) st = 'downloading';
    else {
      const full = [];
      try {
        for (const k of await caches.keys()) {
          if (k.indexOf('bedside-ref-') === 0 && await caches.match('index.html', { cacheName: k, ignoreSearch: true })) full.push(k.slice(12));
        }
      } catch (e) {}
      full.sort();
      if (swReg.active && full.indexOf(BUILD) >= 0) { st = 'ready'; offVer = BUILD; }
      else if (swReg.active && full.length) { st = 'old'; offVer = full[full.length - 1]; }
      else st = 'saving';
    }
    if (run !== offRun) return;   // a newer check started meanwhile
    offState = st; drawOff();
    // once per device: the first time a whole copy is saved (a fast install can skip the 'saving' state, so no 'was' check)
    if (st === 'ready' && !hadCtl && !store.get('bref.offok', false)) { store.set('bref.offok', true); toast('Saved for offline use. The book now works without a connection.'); }
    if (st === 'ready' && hadCtl) store.set('bref.offok', true);
    if (st === 'update' && !asked) { asked = true; toast('A new version of the book is ready.', 'Update', doUpdate); }
  }
  function doUpdate() {
    const w = swReg && swReg.waiting;
    if (w) { updating = true; toast('Updating…'); w.postMessage('skip'); } else offCheck();
  }
  async function checkUpdates() {
    if (!swReg) return;
    if (!navigator.onLine) { toast('You are offline. Connect to the internet to check for updates.'); return; }
    toast('Checking for updates…');
    try { await swReg.update(); } catch (e) { toast('Could not check right now. Try again when you are online.'); return; }
    lastUpd = Date.now();
    await offCheck();
    if (offState === 'ready' || offState === 'old') toast('You have the latest version.');
    else if (offState === 'downloading') toast('A new version is downloading. It will be ready in a moment.');
  }
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-offact]');
    if (!b) return;
    e.preventDefault();
    if (b.dataset.offact === 'update') doUpdate(); else checkUpdates();
  });
  $('#updBtn').addEventListener('click', doUpdate);
  $('#setBtn').addEventListener('click', () => offCheck());
  window.addEventListener('online', () => offCheck());
  window.addEventListener('offline', () => offCheck());
  document.addEventListener('visibilitychange', () => {   // a long-open app still finds updates: check on return, at most every 30 minutes
    if (document.visibilityState !== 'visible' || !swReg) return;
    if (navigator.onLine && Date.now() - lastUpd > 30 * 60e3) { lastUpd = Date.now(); swReg.update().catch(() => {}); }
    offCheck();
  });
  if (SWOK) {
    navigator.serviceWorker.register('sw.js').then((reg) => {
      swReg = reg; lastUpd = Date.now();
      const watch = (w) => { if (w) w.addEventListener('statechange', () => offCheck()); };
      watch(reg.installing); watch(reg.waiting);
      reg.addEventListener('updatefound', () => { watch(reg.installing); offCheck(); });
      offCheck();
    }).catch(() => { offErr = true; offCheck(); });
    let reloaded = false;
    // reload when an update replaces the worker; the first save (no worker before) keeps the page as it is
    navigator.serviceWorker.addEventListener('controllerchange', () => { if ((hadCtl || updating) && !reloaded) { reloaded = true; location.reload(); } else offCheck(); });
  }
  offCheck();

  // ---------- first-run disclaimer ----------
  // ---------- first-run tour (build U6): five short cards after the disclaimer on a first visit; menu: Quick tour ----------
  const TOUR = [
    ['Find your way', '<p>Tap <b>&#9776;</b> (or the title bar) for <b>Contents</b>: every Part, section, and subsection. The <b>magnifier</b> searches the whole book; abbreviations and bedside nicknames work, such as DKA or levo.</p><p>Every section number in the text is a link, and <em>Back to&hellip;</em> returns you.</p>'],
    ['Make it yours', '<p>Select text to <b>highlight</b> it, add a <b>note</b>, or make a <b>flashcard</b> that joins Review. Tap <b>&#9734;</b> beside a title to pin it to Home. <b>Aa</b> changes the text size, font, and theme, including Night for night shifts, and can add a <b>bottom toolbar</b> on phones.</p><p>Everything stays on this device. Never put patient-identifying information in a note.</p>'],
    ['Bedside tools', '<p><b>Quick lookup</b> finds a drug, an infusion, a laboratory value, or an abbreviation fast. <b>Bedside calculators</b> include MAP, P/F, drip rates, tap-through GCS, RASS, CAM-ICU, and CIWA-Ar, and the SOFA score. <b>My unit</b> keeps your own notes: phone numbers, where things are, and the policies to look up.</p>'],
    ['Study', '<p>Answers to <em>Check Yourself</em> questions and bedside cases stay hidden until you tap. Mark the ones you missed, and <b>Review</b> brings them back on a schedule, together with your own flashcards. <b>Quiz</b> asks 10 at a time, and the <b>Examination countdown</b> tracks your CCRN date.</p><p>Under each section title you can see when you last read it.</p>'],
    ['Your level and your unit', '<p>Pick <b>My level</b>: Home puts first what fits you. You can change it any time on Home or under <b>Aa</b>.</p>']
  ];
  let tourAt = 0;
  const lvNote = (k) => k === 'all' ? 'Home shows everything in the usual order.' : LEVELS[k].h + ': ' + LEVELS[k].sub + '.';
  function tourDraw() {
    const n = TOUR.length, s = TOUR[tourAt];
    $('#tourStep').textContent = (tourAt + 1) + ' of ' + n;
    $('#tourH').textContent = s[0];
    $('#tourBody').innerHTML = s[1] + (tourAt === n - 1 ? '<div class="tourlvl"><span class="seg" role="group" aria-label="My level">' +
      LV_KEYS.map((k) => '<button type="button" data-act="level" data-v="' + k + '" aria-pressed="' + (k === level()) + '">' + esc(LEVELS[k].name) + '</button>').join('') + '</span></div>' +
      '<p class="tourlvlnote" id="tourLvlNote" role="status" aria-live="polite">' + esc(lvNote(level())) + '</p>' +
      '<div class="tourunit"><p><b>My unit</b> is optional. The name and type you enter show on Home and beside every Institutional variation tag, to remind you to check your own unit&rsquo;s policy.</p>' +
      '<label for="tuName">Unit name</label><input id="tuName" data-unit="name" type="text" maxlength="60" autocomplete="off" value="' + esc(unitGet().name || '') + '" placeholder="The unit you work on">' +
      '<label for="tuType">Unit type</label><input id="tuType" data-unit="type" type="text" maxlength="60" autocomplete="off" value="' + esc(unitGet().type || '') + '" placeholder="For example: medical ICU, cardiac ICU"></div>' : '');
    $('#tourBack').hidden = tourAt === 0;
    $('#tourNext').textContent = tourAt === n - 1 ? 'Done' : 'Next';
  }
  function showTour() {
    tourAt = 0; tourDraw();
    $('#tourSheet').hidden = false; scrim.hidden = false;
    setTimeout(() => $('#tourH').focus(), 50);
  }
  const tourEnd = () => { store.set(K_TOUR, 'done'); closeAll(); unitRefresh(); };
  $('#tourNext').addEventListener('click', () => { if (tourAt >= TOUR.length - 1) { tourEnd(); return; } tourAt++; tourDraw(); $('#tourH').focus(); });
  $('#tourBack').addEventListener('click', () => { if (tourAt > 0) { tourAt--; tourDraw(); $('#tourH').focus(); } });
  $('#tourSkip').addEventListener('click', tourEnd);
  $('#tourClose').addEventListener('click', tourEnd);
  function showDisclaimer() {
    if (store.get('bref.disclaimer', '') === DISC_VER) return;
    const m = $('#discModal'); $('#discText').innerHTML = DISC; m.hidden = false; $('#discScrim').hidden = false;
    document.body.style.overflow = 'hidden';
    setTimeout(() => $('#discOk').focus(), 50);
    $('#discTerms').onclick = (e) => { e.preventDefault(); $('#discText').innerHTML = document.getElementById('terms').innerHTML; $('#discText').className = 'terms-in'; $('#discTerms').parentNode.hidden = true; };
    $('#discOk').onclick = () => { store.set('bref.disclaimer', DISC_VER); m.hidden = true; $('#discScrim').hidden = true; document.body.style.overflow = ''; };
  }

  // ---------- figure zoom (build ZM, Nov 28, 2026): tap a photo or a drawn figure in a chapter, or its Enlarge button,
  // to see it full screen. Pinch, double tap, the mouse wheel, the + and - buttons or keys zoom; drag or the arrow keys
  // move around; Fit resets; Close, Escape or a tap outside the figure closes. The viewer shows a copy: the chapter is
  // not changed. The caption is shown under the figure.
  const ZM_ICO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7.5"/><line x1="16.3" y1="16.3" x2="20.8" y2="20.8"/><path d="M11 7.8v6.4M7.8 11h6.4"/></svg>';
  const zmV = $('#zoomView'), zmStage = $('#zmStage'), zmCard = $('#zmCard');
  const zm = { s: 1, fit: 1, max: 4, x: 0, y: 0, w: 0, h: 0, src: null, pts: new Map(), pinch: null, drag: null, moved: false, tap: null };
  function zmName(f) {
    const c = $('.figcap', f), t = c ? c.textContent.replace(/\s+/g, ' ').trim() : '';
    const m = t.match(/^Figure\s+\d+(?:[.-]\d+)*[A-Za-z]?/);
    if (m) return m[0];
    const img = $('img', f); let alt = (img ? (img.getAttribute('alt') || '').trim() : '') || t.split(/(?<=\.)\s/)[0];
    alt = alt.replace(/\.$/, '');
    return alt ? 'photo: ' + (alt.length > 60 ? alt.slice(0, 60).replace(/\s+\S*$/, '') + '...' : alt) : 'photo';
  }
  function zmDecorate() {
    $$('#content .photo:not([data-zm]), #content .fig:not([data-zm])', page).forEach((f) => {
      const img = f.classList.contains('photo') ? $('img', f) : null;
      if (!img && !$('svg', f)) return;
      f.dataset.zm = '1';
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'zmb'; b.innerHTML = ZM_ICO; b.setAttribute('aria-label', 'Enlarge ' + zmName(f));
      const cap = $('.figcap', f);
      if (cap) cap.insertBefore(b, cap.firstChild);          // on the caption line, so it never covers the drawing
      else if (img) { const w = document.createElement('span'); w.className = 'zmwrap'; img.parentNode.insertBefore(w, img); w.appendChild(img); w.appendChild(b); }
      else f.insertBefore(b, f.firstChild);
    });
  }
  const zmStageBox = () => zmStage.getBoundingClientRect();
  function zmApply() {
    const r = zmStageBox(), W = r.width, H = r.height, cw = zm.w * zm.s, chh = zm.h * zm.s, m = 24;
    zm.x = cw <= W ? (W - cw) / 2 : Math.min(m, Math.max(W - cw - m, zm.x));
    zm.y = chh <= H ? (H - chh) / 2 : Math.min(m, Math.max(H - chh - m, zm.y));
    zmCard.style.transform = 'translate(' + zm.x.toFixed(1) + 'px,' + zm.y.toFixed(1) + 'px) scale(' + zm.s.toFixed(4) + ')';
    $('#zmPct').textContent = Math.round(zm.s / zm.fit * 100) + '%';
    $('#zmOut').disabled = zm.s <= zm.fit * 1.001; $('#zmIn').disabled = zm.s >= zm.max * 0.999;
  }
  function zmFit() {
    const r = zmStageBox();
    zm.w = zmCard.offsetWidth; zm.h = zmCard.offsetHeight;
    if (!zm.w || !zm.h || !r.width) return;
    zm.fit = Math.min((r.width - 24) / zm.w, (r.height - 24) / zm.h);
    zm.max = Math.max(zm.fit * 6, 3);
    zm.s = zm.fit; zm.x = (r.width - zm.w * zm.s) / 2; zm.y = (r.height - zm.h * zm.s) / 2;
    zmApply();
  }
  function zmTo(ns, cx, cy) {            // zoom to ns keeping the stage point (cx, cy) still
    const r = zmStageBox();
    if (cx == null) { cx = r.width / 2; cy = r.height / 2; }
    ns = Math.min(zm.max, Math.max(zm.fit, ns));
    zm.x = cx - (cx - zm.x) * ns / zm.s; zm.y = cy - (cy - zm.y) * ns / zm.s; zm.s = ns;
    zmApply();
  }
  function zmOpen(f, btn) {
    const c = f.cloneNode(true);
    $$('.zmb', c).forEach((x) => x.remove());
    const cap = $('.figcap', f), img = f.classList.contains('photo') ? $('img', c) : null;
    $('#zmCap').textContent = cap ? cap.textContent.replace(/\s+/g, ' ').trim() : '';
    $('#zmH').textContent = 'Enlarged ' + zmName(f).replace(/^photo: .*/, 'photo');
    zmCard.innerHTML = '';
    if (img) {
      img.removeAttribute('loading'); img.removeAttribute('style');
      zmCard.className = 'zmcard zmphoto';
      zmCard.style.width = Math.min(1600, +img.getAttribute('width') || img.naturalWidth || 1024) + 'px';
      zmCard.appendChild(img);
      if (!img.complete) img.addEventListener('load', () => { if (!zmV.hidden) zmFit(); }, { once: true });
    } else {
      zmCard.className = 'zmcard zmfig'; zmCard.style.width = '';
      Array.from(c.childNodes).forEach((n) => zmCard.appendChild(n));
    }
    zm.src = btn || $('.zmb', f);
    if (zm.src) try { zm.src.focus({ preventScroll: true }); } catch (e) {}
    zm.pts.clear(); zm.pinch = zm.drag = null;
    zmV.hidden = false; document.body.style.overflow = 'hidden';
    requestAnimationFrame(() => { zmFit(); a11yFocus($('#zmX')); });
  }
  function zmClose() {
    if (zmV.hidden) return;
    zmV.hidden = true; zmCard.innerHTML = ''; zm.pts.clear();
    document.body.style.overflow = '';
  }
  page.addEventListener('click', (e) => {
    const b = e.target.closest('#content .zmb');
    if (b) { e.preventDefault(); zmOpen(b.closest('[data-zm]'), b); return; }
    const t = e.target.closest('#content .photo img, #content .fig svg');
    if (!t || e.target.closest('a')) return;
    const sel = window.getSelection && window.getSelection();
    if (sel && !sel.isCollapsed && sel.toString().trim()) return;   // choosing text for a highlight, not a tap
    const f = t.closest('[data-zm]'); if (f) zmOpen(f, $('.zmb', f));
  });
  $('#zmX').addEventListener('click', zmClose);
  $('#zmFit').addEventListener('click', zmFit);
  $('#zmIn').addEventListener('click', () => zmTo(zm.s * 1.5));
  $('#zmOut').addEventListener('click', () => zmTo(zm.s / 1.5));
  const zmXY = (e) => { const r = zmStageBox(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
  zmStage.addEventListener('wheel', (e) => { e.preventDefault(); const p = zmXY(e); zmTo(zm.s * Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)), p.x, p.y); }, { passive: false });
  zmStage.addEventListener('pointerdown', (e) => {
    if (e.button > 0) return;
    try { zmStage.setPointerCapture(e.pointerId); } catch (x) {}
    zm.pts.set(e.pointerId, zmXY(e));
    if (zm.pts.size === 2) {
      const [a, b] = Array.from(zm.pts.values());
      zm.pinch = { d: Math.hypot(a.x - b.x, a.y - b.y) || 1, s: zm.s, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2, x: zm.x, y: zm.y }; zm.drag = null; zm.moved = true;
    } else if (zm.pts.size === 1) {
      const p = zmXY(e); zm.drag = { x0: p.x, y0: p.y, x: zm.x, y: zm.y }; zm.moved = false; zmStage.classList.add('zmgrab');
    }
  });
  zmStage.addEventListener('pointermove', (e) => {
    if (!zm.pts.has(e.pointerId)) return;
    zm.pts.set(e.pointerId, zmXY(e));
    if (zm.pinch && zm.pts.size >= 2) {
      const [a, b] = Array.from(zm.pts.values()), P = zm.pinch;
      const ns = Math.min(zm.max, Math.max(zm.fit, P.s * Math.hypot(a.x - b.x, a.y - b.y) / P.d)), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      zm.x = mx - (P.mx - P.x) * ns / P.s; zm.y = my - (P.my - P.y) * ns / P.s; zm.s = ns; zmApply();
    } else if (zm.drag) {
      const p = zmXY(e), dx = p.x - zm.drag.x0, dy = p.y - zm.drag.y0;
      if (Math.abs(dx) + Math.abs(dy) > 6) zm.moved = true;
      if (zm.moved) { zm.x = zm.drag.x + dx; zm.y = zm.drag.y + dy; zmApply(); }
    }
  });
  function zmUp(e) {
    if (!zm.pts.has(e.pointerId)) return;
    const p = zmXY(e); zm.pts.delete(e.pointerId);
    if (zm.pts.size === 1) { const q = Array.from(zm.pts.values())[0]; zm.pinch = null; zm.drag = { x0: q.x, y0: q.y, x: zm.x, y: zm.y }; return; }
    if (zm.pts.size) return;
    zm.pinch = null; zm.drag = null; zmStage.classList.remove('zmgrab');
    if (zm.moved || e.type === 'pointercancel') return;
    const onCard = zmCard.contains(e.target) || (e.target === zmStage && (() => { const c = zmCard.getBoundingClientRect(), r = zmStageBox(); const X = p.x + r.left, Y = p.y + r.top; return X >= c.left && X <= c.right && Y >= c.top && Y <= c.bottom; })());
    const now = Date.now();
    if (zm.tap && now - zm.tap.t < 320 && Math.hypot(p.x - zm.tap.x, p.y - zm.tap.y) < 30) {   // double tap: zoom in there, or back to fit
      zm.tap = null;
      if (zm.s > zm.fit * 1.05) zmFit(); else zmTo(zm.fit * 2.5, p.x, p.y);
      return;
    }
    zm.tap = { t: now, x: p.x, y: p.y };
    if (!onCard) setTimeout(() => { if (zm.tap && zm.tap.t === now) { zm.tap = null; zmClose(); } }, 330);
  }
  zmStage.addEventListener('pointerup', zmUp);
  zmStage.addEventListener('pointercancel', zmUp);
  zmStage.addEventListener('dblclick', (e) => e.preventDefault());
  zmV.addEventListener('gesturestart', (e) => e.preventDefault());
  zmV.addEventListener('keydown', (e) => {
    const k = e.key, step = 60;
    if (k === 'Escape') { e.preventDefault(); e.stopPropagation(); zmClose(); return; }
    if (e.target.closest('button') && (k === 'Enter' || k === ' ')) return;
    if (k === '+' || k === '=') zmTo(zm.s * 1.25);
    else if (k === '-' || k === '_') zmTo(zm.s / 1.25);
    else if (k === '0') zmFit();
    else if (k === 'ArrowLeft') { zm.x += step; zmApply(); }
    else if (k === 'ArrowRight') { zm.x -= step; zmApply(); }
    else if (k === 'ArrowUp') { zm.y += step; zmApply(); }
    else if (k === 'ArrowDown') { zm.y -= step; zmApply(); }
    else return;
    e.preventDefault(); e.stopPropagation();
  });
  window.addEventListener('resize', () => { if (!zmV.hidden) zmFit(); });
  window.addEventListener('hashchange', zmClose);

  // ---------- accessibility (build G4): focus, keyboard and screen reader help ----------
  // Panels and sheets: focus moves in when one opens, Tab stays inside, and focus goes back to the button that opened
  // it when it closes. After moving to a new page, focus goes to its heading (only if focus would otherwise be lost).
  // Wide tables that scroll sideways get a keyboard stop. Button rows get a group name. Nothing here changes the text.
  const A11Y_LAYERS = ['#zoomView', '#discModal', '#fbModal', '#bkPop', '#prPop', '#fcPop', '#tourSheet', '#newsSheet', '#hlpop', '#outline', '#settings', '#notes', '#search'];
  const A11Y_FOC = 'a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex]:not([tabindex="-1"])';
  const a11yShown = (el) => !!el && el.isConnected && !el.closest('[hidden]') && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const a11yDrawerModal = () => drawer.classList.contains('open') && !pinned();
  function a11yTop() {
    for (const q of A11Y_LAYERS) { const el = $(q); if (el && !el.hidden) return el; }
    return a11yDrawerModal() ? drawer : null;
  }
  const a11yFocusables = (el) => $$(A11Y_FOC, el).filter(a11yShown);
  const a11yLost = () => { const a = document.activeElement; return !a || a === document.body || a === document.documentElement || !a11yShown(a); };
  function a11yFocus(el) { if (!el) return; if (!el.matches(A11Y_FOC) && !el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1'); try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); } }
  const a11yOpener = new Map();
  function a11yOpened(el) {
    const a = document.activeElement;
    if (!a11yOpener.has(el)) a11yOpener.set(el, a && !el.contains(a) && a !== document.body ? a : null);
    setTimeout(() => {                 // other code may already have focused something inside (search box, heading, OK)
      if (el.hidden || (el === drawer && !a11yDrawerModal()) || el.contains(document.activeElement)) return;
      const pick = el === drawer ? $('#toclist .tocrow.cur button, #toclist .tocrow.cur a', el) : el === $('#outline') ? $('.oitem.cur', el) : null;
      a11yFocus(pick && a11yShown(pick) ? pick : a11yFocusables(el)[0] || el);
    }, 90);
  }
  let a11yNavT = 0;
  function a11yClosed(el) {
    const back = a11yOpener.get(el); a11yOpener.delete(el);
    setTimeout(() => {
      if (Date.now() - a11yNavT < 500) return;   // closed by moving to a new page: a11yNav puts focus on its heading
      if (a11yTop() || !(a11yLost() || el.contains(document.activeElement))) return;
      if (back && a11yShown(back)) a11yFocus(back); else a11yPageHead();
    }, 40);
  }
  function a11yWatch(el, isOpen) {
    let was = isOpen();
    new MutationObserver(() => { const now = isOpen(); if (now === was) return; was = now; if (now) a11yOpened(el); else a11yClosed(el); })
      .observe(el, { attributes: true, attributeFilter: ['hidden', 'class'] });
  }
  A11Y_LAYERS.forEach((q) => { const el = $(q); if (el) a11yWatch(el, () => !el.hidden); });
  a11yWatch(drawer, a11yDrawerModal);
  function a11yMenuState() {
    const open = pinned() ? !document.body.classList.contains('collapsed') : drawer.classList.contains('open');
    $('#menuBtn').setAttribute('aria-expanded', String(open));
  }
  new MutationObserver(a11yMenuState).observe(drawer, { attributes: true, attributeFilter: ['class'] });
  new MutationObserver(a11yMenuState).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Tab') {             // keep Tab inside an open panel
      const L = a11yTop(); if (!L) return;
      const f = a11yFocusables(L); if (!f.length) { e.preventDefault(); return; }
      const a = document.activeElement, first = f[0], last = f[f.length - 1];
      if (!L.contains(a)) { e.preventDefault(); a11yFocus(e.shiftKey ? last : first); }
      else if (e.shiftKey && (a === first || a === L)) { e.preventDefault(); a11yFocus(last); }
      else if (!e.shiftKey && a === last) { e.preventDefault(); a11yFocus(first); }
      return;
    }
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('[role="button"]:not(button)')) { e.preventDefault(); e.target.click(); }
  }, true);
  function a11yPageHead() {            // the heading of what is on screen now
    const t = location.hash.replace(/^#\/?/, '');
    const anchor = t && document.getElementById(decodeURIComponent(t.split('/').pop()));
    const h = $('mark.hit.flash, mark.hl.flash', page) || (anchor && page.contains(anchor) && anchor) || $('#content h2, section.chap h2, .home h1, #content h3', page) || page;
    a11yFocus(h);
  }
  let a11yFirst = true;
  function a11yNav() {                 // after moving to a new page, put focus on its heading if focus was lost
    if (a11yFirst) { a11yFirst = false; return; }
    a11yNavT = Date.now();
    const before = document.activeElement, fromLayer = !!a11yTop() || drawer.contains(before);
    setTimeout(() => {
      if (a11yTop()) return;
      if (fromLayer || a11yLost()) a11yPageHead();
    }, 160);
  }
  $('#skipBtn').addEventListener('click', () => { closeAll(); a11yPageHead(); });
  function a11yLabel(el, txt) { txt = (txt || '').replace(/\s+/g, ' ').trim(); if (txt && !el.hasAttribute('aria-label') && !el.hasAttribute('aria-labelledby')) el.setAttribute('aria-label', txt); }
  function cardPrep(tb) {           // U1: a simple table (one header row, no merged cells, 3+ columns) can show as cards
    if (tb.dataset.cardc) return; tb.dataset.cardc = '1';
    if (tb.querySelector('[rowspan],[colspan]') || tb.querySelector('table')) return;
    const rows = Array.from(tb.rows); if (rows.length < 2) return;
    const hd = Array.from(rows[0].cells);
    if (hd.length < 3 || hd.some((c) => c.tagName !== 'TH' || !c.textContent.trim())) return;
    if (rows.slice(1).some((r) => r.cells.length !== hd.length || Array.from(r.cells).some((c) => c.tagName === 'TH' && c.cellIndex > 0))) return;
    const lb = hd.map((c) => c.textContent.replace(/\s+/g, ' ').trim());
    tb.classList.add('cardok'); rows[0].classList.add('cardh');
    rows.slice(1).forEach((r) => Array.from(r.cells).forEach((c, k) => { c.dataset.lbl = lb[k]; }));
  }
  function a11yTables(all) {
    $$(all ? '.tw' : '.tw:not([data-twc])', page).forEach((w) => {
      w.dataset.twc = '1';
      const tb = $('table', w); if (tb) cardPrep(tb);
      if (tb) tb.classList.toggle('c2', Array.from(tb.rows).every((r) => r.cells.length <= 2));   // two-column tables fit the screen: no 420 px minimum, so no sideways scroll and no sticky column (iOS Safari crashed on Section 49's ~600 sticky cells)
      const over = w.scrollWidth > w.clientWidth + 2;
      w.classList.toggle('twx', over);
      if (tb) { const c0 = tb.rows[0] && tb.rows[0].cells[0]; tb.classList.toggle('stk', over && !tb.querySelector('[rowspan],[colspan]') && !!c0 && c0.offsetWidth <= w.clientWidth * 0.45); }
      if (over && !w.hasAttribute('tabindex')) {
        const hs = $$('tr:first-child th', w).map((x) => x.textContent.replace(/\s+/g, ' ').trim()).filter(Boolean).join(', ');
        let nm = 'Wide table' + (hs ? ': ' + (hs.length > 70 ? hs.slice(0, 70).replace(/\s+\S*$/, '') + '...' : hs) : '') + '. Scroll sideways to see every column.';
        const used = new Set($$('.tw[role="region"]', page).map((x) => x.getAttribute('aria-label')));
        for (let k = 2; used.has(nm); k++) nm = nm.replace(/( \(\d+\))?\. Scroll/, ' (' + k + '). Scroll');
        w.setAttribute('tabindex', '0'); w.setAttribute('role', 'region'); w.setAttribute('aria-label', nm);
      }
      else if (!over && w.getAttribute('role') === 'region') { w.removeAttribute('tabindex'); w.removeAttribute('role'); w.removeAttribute('aria-label'); }
    });
  }
  function a11yPass(all) {
    $('#appH1').hidden = !!$('h1', page);
    $$('.home h3', page).forEach((h) => h.setAttribute('aria-level', '2'));
    $$('.sopts:not([role])', page).forEach((g) => { g.setAttribute('role', 'group'); const q = g.closest('.sgrp, .sstep'); a11yLabel(g, q && $('.sq', q) ? $('.sq', q).textContent.replace(/^\s*\d+\s*/, '') : ''); });
    $$('.cseg .seg:not([role])', page).forEach((g) => { g.setAttribute('role', 'group'); a11yLabel(g, g.previousElementSibling ? g.previousElementSibling.textContent : ''); });
    a11yTables(all);
    zmDecorate();
  }
  $$('#settings .setrow').forEach((r) => { const g = $('.seg, .fontpick', r); if (g) { g.setAttribute('role', 'group'); a11yLabel(g, $('span', r).textContent); } });
  let a11yT = 0, a11yAll = false;
  const a11ySoon = (all) => { a11yAll = a11yAll || !!all; cancelAnimationFrame(a11yT); a11yT = requestAnimationFrame(() => { const x = a11yAll; a11yAll = false; a11yPass(x); }); };
  new MutationObserver(() => a11ySoon(false)).observe(page, { childList: true, subtree: true });
  new MutationObserver(() => a11ySoon(true)).observe(document.documentElement, { attributes: true });
  let a11yRz = 0; window.addEventListener('resize', () => { clearTimeout(a11yRz); a11yRz = setTimeout(() => a11ySoon(true), 200); });

  // ---------- N1: jump menus, print one section or subsection, recommend the app ----------
  const PRN_ICO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.5 8.5V3.5a1 1 0 0 1 1-1h9a1 1 0 0 1 1 1v5"/><path d="M6.5 17H4.5a2 2 0 0 1-2-2v-4.5a2 2 0 0 1 2-2h15a2 2 0 0 1 2 2V15a2 2 0 0 1-2 2h-2"/><rect x="6.5" y="13.5" width="11" height="8" rx="1"/></svg>';
  const SHEET_ICO = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4.5" y="2.5" width="15" height="19" rx="2.2"/><path d="M8.5 7.5h7M8.5 12h7M8.5 16.5h4.3"/></svg>';
  const SHARE_URL = 'https://app.vantageinfusions.com/';
  const plainOf = (el) => { const x = el.cloneNode(true); $$('.ui', x).forEach((n) => n.remove()); return x.textContent.replace(/\s+/g, ' ').trim(); };
  function jumpTo(h) {
    if (!h) return;
    h.scrollIntoView({ block: 'start' });
    h.classList.add('jumped'); setTimeout(() => h.classList.remove('jumped'), 3000);
    h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true });
  }
  function addJumps(sec, i) {        // a "Jump to ..." menu under every subsection with 4 or more topic headings (.ui, so text offsets are unchanged)
    const c = CH[i], drug = c.id === 's32', all = $$('h3, h4', sec).filter((h) => !h.closest('div.adv')), groups = []; let g = null;
    all.forEach((h) => {
      if (h.tagName === 'H3') { g = h.classList.contains('secrefhead') ? null : { h: h, items: [] }; if (g) groups.push(g); }
      else if (g) g.items.push(h);
    });
    const menus = groups.filter((x) => x.items.length >= (drug ? 1 : 4));
    menus.forEach((x, n) => {
      const id = 'jmp' + i + '-' + n, box = document.createElement('div'); box.className = 'jump ui'; box._items = x.items; x.box = box;
      box.innerHTML = '<label for="' + id + '">' + (drug ? 'Jump to a drug' : 'Jump to a topic in this subsection') + '</label><select id="' + id + '"><option value="">Choose one&hellip;</option>' +
        x.items.map((h, k) => '<option value="' + k + '">' + esc(plainOf(h)) + '</option>').join('') + '</select>';
      x.h.after(box);
    });
    if (!drug || !menus.length) return;
    const gname = (x) => { const a = $('.h3num', x.h), t = $('.h3ttl', x.h); return a && t ? a.textContent.trim() + ' ' + t.textContent.trim() : plainOf(x.h); };
    const total = menus.reduce((s, x) => s + x.items.filter((h) => h.id !== 'm-bolus').length, 0);   // the bolus table is not a drug
    const det = document.createElement('details'); det.className = 'drugov ui'; det.open = false; det._groups = menus;
    det.innerHTML = '<summary>All ' + total + ' drugs in Section 49: overview</summary>' + menus.map((x, gi) =>
      '<p class="ovg">' + esc(gname(x)) + '</p><div class="chips">' + x.items.map((h, k) => '<button type="button" class="chip" data-act="ovjump" data-g="' + gi + '" data-k="' + k + '">' + esc(plainOf(h)) + '</button>').join('') + '</div>').join('');
    const anchor = $('.lastread', sec) || $('.pinrow', sec); if (anchor) anchor.after(det);
    menus.forEach((x) => x.items.forEach((h) => {          // "Back to the drug list" at the end of each monograph
      const nx = all[all.indexOf(h) + 1]; if (!nx) return;
      const p = document.createElement('p'); p.className = 'backlist ui'; p._box = x.box;
      p.innerHTML = '<button type="button" class="lnk" data-act="backlist">&uarr; Back to the drug list</button><button type="button" class="lnk" data-act="alldrugs">All Section 49 drugs</button>';
      nx.parentNode.insertBefore(p, nx);
    }));
  }
  page.addEventListener('change', (e) => {
    const s = e.target.closest && e.target.closest('.jump select'); if (!s || s.value === '') return;
    const box = s.closest('.jump'), h = box._items[+s.value]; s.value = ''; jumpTo(h);
  });
  // print: only the chosen section or subsection, black and white, with the sources it cites
  function clearPrint() {
    document.body.classList.remove('prtmode', 'tsmode');
    $$('[data-prx],[data-prb]', page).forEach((x) => { x.removeAttribute('data-prx'); x.removeAttribute('data-prb'); });
    $$('.prhead,.prfoot', page).forEach((x) => x.remove());
    if (printState.title != null) { document.title = printState.title; printState.title = null; }
  }
  const printState = { title: null };
  function printPrep(i, subId, sheet) {
    clearPrint();
    const sec = secOf(i); if (!sec) return false;
    const c = CH[i], sx = subId ? (c.subs || []).find((x) => x.id === subId) : null;
    const name = sx ? ((sx.num ? sx.num + ' ' : '') + sx.t) : label(c).replace(/\s+/g, ' ');
    document.body.classList.add('prtmode'); if (sheet && sx) document.body.classList.add('tsmode');
    $$('section.chap', page).forEach((s) => { if (s !== sec) s.setAttribute('data-prx', ''); });
    $$('div.adv:not(.advopen)', sec).forEach((x) => x.setAttribute('data-prx', ''));   // DA: Advanced prints only when open
    let first = sec.firstChild;
    if (sx) {
      const h = document.getElementById(subId), hs = $$('h2, h3', sec), k = hs.indexOf(h), nx = hs[k + 1] || null;
      const r = document.createRange(); r.setStartBefore(h); if (nx) r.setEndBefore(nx); else r.setEndAfter(sec.lastChild);
      $$('*', sec).forEach((el) => { if (!r.intersectsNode(el)) el.setAttribute('data-prx', ''); });
      $$('div.adv:not(.advopen)', sec).forEach((x) => { x.setAttribute('data-prx', ''); $$('*', x).forEach((y) => y.setAttribute('data-prx', '')); });
      if (sheet) $$('p', sec).forEach((el) => { const par = el.parentNode; if (r.intersectsNode(el) && el.tagName === 'P' && /^(qx( qopen)?)?$/.test(el.className) && par && (par.tagName === 'SECTION' || (par.classList && par.classList.contains('keeptogether'))) && !el.querySelector('img,svg,table,figure')) el.setAttribute('data-prx', ''); });      // a topic sheet keeps headings, tables, boxes, and lists; the running prose stays in the section
      const cited = new Set($$('a[href^="#r-"]', sec).filter((a) => r.intersectsNode(a) && !a.closest('[data-prx]')).map((a) => a.getAttribute('href').slice(1)));
      $$('ol.secreflist', sec).forEach((ol) => {                        // keep only the sources this subsection cites, with their section numbers
        const lis = $$(':scope > li', ol); let any = false;
        lis.forEach((li, n) => { li.value = n + 1; if (cited.has(li.id)) { any = true; li.removeAttribute('data-prx'); } else li.setAttribute('data-prx', ''); });
        if (!any) return;
        for (let p = ol; p && p !== sec; p = p.parentElement) p.removeAttribute('data-prx');
        ol.removeAttribute('data-prx');
        const hd = ol.previousElementSibling && ol.previousElementSibling.classList.contains('secrefhead') ? ol.previousElementSibling : null; if (hd) hd.removeAttribute('data-prx');
      });
      first = h;
    }
    const when = new Date().toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' });
    const head = document.createElement('p'); head.className = 'prhead'; head.textContent = 'Bedside Ref' + (sheet && sx ? ' topic sheet' : '') + ': ' + name + ' (printed ' + when + ')';
    const foot = document.createElement('p'); foot.className = 'prfoot'; foot.textContent = (sheet && sx ? 'Topic sheet: the headings, tables, boxes, and lists of this subsection; the full text is in the section. ' : '') + 'For education. Check orders, your unit’s protocol and current drug labels before acting. ' + SHARE_URL;
    if (sx) first.before(head); else sec.insertBefore(head, first);
    sec.appendChild(foot);
    $$('#content div, #content p, #content ul, #content ol, #content section, #content aside, #content blockquote', sec).forEach((el) => {   // boxes lose their tint in black and white: give them a border
      if (el.hasAttribute('data-prx') || el.classList.contains('ui')) return;
      const bg = getComputedStyle(el).backgroundColor;
      if (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent' && bg !== 'rgb(255, 255, 255)' && !/^[a-z]*table/.test(getComputedStyle(el).display)) el.setAttribute('data-prb', '');
    });
    printState.title = document.title; document.title = 'Bedside Ref ' + name;
    return true;
  }
  function printPart(i, subId, sheet) {
    if (!printPrep(i, subId, sheet)) return;
    const done = () => { window.removeEventListener('afterprint', done); clearPrint(); };
    window.addEventListener('afterprint', done);
    requestAnimationFrame(() => requestAnimationFrame(() => { try { window.print(); } catch (e) { done(); } }));
  }
  // PR1: the print choice sheet. Full subsection is selected each time it opens; the choice is read when Print is pressed.
  let prEd = null;
  function prOpen(btn) {
    const ci = +btn.dataset.ci, sid = btn.dataset.sub || null, c = CH[ci]; if (!c) return;
    const x = (c.subs || []).find((s) => s.id === sid);
    prEd = { ci, sid, btn };
    $('#prWhere').textContent = x ? (x.num ? x.num + ' ' : '') + x.t : label(c).replace(/\s+/g, ' ');
    $('#prFull').checked = true; $('#prSheet').checked = false;
    $('#prPop').hidden = false; scrim.hidden = false;
    setTimeout(() => $('#prFull').focus(), 60);
  }
  function prClose() { const b = prEd && prEd.btn; prEd = null; closeAll(); if (b && document.contains(b)) b.focus({ preventScroll: true }); }
  function prGo() {
    if (!prEd) return;
    const o = prEd, sheet = $('#prSheet').checked;
    prEd = null; closeAll();
    printPart(o.ci, o.sid, sheet);
    if (o.btn && document.contains(o.btn)) o.btn.focus({ preventScroll: true });
  }
  $('#prGo').addEventListener('click', prGo);
  $('#prCancel').addEventListener('click', prClose);
  $('#prClose').addEventListener('click', prClose);
  $('#prPop').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); prClose(); } });
  window.__brPrintPrep = printPrep;          // used by tools/test_n1.py
  // recommend: the share sheet where the device has one, else copy the link
  function copyText(t) {
    const legacy = () => { try { const ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0'; document.body.appendChild(ta); ta.select(); const ok = document.execCommand('copy'); ta.remove(); return ok; } catch (e) { return false; } };
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(t).then(() => true, () => legacy());
    return Promise.resolve(legacy());
  }
  async function recommend() {
    if (navigator.share) {
      try { await navigator.share({ title: 'Bedside Ref', text: 'Bedside Ref: an ICU nurse’s bedside reference with citations, calculators, and self-checks. It works offline.', url: SHARE_URL }); return; }
      catch (e) { if (e && e.name === 'AbortError') return; }
    }
    const ok = await copyText(SHARE_URL);
    toast(ok ? 'Link copied: ' + SHARE_URL : 'Copy this link: ' + SHARE_URL);
  }

  // ---------- start ----------
  const firstRun = !store.get('bref.disclaimer', '') && !store.get(K_POS, null) && !store.get(K_TOUR, '');
  applySettings(); buildToc(); renderQuick(); syncPinned(); showDisclaimer();
  if (firstRun && !$('#discModal').hidden) $('#discOk').addEventListener('click', () => setTimeout(showTour, 300), { once: true });
  bkAfter();
  const newsNow = newsDue();          // worked out before the disclaimer is accepted, so a first visit shows nothing
  if (newsNow.length) {
    if ($('#discModal').hidden) setTimeout(() => showNews(newsNow), 400);
    else $('#discOk').addEventListener('click', () => setTimeout(() => showNews(newsNow), 300), { once: true });
  }
  if (!location.hash) {
    const pos = store.get(K_POS, null);
    if (pos && BYID[pos.ch] != null && (window.matchMedia('(display-mode: standalone)').matches || !!window.Capacitor)) {   // B5: the iPhone app too
      history.replaceState({}, '', chHash(BYID[pos.ch]));
      renderChapter(BYID[pos.ch]);
      requestAnimationFrame(() => requestAnimationFrame(() => { restoreRatio(BYID[pos.ch], pos.r || 0); onScroll(); }));
    } else route();
  } else route();
})();

/* B5 new look: body-system color and icon on Contents, search, Quick lookup, chapter banners and Home; Home Today rings.
   Reads the book's own chapter list; changes no data. Not in Low vision. */
(function () {
  const META = JSON.parse(document.getElementById('meta').textContent);
  const CH = META.chapters;
  const P = (d) => '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>';
  /* Chapter icons (all but the kidneys) are from Tabler Icons 3.59.0, https://github.com/tabler/tabler-icons
     MIT License. Copyright (c) 2020-2026 Pawe\u0142 Kuna
     Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation
     files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy,
     modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
     Software is furnished to do so, subject to the following conditions:
     The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
     THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
     WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
     COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
     ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE. */
  const ICON = {
    cardio: P('<path d="M19.5 13.572l-7.5 7.428l-2.896 -2.868m-6.117 -8.104a5 5 0 0 1 9.013 -3.022a5 5 0 1 1 7.5 6.572"/><path d="M3 13h2l2 3l2 -6l1 3h3"/>'),
    resp: P('<path d="M6.081 20c1.612 0 2.919 -1.335 2.919 -2.98v-9.763c0 -.694 -.552 -1.257 -1.232 -1.257c-.205 0 -.405 .052 -.584 .15l-.13 .083c-1.46 1.059 -2.432 2.647 -3.404 5.824c-.42 1.37 -.636 2.962 -.648 4.775c-.012 1.675 1.261 3.054 2.877 3.161l.203 .007"/><path d="M17.92 20c-1.613 0 -2.92 -1.335 -2.92 -2.98v-9.763c0 -.694 .552 -1.257 1.233 -1.257c.204 0 .405 .052 .584 .15l.13 .083c1.46 1.059 2.432 2.647 3.405 5.824c.42 1.37 .636 2.962 .648 4.775c.012 1.675 -1.261 3.054 -2.878 3.161l-.202 .007"/><path d="M9 12a3 3 0 0 0 3 -3a3 3 0 0 0 3 3"/><path d="M12 4v5"/>'),
    neuro: P('<path d="M15.5 13a3.5 3.5 0 0 0 -3.5 3.5v1a3.5 3.5 0 0 0 7 0v-1.8"/><path d="M8.5 13a3.5 3.5 0 0 1 3.5 3.5v1a3.5 3.5 0 0 1 -7 0v-1.8"/><path d="M17.5 16a3.5 3.5 0 0 0 0 -7h-.5"/><path d="M19 9.3v-2.8a3.5 3.5 0 0 0 -7 0"/><path d="M6.5 16a3.5 3.5 0 0 1 0 -7h.5"/><path d="M5 9.3v-2.8a3.5 3.5 0 0 1 7 0v10"/>'),
    renal: P('<path d="M7 5c-2.5 0-4 2.5-4 6.5s1.5 7.5 4.5 7.5c1.7 0 2.5-1.2 2.5-2.6c0-1.8-1.3-2.3-1.3-4.2s1.3-2.4 1.3-4.2c0-1.7-1.1-3-3-3z"/><path d="M17 5c2.5 0 4 2.5 4 6.5s-1.5 7.5-4.5 7.5c-1.7 0-2.5-1.2-2.5-2.6c0-1.8 1.3-2.3 1.3-4.2s-1.3-2.4-1.3-4.2c0-1.7 1.1-3 3-3z"/>'),
    blood: P('<path d="M7.502 19.423c2.602 2.105 6.395 2.105 8.996 0c2.602 -2.105 3.262 -5.708 1.566 -8.546l-4.89 -7.26c-.42 -.625 -1.287 -.803 -1.936 -.397a1.376 1.376 0 0 0 -.41 .397l-4.893 7.26c-1.695 2.838 -1.035 6.441 1.567 8.546"/>'),
    lab: P('<path d="M9 3l6 0"/><path d="M10 9l4 0"/><path d="M10 3v6l-4 11a.7 .7 0 0 0 .5 1h11a.7 .7 0 0 0 .5 -1l-4 -11v-6"/>'),
    infect: P('<path d="M7 12a5 5 0 1 0 10 0a5 5 0 1 0 -10 0"/><path d="M12 7v-4"/><path d="M11 3h2"/><path d="M15.536 8.464l2.828 -2.828"/><path d="M17.657 4.929l1.414 1.414"/><path d="M17 12h4"/><path d="M21 11v2"/><path d="M15.535 15.536l2.829 2.828"/><path d="M19.071 17.657l-1.414 1.414"/><path d="M12 17v4"/><path d="M13 21h-2"/><path d="M8.465 15.536l-2.829 2.828"/><path d="M6.343 19.071l-1.413 -1.414"/><path d="M7 12h-4"/><path d="M3 13v-2"/><path d="M8.464 8.464l-2.828 -2.828"/><path d="M4.929 6.343l1.414 -1.413"/>'),
    meds: P('<path d="M4.5 12.5l8 -8a4.94 4.94 0 0 1 7 7l-8 8a4.94 4.94 0 0 1 -7 -7"/><path d="M8.5 8.5l7 7"/>'),
    trauma: P('<path d="M14 12l0 .01"/><path d="M10 12l0 .01"/><path d="M12 10l0 .01"/><path d="M12 14l0 .01"/><path d="M4.5 12.5l8 -8a4.94 4.94 0 0 1 7 7l-8 8a4.94 4.94 0 0 1 -7 -7"/>'),
    burn: P('<path d="M12 10.941c2.333 -3.308 .167 -7.823 -1 -8.941c0 3.395 -2.235 5.299 -3.667 6.706c-1.43 1.408 -2.333 3.294 -2.333 5.588c0 3.704 3.134 6.706 7 6.706c3.866 0 7 -3.002 7 -6.706c0 -1.712 -1.232 -4.403 -2.333 -5.588c-2.084 3.353 -3.257 3.353 -4.667 2.235"/>'),
    ortho: P('<path d="M15 3a3 3 0 0 1 3 3a3 3 0 1 1 -2.12 5.122l-4.758 4.758a3 3 0 1 1 -5.117 2.297l0 -.177l-.176 0a3 3 0 1 1 2.298 -5.115l4.758 -4.758a3 3 0 0 1 2.12 -5.122l-.005 -.005"/>'),
    orient: P('<path d="M8 16l2 -6l6 -2l-2 6l-6 2"/><path d="M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0"/><path d="M12 3l0 2"/><path d="M12 19l0 2"/><path d="M3 12l2 0"/><path d="M19 12l2 0"/>'),
    rest: P('<path d="M12 3c.132 0 .263 0 .393 0a7.5 7.5 0 0 0 7.92 12.446a9 9 0 1 1 -8.313 -12.454l0 .008"/>'),
    shift: P('<path d="M9 5h-2a2 2 0 0 0 -2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2 -2v-12a2 2 0 0 0 -2 -2h-2"/><path d="M9 5a2 2 0 0 1 2 -2h2a2 2 0 0 1 2 2a2 2 0 0 1 -2 2h-2a2 2 0 0 1 -2 -2"/><path d="M9 12l.01 0"/><path d="M13 12l2 0"/><path d="M9 16l.01 0"/><path d="M13 16l2 0"/>'),
    assess: P('<path d="M6 4h-1a2 2 0 0 0 -2 2v3.5a5.5 5.5 0 0 0 11 0v-3.5a2 2 0 0 0 -2 -2h-1"/><path d="M8 15a6 6 0 1 0 12 0v-3"/><path d="M11 3v2"/><path d="M6 3v2"/><path d="M18 10a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>'),
    alert: P('<path d="M12 9v4"/><path d="M10.363 3.591l-8.106 13.534a1.914 1.914 0 0 0 1.636 2.871h16.214a1.914 1.914 0 0 0 1.636 -2.87l-8.106 -13.536a1.914 1.914 0 0 0 -3.274 0"/><path d="M12 16h.01"/>'),
    talk: P('<path d="M3 20l1.3 -3.9c-2.324 -3.437 -1.426 -7.872 2.1 -10.374c3.526 -2.501 8.59 -2.296 11.845 .48c3.255 2.777 3.695 7.266 1.029 10.501c-2.666 3.235 -7.615 4.215 -11.574 2.293l-4.7 1"/>'),
    people: P('<path d="M5 7a4 4 0 1 0 8 0a4 4 0 1 0 -8 0"/><path d="M3 21v-2a4 4 0 0 1 4 -4h4a4 4 0 0 1 4 4v2"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/><path d="M21 21v-2a4 4 0 0 0 -3 -3.85"/>'),
    lines: P('<path d="M17 3l4 4"/><path d="M19 5l-4.5 4.5"/><path d="M11.5 6.5l6 6"/><path d="M16.5 11.5l-6.5 6.5h-4v-4l6.5 -6.5"/><path d="M7.5 12.5l1.5 1.5"/><path d="M10.5 9.5l1.5 1.5"/><path d="M3 21l3 -3"/>'),
    handling: P('<path d="M5 9a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M22 17v-3h-20"/><path d="M2 8v9"/><path d="M12 14h10v-2a3 3 0 0 0 -3 -3h-7v5"/>'),
    ethics: P('<path d="M19.5 12.572l-7.5 7.428l-7.5 -7.428a5 5 0 1 1 7.5 -6.566a5 5 0 1 1 7.5 6.572"/><path d="M12 6l-3.293 3.293a1 1 0 0 0 0 1.414l.543 .543c.69 .69 1.81 .69 2.5 0l1 -1a3.182 3.182 0 0 1 4.5 0l2.25 2.25"/><path d="M12.5 15.5l2 2"/><path d="M15 13l2 2"/>'),
    law: P('<path d="M7 20l10 0"/><path d="M6 6l6 -1l6 1"/><path d="M12 3l0 17"/><path d="M9 12l-3 -6l-3 6a3 3 0 0 0 6 0"/><path d="M21 12l-3 -6l-3 6a3 3 0 0 0 6 0"/>'),
    exam: P('<path d="M22 9l-10 -4l-10 4l10 4l10 -4v6"/><path d="M6 10.6v5.4a6 3 0 0 0 12 0v-5.4"/>'),
    quick: P('<path d="M13 3l0 7l6 0l-8 11l0 -7l-6 0l8 -11"/>')
  };
  const NAME = { cardio: 'Heart and circulation', resp: 'Lungs and airway', neuro: 'Brain and nerves', renal: 'Kidney, gut, hormones', blood: 'Blood, fluids, laboratory', lab: 'Laboratory values', infect: 'Sepsis and infection', meds: 'Medicines and drips', trauma: 'Trauma, skin, bones', burn: 'Burns and skin', ortho: 'Bones and orthopedic devices', orient: 'Orientation and career', rest: 'Sleep and well-being', shift: 'Shift routines', assess: 'Patient assessment', alert: 'Warning signs and emergencies', talk: 'Communication', people: 'Patient populations', lines: 'Lines, tubes, drains', handling: 'Safe handling', ethics: 'Ethics and families', law: 'Law and accountability', exam: 'CCRN examination', quick: 'Quick reference' };
  const GEN = { orient: 1, rest: 1, shift: 1, assess: 1, alert: 1, talk: 1, people: 1, lines: 1, handling: 1, ethics: 1, law: 1, exam: 1, quick: 1 };   // not a body system: one neutral color
  const SYS = { s16: 'cardio', s17: 'cardio', s21: 'cardio', s22: 'cardio', s23: 'cardio', s24: 'cardio', s41: 'cardio', s25: 'resp', s43: 'resp', s26: 'neuro', s44: 'neuro', s27: 'renal', s45: 'renal', s28: 'blood', s42: 'blood', s34: 'lab', s20: 'infect', s18: 'meds', s19: 'meds', s30: 'meds', s46: 'meds', s32: 'meds', s33: 'meds', s29: 'trauma', s47: 'burn', s48: 'ortho', s1: 'orient', s2: 'orient', s3: 'orient', s6: 'orient', s40: 'orient', sYRS: 'orient', s4: 'rest', s5: 'rest', s7: 'shift', s8: 'shift', s12: 'shift', s13: 'shift', s14: 'shift', s9: 'assess', s10: 'alert', sEM: 'alert', s11: 'talk', s15: 'people', s31: 'lines', s49: 'handling', sEOL: 'ethics', sPRO: 'law', s36: 'exam', s37: 'exam', s38: 'exam', s39: 'exam', s35: 'quick' };
  const NUM = {}; CH.forEach((c, i) => { if (c.num) NUM[String(c.num)] = c.id; });
  const DRUGSYS = { 1: 'cardio', 2: 'cardio', 3: 'cardio', 4: 'neuro', 5: 'neuro', 6: 'blood', 7: 'meds', 8: 'meds' };
  const sysOfId = (id) => SYS[id] || null;
  const sysOfText = (t) => { const m = /^\s*(\d{1,2})(?:\.\d+)?\s/.exec(t || ''); return m && NUM[m[1]] ? sysOfId(NUM[m[1]]) : null; };
  const chip = (s) => '<span class="nlsys" data-sys="' + s + '" role="img" aria-label="' + NAME[s] + '">' + ICON[s] + '</span>';

  function decoToc() {
    document.querySelectorAll('#toclist .tocrow > a[data-go]').forEach((a) => {
      if (a.querySelector('.nlsys')) return; const s = sysOfId(a.dataset.go); if (s) a.insertAdjacentHTML('afterbegin', chip(s));
    });
  }
  function decoHome(home) {
    const hero = home.querySelector('.gostart.hero');
    if (hero && hero.dataset.act === 'resume' && !hero.querySelector('.nlsys')) {
      const b = hero.querySelector('b'); const s = b && sysOfText(b.textContent); if (s) b.insertAdjacentHTML('afterbegin', chip(s));
    }
    const tint = { lab: 'var(--sys-blood)', labs: 'var(--sys-blood)', inf: 'var(--sys-meds)', infusions: 'var(--sys-meds)' };
    home.querySelectorAll('.hometools .tile').forEach((t) => { const g = (t.dataset.go || '') + ' ' + (t.textContent || '');
      if (/Laboratory/.test(g)) t.style.setProperty('--nl-tile', tint.lab); else if (/Infusions/.test(g)) t.style.setProperty('--nl-tile', tint.inf); });
    if (!home.querySelector('.nl-today') && hero) {
      const ex = home.querySelector('.examcd');
      const days = ex && ex.querySelector('.exdays') ? parseInt(ex.querySelector('.exdays').textContent, 10) : null;
      const rd = ex && ex.querySelector('.exread b') ? +ex.querySelector('.exread b').textContent : 0;
      const rn = ex && ex.querySelector('.exread') ? +(/of (\d+)/.exec(ex.querySelector('.exread').textContent) || [0, 21])[1] : 21;
      const rv = [...home.querySelectorAll('.hometools .tile')].find((t) => /Review/.test(t.textContent));
      const due = rv ? +((/(\d+)\s+(?:due|to review|waiting)/i.exec(rv.textContent) || [0, 0])[1]) : 0;
      const ring = (frac, txt, color) => { const C = 2 * Math.PI * 21; return '<svg class="nl-ring" viewBox="0 0 52 52" aria-hidden="true"><circle class="tr" cx="26" cy="26" r="21"/><circle class="fg" cx="26" cy="26" r="21" style="stroke:' + color + ';stroke-dasharray:' + (C * Math.max(0.02, Math.min(1, frac))).toFixed(1) + ' ' + C.toFixed(1) + '"/>' + (typeof txt === 'string' && txt.charAt(0) === '<' ? txt : '<text x="26" y="27">' + txt + '</text>') + '</svg>'; };
      const CAL = '<g transform="translate(16 16) scale(.84)" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" class="ic"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/></g>';
      const OK = '<g transform="translate(16 16) scale(.84)" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" class="ic"><path d="M5 12.5l4.5 4.5L19 7.5"/></g>';
      const d = document.createElement('div'); d.className = 'nl-today ui';
      d.innerHTML = '<button type="button" data-go="exam">' + ring(rn ? rd / rn : 0, days != null ? days : CAL, 'var(--burg)') + '<span><b>' + (days != null ? days + ' days to CCRN' : 'CCRN date') + '</b><small>' + (days != null ? rd + ' of ' + rn + ' exam sections read' : 'Add it for a countdown') + '</small></span></button>' +
        '<button type="button" data-go="review">' + ring(due ? 1 : 0, due || OK, 'var(--gold)') + '<span><b>Review</b><small>' + (due ? due + ' question' + (due === 1 ? '' : 's') + ' due today' : 'All caught up') + '</small></span></button>';
      hero.after(d);
    }
  }
  function decoLookup(pg) {
    pg.querySelectorAll('ul.lkul').forEach((ul) => {
      let h = ul.previousElementSibling; while (h && !/\d{2}\.\d/.test(h.textContent)) h = h.previousElementSibling;
      const m = h && /49\.(\d)/.exec(h.textContent); const s = m ? DRUGSYS[m[1]] : null; if (!s) return;
      ul.querySelectorAll('li.lkc').forEach((li) => { li.dataset.sys = s; li.classList.add('nl-lk'); });
      if (h && !h.querySelector('.nlsys')) { h.classList.add('nl-hasys'); h.insertAdjacentHTML('afterbegin', chip(s)); }
    });
  }
  function decoSearch() {
    document.querySelectorAll('.rgrp, button.res').forEach((el) => {
      if (el.dataset.nl) return; el.dataset.nl = 1;
      const i = el.dataset.ch != null ? +el.dataset.ch : -1;
      const s = i >= 0 && CH[i] ? sysOfId(CH[i].id) : sysOfText(el.textContent);
      if (s && !GEN[s] && /^\s*\d/.test(el.textContent) && (el.classList.contains('rgrp') || el.textContent.length < 90)) { el.classList.add('nl-hasys'); el.insertAdjacentHTML('afterbegin', chip(s)); }
    });
  }
  function decoChapter(pg) {
    const sec = pg.querySelector('#content section.chap'); if (!sec) return;
    const c = CH[+sec.dataset.ci]; const s = c && sysOfId(c.id); if (!s) return;
    document.documentElement.style.setProperty('--nl-sys', 'var(--sys-' + s + ')');
    if (sec.dataset.nl) return; sec.dataset.nl = 1;
    const h = sec.querySelector('h1, h2'); if (!h) return;
    const tag = document.createElement('div'); tag.className = 'nl-chsys ui'; tag.dataset.sys = s; tag.innerHTML = chip(s) + '<span>' + NAME[s] + '</span>';
    h.before(tag);
    const BAN = { cardio: '#b02e42', resp: '#1d64a3', neuro: '#6b43a0', renal: '#0f766b', blood: '#a84a14', infect: '#357a30', meds: '#7d5a00', trauma: '#77492f', practice: '#234a63' };
    sec.style.setProperty('--nl-ban', BAN[s] || BAN[s === 'lab' ? 'blood' : (s === 'burn' || s === 'ortho') ? 'trauma' : 'practice']); sec.classList.add('nl-ban');
    document.documentElement.style.setProperty('--nl-sys', 'var(--sys-' + s + ')');
  }
  function run() {
    if (document.documentElement.dataset.theme === 'lowvision') { document.querySelectorAll('.nl-today,.nlsys,.nl-chsys').forEach((e) => e.remove()); document.documentElement.style.removeProperty('--nl-sys'); return; }
    const pg = document.getElementById('page');
    document.documentElement.style.removeProperty('--nl-sys');
    const home = pg.querySelector('.home'); if (home) decoHome(home);
    decoLookup(pg); decoChapter(pg); decoToc(); decoSearch();
  }
  const mo = new MutationObserver(() => { mo.disconnect(); try { run(); } finally { obs(); } });
  const obs = () => { mo.observe(document.body, { childList: true, subtree: true }); };
  run(); obs();
  try { new MutationObserver(() => { mo.disconnect(); try { document.querySelectorAll('.nl-today,.nlsys,.nl-chsys').forEach((e) => e.remove()); document.querySelectorAll('[data-nl]').forEach((e) => { delete e.dataset.nl; }); run(); } finally { obs(); } }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); } catch (e) {}
})();

/* B5: iPhone app only. (1) The status bar clock follows the bar color. (2) A second copy of saved data in the app's own
   storage, because iOS can clear web storage when the phone runs low on space; it is put back only if web storage was
   emptied. (3) The Haptics switch in Settings. Nothing leaves the phone. */
(function () {
  const C = window.Capacitor; if (!C || !C.Plugins) return;
  const P = C.Plugins, root = document.documentElement, BARS = 'light';
  const row = document.getElementById('hapRow'); if (row && !(/iPad/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1))) row.hidden = false;   // IP1: iPads have no haptics
  const isDark = () => { const t = root.getAttribute('data-theme'); return t === 'dark' || t === 'lowvision' || (!t && window.matchMedia('(prefers-color-scheme: dark)').matches); };
  const bar = () => { try { if (P.StatusBar) P.StatusBar.setStyle({ style: BARS === 'light' && !isDark() ? 'LIGHT' : 'DARK' }); } catch (e) {} };
  bar(); setTimeout(bar, 500); setTimeout(bar, 1500);
  try { new MutationObserver(bar).observe(root, { attributes: true, attributeFilter: ['data-theme'] }); } catch (e) {}
  try { window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', bar); } catch (e) {}
  document.addEventListener('visibilitychange', () => { if (!document.hidden) bar(); });
  const Pr = P.Preferences; if (!Pr) return;
  const KEY = 'bref.mirror';
  const snap = () => { const o = {}; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf('bref.') === 0) o[k] = localStorage.getItem(k); } } catch (e) {} return o; };
  let last = '';
  const save = () => { try { const o = snap(); if (!o['bref.disclaimer']) return; const s = JSON.stringify(o); if (s !== last && s.length < 4e6) { last = s; Pr.set({ key: KEY, value: s }).catch(() => {}); } } catch (e) {} };
  let restoring = false;
  try {
    if (!localStorage.getItem('bref.disclaimer') && !sessionStorage.getItem('bref.restored')) {
      restoring = true;
      Pr.get({ key: KEY }).then((r) => {
        let o = null; try { o = r && r.value ? JSON.parse(r.value) : null; } catch (e) {}
        if (o && o['bref.disclaimer']) {
          Object.keys(o).forEach((k) => { if (k.indexOf('bref.') === 0 && typeof o[k] === 'string') { try { localStorage.setItem(k, o[k]); } catch (e) {} } });
          sessionStorage.setItem('bref.restored', '1'); location.reload(); return;
        }
        restoring = false;
      }).catch(() => { restoring = false; });
    }
  } catch (e) { restoring = false; }
  const tick = () => { if (!restoring) save(); };
  setInterval(tick, 20000);
  document.addEventListener('visibilitychange', () => { if (document.hidden) tick(); });
  window.addEventListener('pagehide', tick);
  setTimeout(tick, 3000);
})();

/* Build 9 (RB1): reading toolbar, round top buttons, ••• menu and Find in page (phones) */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const SV = (p, w) => '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2.1) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + p + '</svg>';
  const I = {
    back: SV('<polyline points="15 4.5 7.5 12 15 19.5"/>', 2.3),
    list: SV('<circle cx="4.6" cy="6.5" r=".9" fill="currentColor"/><circle cx="4.6" cy="12" r=".9" fill="currentColor"/><circle cx="4.6" cy="17.5" r=".9" fill="currentColor"/><line x1="9" y1="6.5" x2="20" y2="6.5"/><line x1="9" y1="12" x2="20" y2="12"/><line x1="9" y1="17.5" x2="20" y2="17.5"/>'),
    find: SV('<path d="M11 21H6.5A1.5 1.5 0 0 1 5 19.5v-15A1.5 1.5 0 0 1 6.5 3H13l5 5v2.5"/><path d="M13 3v5h5"/><line x1="8.5" y1="12" x2="11.5" y2="12"/><line x1="8.5" y1="15.5" x2="10.5" y2="15.5"/><circle cx="16" cy="16" r="3.2"/><line x1="18.4" y1="18.4" x2="20.8" y2="20.8"/>'),
    mark: SV('<path d="M6 4.5A1.5 1.5 0 0 1 7.5 3h9A1.5 1.5 0 0 1 18 4.5V21l-6-4-6 4Z"/>'),
    tt: SV('<path d="M3 5.5h11"/><path d="M8.5 5.5V19"/><path d="M14 10h6.5"/><path d="M17 7.2V17a2 2 0 0 0 2 2h1.5"/><line x1="3" y1="21.5" x2="21" y2="21.5" stroke-width="1.6"/>'),
    more: SV('<circle cx="5.5" cy="12" r="1.7" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.7" fill="currentColor" stroke="none"/><circle cx="18.5" cy="12" r="1.7" fill="currentColor" stroke="none"/>'),
    out: SV('<line x1="4" y1="6.5" x2="20" y2="6.5"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17.5" x2="13.5" y2="17.5"/>'),
    aa: SV('<path d="M2 18.5L5.4 9.8l3.4 8.7"/><line x1="3.2" y1="15.4" x2="7.6" y2="15.4"/><path d="M11.6 18.5L16.6 4.5l5 14"/><line x1="13.1" y1="14.2" x2="20.1" y2="14.2"/>'),
    star: SV('<path d="M12 2.8l2.53 6.12 6.6.51-5.04 4.3 1.55 6.44L12 16.7l-5.64 3.47 1.55-6.44-5.04-4.3 6.6-.51Z"/>', 2),
    print: SV('<path d="M7 9V3.5h10V9"/><rect x="3.5" y="9" width="17" height="8" rx="2"/><rect x="7" y="14" width="10" height="6.5" rx="1"/>'),
    check: SV('<circle cx="12" cy="12" r="9"/><polyline points="8 12.3 10.8 15 16 9.5"/>'),
    sliders: SV('<line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="17" x2="20" y2="17"/><circle cx="9" cy="7" r="2.4" fill="var(--card, var(--paper))"/><circle cx="15" cy="17" r="2.4" fill="var(--card, var(--paper))"/>'),
    home: SV('<path d="M4 10.5L12 3.5l8 7V19a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2Z"/>'),
  };
  const bar = $('#bar');
  const back = document.createElement('button'); back.className = 'ib rbround'; back.id = 'rbBack'; back.type = 'button'; back.setAttribute('aria-label', 'Back'); back.innerHTML = I.back;
  bar.insertBefore(back, $('#menuBtn'));
  $('#searchBtn').classList.add('rbround');
  const pill = document.createElement('nav'); pill.id = 'rbPill'; pill.setAttribute('aria-label', 'Reading toolbar');
  pill.innerHTML = '<button type="button" id="rbToc" data-rb="toc" aria-label="Contents" aria-controls="drawer" aria-expanded="false">' + I.list + '</button>' +
    '<button type="button" id="rbFindBtn" data-rb="find" aria-label="Find in page">' + I.find + '</button>' +
    '<button type="button" id="rbNotes" data-rb="notes" aria-label="Highlights and notes">' + I.mark + '</button>' +
    '<button type="button" id="rbTs" data-rb="ts" aria-label="Text size">' + I.aa + '</button>' +
    '<button type="button" id="rbMoreBtn" data-rb="more" aria-label="More" aria-haspopup="menu" aria-controls="rbMore" aria-expanded="false">' + I.more + '</button>';
  document.body.appendChild(pill);
  { const mb = $('#menuBtn'), tb = pill.querySelector('#rbToc'), sync = () => tb.setAttribute('aria-expanded', mb.getAttribute('aria-expanded') === 'true' ? 'true' : 'false');
    new MutationObserver(sync).observe(mb, { attributes: true, attributeFilter: ['aria-expanded'] }); sync(); }
  const more = document.createElement('div'); more.id = 'rbMore'; more.setAttribute('role', 'menu'); more.hidden = true;
  const scr = document.createElement('div'); scr.id = 'rbScrim'; scr.hidden = true;
  document.body.appendChild(scr);
  { const w = document.createElement('nav'); w.setAttribute('aria-label', 'More reading actions'); w.appendChild(more); document.body.appendChild(w); }   // the menu sits in a landmark
  const NAMED = /^(terms|about|faq|tools|lookup|review|quiz|exam|scenarios|news|unit|mock)$/;
  let depth = 0;
  function sync() {
    const h = decodeURIComponent(location.hash.replace(/^#\/?/, ''));
    document.documentElement.classList.toggle('rb1', !!h && !NAMED.test(h));
  }
  window.addEventListener('hashchange', () => { depth++; sync(); closeMore(); });
  sync();
  const cur = () => { const s = document.querySelector('#page section.chap'); return s; };
  function closeMore() { more.hidden = true; scr.hidden = true; $('[data-rb="more"]').setAttribute('aria-expanded', 'false'); }
  function openMore(kb) {
    const s = cur(), pin = s && s.querySelector('.pinsec'), pinned = pin && pin.getAttribute('aria-pressed') === 'true';
    const rd = s && s.querySelector('.rdbtn'), read = rd && rd.getAttribute('aria-pressed') === 'true';
    more.innerHTML = '<button type="button" role="menuitem" data-m="out">' + I.out + '<span>On this page</span></button>' +
      '<button type="button" role="menuitem" data-m="set">' + I.sliders + '<span>Reading settings</span></button>' +
      '<button type="button" role="menuitem" data-m="pin">' + I.star + '<span>' + (pinned ? 'Unpin from Home' : 'Pin to Home') + '</span></button>' +
      '<button type="button" role="menuitem" data-m="read">' + I.check + '<span>' + (read ? 'Marked as read' : 'Mark as read') + '</span></button>' +
      '<button type="button" role="menuitem" data-m="print">' + I.print + '<span>Print this section</span></button>' +
      '<button type="button" role="menuitem" data-m="home">' + I.home + '<span>Home</span></button>';
    more.hidden = false; scr.hidden = false; $('[data-rb="more"]').setAttribute('aria-expanded', 'true');
    if (kb) setTimeout(() => more.querySelector('button').focus(), 30);
  }
  scr.addEventListener('click', closeMore);
  back.addEventListener('click', () => { if (depth > 0) history.back(); else location.hash = ''; });
  pill.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return; const a = b.dataset.rb;
    if (a === 'more') return more.hidden ? openMore(e.detail === 0) : closeMore();
    closeMore();
    if (a === 'toc') $('#menuBtn').click();
    else if (a === 'find') openFind();
    else if (a === 'notes') $('#notesBtn').click();
    else if (a === 'ts') $('#tsOpen').click();
  });
  more.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return; const m = b.dataset.m, s = cur(); closeMore();
    if (more.contains(document.activeElement) || document.activeElement === document.body) { try { $('#rbMoreBtn').focus({ preventScroll: true }); } catch (x) {} }
    const hit = (sel) => { const x = s && s.querySelector(sel); if (x) x.click(); };
    if (m === 'out') hit('.outbtn'); else if (m === 'set') $('#setBtn').click(); else if (m === 'pin') hit('.pinsec');
    else if (m === 'read') hit('.rdbtn'); else if (m === 'print') hit('.prbtn'); else if (m === 'home') location.hash = '';
  });

  // ---- Find in page: a bar docked at the bottom (above the keyboard), matches highlighted in this section, up and down to step ----
  const fb = document.createElement('div'); fb.id = 'rbFind'; fb.hidden = true; fb.setAttribute('role', 'search');
  fb.innerHTML = '<button type="button" id="rbFindDone">Done</button>' +
    '<label class="rbfq">' + SV('<circle cx="11" cy="11" r="7"/><line x1="16" y1="16" x2="20.5" y2="20.5"/>', 2.2) +
    '<input id="rbFindIn" type="search" enterkeyhint="search" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="Find in this section" aria-label="Find in this section"></label>' +
    '<output id="rbFindN" aria-live="polite"></output>' +
    '<button type="button" id="rbFindUp" aria-label="Previous match">' + SV('<polyline points="5.5 15 12 8.5 18.5 15"/>', 2.3) + '</button>' +
    '<button type="button" id="rbFindDn" aria-label="Next match">' + SV('<polyline points="5.5 9 12 15.5 18.5 9"/>', 2.3) + '</button>';
  document.body.appendChild(fb);
  const fIn = $('#rbFindIn', fb), fN = $('#rbFindN', fb);
  const HL = window.CSS && CSS.highlights && window.Highlight;
  let hits = [], hi = -1, fT = 0;
  function scopeEl() { return document.querySelector('#page section.chap') || document.querySelector('#page'); }
  function clearHL() { if (HL) { CSS.highlights.delete('rbfind'); CSS.highlights.delete('rbfindcur'); } }
  function runFind() {
    clearHL(); hits = []; hi = -1;
    const q = fIn.value.trim().toLowerCase();
    if (q.length < 1) { fN.textContent = ''; syncFindBtns(); return; }
    const root = scopeEl(); if (!root) return;
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: (n) => {
      const p = n.parentElement; if (!p || p.closest('.ui, script, style, button, [hidden]')) return NodeFilter.FILTER_REJECT;
      return n.nodeValue.toLowerCase().indexOf(q) >= 0 ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP; } });
    let n; while ((n = tw.nextNode())) { const s = n.nodeValue.toLowerCase(); let k = s.indexOf(q);
      while (k >= 0) { const r = document.createRange(); r.setStart(n, k); r.setEnd(n, k + q.length); hits.push(r); k = s.indexOf(q, k + q.length); } }
    if (HL && hits.length) CSS.highlights.set('rbfind', new Highlight(...hits));
    // start at the first match at or below the top of the screen
    const top = 70; hi = hits.findIndex((r) => r.getBoundingClientRect().top >= top); if (hi < 0) hi = hits.length ? 0 : -1;
    showCur();
  }
  function showCur() {
    fN.textContent = hits.length ? (hi + 1) + ' of ' + hits.length : (fIn.value.trim() ? 'No matches' : '');
    syncFindBtns();
    if (hi < 0) return;
    const r = hits[hi]; if (HL) CSS.highlights.set('rbfindcur', new Highlight(r));
    const b = r.getBoundingClientRect(), barH = fb.getBoundingClientRect().height || 70;
    const viewTop = 70, viewBot = (window.visualViewport ? window.visualViewport.height : window.innerHeight) - barH - 20;
    if (b.top < viewTop || b.bottom > viewBot) window.scrollBy({ top: b.top - (viewTop + (viewBot - viewTop) * 0.35), behavior: 'auto' });
  }
  function syncFindBtns() { $('#rbFindUp', fb).disabled = $('#rbFindDn', fb).disabled = hits.length < 2; }
  function step(d) { if (!hits.length) return; hi = (hi + d + hits.length) % hits.length; showCur(); }
  function openFind() { closeAll2(); fb.hidden = false; document.documentElement.classList.add('rbfinding'); fIn.value = ''; runFind(); setTimeout(() => fIn.focus(), 30); placeFind(); }
  function closeFind() { const had = fb.contains(document.activeElement); fb.hidden = true; document.documentElement.classList.remove('rbfinding'); clearHL(); hits = []; fIn.blur();
    if (had && document.documentElement.classList.contains('rb1')) { try { $('#rbFindBtn').focus({ preventScroll: true }); } catch (x) {} } }
  function closeAll2() { const s = document.getElementById('scrim'); if (s && !s.hidden) s.click(); }
  function placeFind() { const vv = window.visualViewport; if (!vv) return; fb.style.bottom = Math.max(0, window.innerHeight - vv.height - vv.offsetTop) + 'px'; }
  if (window.visualViewport) { visualViewport.addEventListener('resize', placeFind); visualViewport.addEventListener('scroll', placeFind); }
  fIn.addEventListener('input', () => { clearTimeout(fT); fT = setTimeout(runFind, 150); });
  fIn.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); step(e.shiftKey ? -1 : 1); } else if (e.key === 'Escape') closeFind(); });
  $('#rbFindUp', fb).addEventListener('click', () => step(-1));
  $('#rbFindDn', fb).addEventListener('click', () => step(1));
  $('#rbFindDone', fb).addEventListener('click', closeFind);
  window.addEventListener('hashchange', closeFind);
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !more.hidden) { const k = more.contains(document.activeElement); closeMore(); if (k) $('#rbMoreBtn').focus(); } });
})();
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
