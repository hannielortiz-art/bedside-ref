
/* B5 new look: body-system color and icon on Contents, search, Quick lookup, chapter banners and Home; Home Today rings.
   Reads the book's own chapter list; changes no data. Not in Low vision. */
(function () {
  const META = JSON.parse(document.getElementById('meta').textContent);
  const CH = META.chapters;
  const P = (d) => '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>';
  const ICON = {
    cardio: P('<path d="M12 20s-7.5-4.6-7.5-10.2A4.2 4.2 0 0 1 12 7.3a4.2 4.2 0 0 1 7.5 2.5C19.5 15.4 12 20 12 20Z"/><path d="M6.5 12.5h3l1.2-2 1.8 4 1.3-2h3.7"/>'),
    resp: P('<path d="M12 4v7.5M12 11.5c-1.2 0-2.5.8-2.5 2.5M12 11.5c1.2 0 2.5.8 2.5 2.5"/><path d="M8.6 7.2C6.2 7.6 4.3 11.6 4.3 15.8c0 2.3 1.2 3.4 2.8 3.4 1.9 0 2.4-1.3 2.4-3V9.4c0-1.3-.3-2.3-.9-2.2ZM15.4 7.2c2.4.4 4.3 4.4 4.3 8.6 0 2.3-1.2 3.4-2.8 3.4-1.9 0-2.4-1.3-2.4-3V9.4c0-1.3.3-2.3.9-2.2Z"/>'),
    neuro: P('<path d="M12 5.2A3 3 0 0 0 6.4 6.6 3 3 0 0 0 4.6 11.6a3 3 0 0 0 1.6 4.6A3 3 0 0 0 12 18.6ZM12 5.2a3 3 0 0 1 5.6 1.4 3 3 0 0 1 1.8 5 3 3 0 0 1-1.6 4.6A3 3 0 0 1 12 18.6"/><path d="M12 5.2v13.4"/>'),
    renal: P('<path d="M9.2 4.5C6 4.5 4.3 7.6 4.3 11.6s1.9 7.9 4.9 7.9c2.2 0 2.9-1.6 2.9-3.3 0-1.6-1.6-2.3-1.6-4.1s1.6-2.4 1.6-4.1c0-1.9-1.1-3.5-2.9-3.5Z"/><path d="M14.5 9.5h2.2M14.5 13h3.6M14.5 16.5h2.2"/>'),
    blood: P('<path d="M12 3.5s6 6.6 6 11.1a6 6 0 0 1-12 0C6 10.1 12 3.5 12 3.5Z"/><path d="M9.3 15a2.8 2.8 0 0 0 2.4 2.6"/>'),
    infect: P('<path d="M12 3.5 19 6.3v5.1c0 4.3-2.9 7.6-7 9.1-4.1-1.5-7-4.8-7-9.1V6.3Z"/><path d="M12 9v5.5M9.3 11.8h5.4"/>'),
    meds: P('<path d="M10.4 4.3a4.6 4.6 0 0 1 6.5 6.5l-6.1 6.1a4.6 4.6 0 0 1-6.5-6.5Z"/><path d="M7.4 7.4l6.5 6.5"/>'),
    trauma: P('<path d="M5 14.6 14.6 5a2.9 2.9 0 0 1 4.1 4.1L9.1 18.7A2.9 2.9 0 0 1 5 14.6Z"/><path d="M10.6 10.6h.01M13.4 13.4h.01M10.6 13.4h.01M13.4 10.6h.01"/>'),
    practice: P('<circle cx="12" cy="7.8" r="3.4"/><path d="M5.2 20c0-3.8 3-6.2 6.8-6.2s6.8 2.4 6.8 6.2"/>')
  };
  const NAME = { cardio: 'Heart and circulation', resp: 'Lungs and airway', neuro: 'Brain and nerves', renal: 'Kidney, gut, hormones', blood: 'Blood, fluids, laboratory',
    infect: 'Sepsis and infection', meds: 'Medicines and drips', trauma: 'Trauma, skin, bones', practice: 'Nursing practice' };
  const SYS = { s16: 'cardio', s17: 'cardio', s21: 'cardio', s22: 'cardio', s23: 'cardio', s24: 'cardio', s41: 'cardio',
    s25: 'resp', s43: 'resp', s26: 'neuro', s44: 'neuro', s27: 'renal', s45: 'renal', s28: 'blood', s42: 'blood', s34: 'blood',
    s20: 'infect', s18: 'meds', s19: 'meds', s30: 'meds', s46: 'meds', s32: 'meds', s33: 'meds', s29: 'trauma', s47: 'trauma', s48: 'trauma' };
  ['s1','s2','s3','s4','s5','s6','s7','s8','s9','s10','s11','s12','s13','s14','s15','s31','s40','s49','sEOL','sPRO','sYRS','s36','s37','s38','s39','s35','sEM'].forEach((k) => { SYS[k] = 'practice'; });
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
      if (s && s !== 'practice' && /^\s*\d/.test(el.textContent) && (el.classList.contains('rgrp') || el.textContent.length < 90)) { el.classList.add('nl-hasys'); el.insertAdjacentHTML('afterbegin', chip(s)); }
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
    sec.style.setProperty('--nl-ban', BAN[s]); sec.classList.add('nl-ban');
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
  const P = C.Plugins, root = document.documentElement, BARS = '%%BARS%%';
  const row = document.getElementById('hapRow'); if (row) row.hidden = false;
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
