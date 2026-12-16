# app.js edits for TS1 (old, new) pairs, each old must occur once
OLD_STEP = ("  $('#fsDown').addEventListener('click', () => { settings.fs = Math.max(70, settings.fs - 10); applySettings(); });\n"
            "  $('#fsUp').addEventListener('click', () => { settings.fs = Math.min(200, settings.fs + 10); applySettings(); });\n")
NEW_STEP = r"""  // TS1: Text size sheet: a slider (70 to 200 percent, steps of 5) with a live preview of the text you were reading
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
"""
OLD_CLOSE = "scrim.hidden = true; $('#settings').hidden = true;"
NEW_CLOSE = "scrim.hidden = true; $('#settings').hidden = true; $('#tsSheet').hidden = true;"
OLD_BBAR = "const on = open('#settings') ? 'settings'"
NEW_BBAR = "const on = (open('#settings') || open('#tsSheet')) ? 'settings'"
PAIRS = [(OLD_STEP, NEW_STEP), (OLD_CLOSE, NEW_CLOSE), (OLD_BBAR, NEW_BBAR)]
