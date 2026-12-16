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
  window.rbFindDemo = (q) => { openFind(); fIn.value = q; runFind(); step(1); };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !more.hidden) { const k = more.contains(document.activeElement); closeMore(); if (k) $('#rbMoreBtn').focus(); } });
})();
