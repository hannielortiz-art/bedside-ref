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
