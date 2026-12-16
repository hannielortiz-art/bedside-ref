# HTML pieces for TS1 (used by apply_ts1.py)
OLD_ROW = '<div class="setrow"><span>Text size</span><span class="stepper"><button id="fsDown" aria-label="A&minus; smaller text">A&minus;</button><output id="fsOut">100%</output><button id="fsUp" aria-label="A+ larger text">A+</button></span></div>'
NEW_ROW = ('<div class="setrow tsrow"><span id="tsLbl">Text size</span><button type="button" class="tsopen" id="tsOpen" aria-haspopup="dialog" aria-labelledby="tsLbl fsOut">'
           '<output id="fsOut">100%</output><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="9 5.5 15.5 12 9 18.5"/></svg></button></div>')
AA = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 18.5L5.4 9.8l3.4 8.7"/><line x1="3.2" y1="15.4" x2="7.6" y2="15.4"/><path d="M11.6 18.5L16.6 4.5l5 14"/><line x1="13.1" y1="14.2" x2="20.1" y2="14.2"/></svg>')
SHEET = ('\n<section id="tsSheet" class="panel sheet" hidden role="dialog" aria-modal="true" aria-labelledby="tsTitle">\n'
  '  <div class="grab"></div>\n'
  '  <h2 class="sh"><span id="tsTitle">Text size</span> <button class="x" id="tsClose" aria-label="Close">&times;</button></h2>\n'
  '  <div class="tsico">' + AA + '</div>\n'
  '  <p class="tsnote">Drag to change the text in the book and on every screen. Your iPhone&rsquo;s text size setting also counts.</p>\n'
  '  <p class="tslab" aria-hidden="true">Preview</p>\n'
  '  <div class="tsprev" id="tsPrev" aria-hidden="true"></div>\n'
  '  <div class="tsctl">\n'
  '    <div class="tsval"><output id="tsOut" aria-hidden="true">100%</output><small id="tsStd" aria-hidden="true">Standard</small><button type="button" id="tsReset">Reset</button></div>\n'
  '    <div class="tsbar"><button type="button" class="tsa tss" id="tsSmall" aria-label="Smaller text">A</button>'
  '<div class="tsrw"><input type="range" id="tsRange" min="70" max="200" step="5" value="100" aria-label="Text size"></div>'
  '<button type="button" class="tsa tsl" id="tsBig" aria-label="Larger text">A</button></div>\n'
  '  </div>\n'
  '</section>')
