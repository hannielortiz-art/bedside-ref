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
