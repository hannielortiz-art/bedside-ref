# SH1 HTML and app.js edits
CLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><polyline points="3 3.5 3.5 7.5 7.5 7"/><polyline points="12 7.5 12 12 15 14"/></svg>'
XS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>'
OLD_BAR = '<button class="txt" id="searchClose">Close</button></div>'
NEW_BAR = ('<button class="hxbtn" id="hxBtn" type="button" aria-label="Search history" aria-expanded="false" aria-controls="hxPanel">' + CLOCK + '</button></div>')
BACK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="15 4.5 7.5 12 15 19.5"/></svg>'
OLD_BAR0 = '<div class="fullbar"><div class="qbox">'
NEW_BAR0 = '<div class="fullbar"><button class="hxback" id="searchClose" type="button" aria-label="Close search">' + BACK + '</button><div class="qbox">'
OLD_BODY = '<div class="fullbody"><div class="inner" id="results"><p class="empty">Type at least 2 letters. Searches the whole book and your notes.</p></div></div>\n</section>'
NEW_BODY = ('<div class="fullbody"><div class="inner" id="results"><p class="empty">Type at least 2 letters. Searches the whole book and your notes.</p></div></div>\n'
  '  <div class="hxscrim" id="hxScrim" hidden></div>\n'
  '  <aside class="hxpanel" id="hxPanel" aria-labelledby="hxH" hidden>\n'
  '    <div class="hxhead"><h2 id="hxH">Search history</h2><button class="x" id="hxClose" type="button" aria-label="Close search history">&times;</button></div>\n'
  '    <div class="hxlist" id="hxList"></div>\n'
  '    <div class="hxfoot"><label class="hxkeep"><span>Keep search history<small>Saved on this device only</small></span><input type="checkbox" role="switch" id="hxKeep" checked></label>'
  '<button type="button" id="hxClear">Clear search history</button></div>\n'
  '  </aside>\n</section>')
OLD_PH = 'placeholder="Search the book and your notes"'
NEW_PH = 'placeholder="Search the book"'
JS_PAIRS = [
 ("const K_RS = 'bref.searches', RS_MAX = 8;",
  "const K_RS = 'bref.searches', RS_MAX = 40, RS_CHIPS = 8, K_RST = 'bref.searchtimes', K_RSK = 'bref.searchkeep';   // SH1: up to 40 past searches, with the time of each"),
 ("  let RS = store.get(K_RS, []); if (!Array.isArray(RS)) RS = [];\n",
  "  let RS = store.get(K_RS, []); if (!Array.isArray(RS)) RS = [];\n  let RST = store.get(K_RST, {}); if (!RST || typeof RST !== 'object') RST = {};\n  let rsKeep = store.get(K_RSK, true) !== false;\n"),
 ("    s = s.trim(); if (!s) return;\n    RS = [s].concat(RS.filter((x) => x.toLowerCase() !== s.toLowerCase())).slice(0, RS_MAX);\n    store.set(K_RS, RS);\n",
  "    s = s.trim(); if (!s || !rsKeep) return;\n    RS = [s].concat(RS.filter((x) => x.toLowerCase() !== s.toLowerCase())).slice(0, RS_MAX);\n    RST[s.toLowerCase()] = Date.now(); rsSave();\n"),
 ("RS.map((s) => '<button class=\"chip\"", "RS.slice(0, RS_CHIPS).map((s) => '<button class=\"chip\""),
 ("    if (e.target.closest('.rsclr')) { rsUndo = RS; RS = []; store.set(K_RS, RS); runSearch(); return; }\n    if (e.target.closest('.rsundo')) { RS = rsUndo || []; rsUndo = null; store.set(K_RS, RS); runSearch(); return; }\n",
  "    if (e.target.closest('.rsclr')) { rsUndo = RS; RS = []; rsSave(); runSearch(); return; }\n    if (e.target.closest('.rsundo')) { RS = rsUndo || []; rsUndo = null; rsSave(); runSearch(); return; }\n"),
 ("  function openSearch() {\n    closeAll(); $('#search').hidden = false; document.body.style.overflow = 'hidden';\n",
  "  function openSearch() {\n    closeAll(); hxClose(true); $('#search').hidden = false; document.body.style.overflow = 'hidden';\n"),
]
# new functions go right after saveRecent's closing (anchor: the snippet function)
ANCHOR = "  function snippet(text, s, e, marks) {"
NEW_FUNCS = r"""  // SH1: Search history panel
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
  const HX_CLOCK = '__CLOCK__', HX_X = '__XS__';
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
"""
NEW_FUNCS = NEW_FUNCS.replace('__CLOCK__', CLOCK.replace("'", "\\'")).replace('__XS__', XS)
