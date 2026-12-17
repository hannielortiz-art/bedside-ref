#!/usr/bin/env python3
"""QG1: check the Quick Guide content against the built page and write the app.js block.
usage: qg_gen.py DATA.py BUILT_INDEX.html OUT_qg_block.js
Checks, for every row: the subsection exists; each citation number is cited in that subsection (its anchor is taken
from there); the phrase is found in a paragraph, list item, table cell or box of that subsection."""
import sys, os, re, json, html as H, importlib.util
data_p, idx_p, out_p = sys.argv[1:4]
spec = importlib.util.spec_from_file_location('qgdata', data_p); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
s = open(idx_p, encoding='utf-8').read()
norm = lambda x: ' '.join(H.unescape(re.sub(r'<[^>]+>', '', x)).split())
CHEV = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>'
ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 6h11"/><path d="M9 12h11"/><path d="M9 18h11"/><path d="M3.5 6l1.2 1.2L7 4.8"/><path d="M3.5 12l1.2 1.2L7 10.8"/><path d="M3.5 18l1.2 1.2L7 16.8"/></svg>')
out, errs, nrows = {}, [], 0
for sid, g in D.QG.items():
    a = s.find('<h3 id="%s"' % sid)
    if a < 0: errs.append('%s: no subsection' % sid); continue
    b = min(x for x in (s.find('<h3', a + 5), s.find('<h2', a + 5), s.find('</template>', a)) if x > 0)
    body = s[a:b]
    cites = {}
    for m in re.finditer(r'<a href="#(r-[^"]+)">(\d+)</a>', body):
        cites.setdefault(int(m.group(2)), set()).add(m.group(1))
    blocks = [norm(m.group(0)) for m in re.finditer(r'<(p|li|td|th)\b[^>]*>.*?</\1>|<div class="box[^"]*">.*?</div>', body, re.S)]
    rows = []
    for key, _ in D.GROUPS:
        for k, (txt, nums, phrase) in enumerate(g.get(key, [])):
            nrows += 1
            refs = []
            for n in nums:
                c = cites.get(n)
                if not c: errs.append('%s %s%d: [%d] not cited in this subsection' % (sid, key, k, n)); continue
                if len(c) > 1: errs.append('%s %s%d: [%d] has 2 anchors %s' % (sid, key, k, n, c)); continue
                refs.append('<a href="#%s">%d</a>' % (next(iter(c)), n))
            if nums != sorted(nums): errs.append('%s %s%d: cites not in order' % (sid, key, k))
            if not any(phrase in x for x in blocks): errs.append('%s %s%d: phrase not found: %s' % (sid, key, k, phrase))
            if '—' in txt or '–' in txt: errs.append('%s %s%d: dash' % (sid, key, k))
            rows.append([key, txt + '<sup class="cite">' + ','.join(refs) + '</sup>', phrase])
    out[sid] = rows
if errs:
    print('\n'.join(errs)); sys.exit(1)
groups = json.dumps(dict(D.GROUPS), ensure_ascii=False)
data = json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
js = r'''  // ---------- QG1 Quick Guide: key points under a subsection, each with its source numbers and an arrow to the paragraph ----------
  // Added as .ui, so the book text, search, and every highlight offset are unchanged. Checks: bref.qg, cleared after 12 hours.
  const QG = %s;
  const QG_G = %s, K_QG = 'bref.qg', QG_TTL = 12 * 3600 * 1000;
  const QG_ICO = '%s', QG_CHEV = '%s';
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
''' % (data, groups, ICON, CHEV)
open(out_p, 'w', encoding='utf-8').write(js)
print('ok: %d subsections, %d rows' % (len(out), nrows))
