# Build N3 checks: first-run tour (My level description, unit fields), My unit (type, Home label, tags beside Institutional
# variation), flashcards from any passage (selection bar and highlight editor, Review ladder, stats untouched, backup).
# Run in the cloud after cloud_build.py build: python3 test_n3.py   (about 4 minutes; axe-core from /root/axe like test_g4)
import os, re, io, json, subprocess
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
APP = '/root/fg/app'; URL = 'file://' + APP + '/index.html'
AXEJS = '/root/axe/node_modules/axe-core/axe.min.js'
if not os.path.exists(AXEJS):
    os.makedirs('/root/axe', exist_ok=True)
    subprocess.run('cd /root/axe && npm init -y >/dev/null && npm i axe-core@4 >/dev/null 2>&1', shell=True, check=True)
AXE = open(AXEJS).read()
JS = open('/root/fg/src/app-src/app.js', encoding='utf-8').read()
DISC = re.search(r"const DISC_VER = '([^']+)'", JS).group(1)
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
def open_notes(pg):   # build 9: on a phone reading screen, Highlights and notes is in the reading toolbar
    pg.click('#notesBtn' if pg.is_visible('#notesBtn') else '#rbNotes')
RUN = "async()=>{const r=await axe.run(document,{rules:{'target-size':{enabled:true}},resultTypes:['violations']});return r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' ; '))}"
def axe(pg):
    if not pg.evaluate("typeof axe !== 'undefined'"): pg.add_script_tag(content=AXE)
    return pg.evaluate(RUN)
def fresh(b, w=390, h=844, extra=None, tour=True, disc=True):
    pg = b.new_page(viewport={'width': w, 'height': h}, accept_downloads=True)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(500)
    pg.evaluate("([d,t,x,s])=>{if(d) localStorage.setItem('bref.disclaimer', JSON.stringify(s)); if(t) localStorage.setItem('bref.tour', JSON.stringify('done')); localStorage.setItem('bref.seenver', JSON.stringify('2099-01-01.0000')); if(x) for (const k in x) localStorage.setItem(k, JSON.stringify(x[k]));}", [disc, tour, extra, DISC])
    pg.reload(); pg.wait_for_timeout(800)
    return pg
def hashgo(pg, h, t=600): pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(t)
def look(pg, theme, tone=None):
    pg.evaluate("([t,n])=>{const r=document.documentElement; if(!t) r.removeAttribute('data-theme'); else r.setAttribute('data-theme',t); if(n) r.setAttribute('data-tone',n); else r.removeAttribute('data-tone');}", [theme, tone]); pg.wait_for_timeout(250)
LS = lambda pg, k: pg.evaluate("k=>{const v=localStorage.getItem(k);return v==null?null:JSON.parse(v)}", k)
LSET = lambda pg, k, v: pg.evaluate("([k,v])=>localStorage.setItem(k, JSON.stringify(v))", [k, v])
def sel_all(pg, css):
    """select the whole text of the first element matching css, return its text without citation numbers"""
    return pg.evaluate("""css=>{const p=document.querySelector(css); const r=document.createRange(); r.selectNodeContents(p); const s=getSelection(); s.removeAllRanges(); s.addRange(r);
        const c=p.cloneNode(true); c.querySelectorAll('.ui, sup.cite').forEach(x=>x.remove()); return c.textContent.replace(/\\s+/g,' ').trim()}""", css)
norm = lambda s: re.sub(r'\s+', ' ', s or '').strip()
CHECK = r"""async (sels) => {
  await document.fonts.ready; const out = [];
  for (const [name, sel] of sels) {
    const el = document.querySelector(sel); if (!el) { out.push(name + ': not found'); continue; }
    const cs = getComputedStyle(el), fam = cs.fontFamily.replace(/['"]/g, '');
    if (!fam.startsWith('BR Digits')) out.push(name + ': family is ' + fam.slice(0, 50));
  }
  return out; }"""

with sync_playwright() as b0:
    b = b0.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ---------- what's new, and sanity ----------
    pg = fresh(b)
    META = pg.evaluate("JSON.parse(document.getElementById('meta').textContent)")
    n0 = next(n for n in META['news'] if '11th update' in n['date'])   # N4 added a newer entry on top
    ok('whatsnew: the 11th update of November 26, 2026 is listed', n0['date'] == 'November 26, 2026, 11th update', n0['date'])
    ok('whatsnew: since is later than 1611 and not later than the build', '2026-11-26.1611' < n0['since'] <= META.get('build', pg.evaluate("document.body.dataset.build")), n0['since'])
    txtall = ' '.join(n0['items'])
    ok('whatsnew: no em dash, en dash or angle bracket', not re.search('[—–<>]', txtall))
    ok('whatsnew: mentions flashcards, unit type and the tour', all(w in txtall for w in ('Flashcards', 'Unit type', 'tour')))

    # ---------- tour: My level description and unit fields (first visit) ----------
    pg = fresh(b, tour=False, disc=False)
    pg.click('#discOk'); pg.wait_for_timeout(700)
    ok('tour: shows after the disclaimer, 5 steps', pg.is_visible('#tourSheet') and pg.text_content('#tourStep') == '1 of 5')
    body_txt = []
    for k in range(4):
        body_txt.append(pg.text_content('#tourBody')); pg.click('#tourNext'); pg.wait_for_timeout(100)
    ok('tour: cards 2 and 4 mention flashcards', 'flashcard' in body_txt[1].lower() and 'flashcard' in body_txt[3].lower())
    ok('tour: last card is titled for level and unit, with 4 level buttons', pg.text_content('#tourH') == 'Your level and your unit' and pg.locator('#tourBody [data-act="level"]').count() == 4)
    ok('tour: All is chosen at first, with its description', pg.get_attribute('#tourBody [data-v="all"]', 'aria-pressed') == 'true' and pg.text_content('#tourLvlNote') == 'Home shows everything in the usual order.')
    pg.fill('#tuName', 'Unit 5'); pg.fill('#tuType', 'Medical ICU')
    pg.click('#tourBody [data-v="newgrad"]'); pg.wait_for_timeout(200)
    ok('tour: choosing New grad changes the description and the pressed button', 'Start here' in pg.text_content('#tourLvlNote') and pg.get_attribute('#tourBody [data-v="newgrad"]', 'aria-pressed') == 'true' and pg.get_attribute('#tourBody [data-v="all"]', 'aria-pressed') == 'false', pg.text_content('#tourLvlNote'))
    ok('tour: the unit fields keep what was typed after a level tap', pg.input_value('#tuName') == 'Unit 5' and pg.input_value('#tuType') == 'Medical ICU')
    for k, h in (('experienced', 'Bedside reference'), ('ccrn', 'CCRN prep')):
        pg.click('#tourBody [data-v="%s"]' % k); pg.wait_for_timeout(150)
        ok('tour: %s description starts with its Home heading' % k, pg.text_content('#tourLvlNote').startswith(h), pg.text_content('#tourLvlNote'))
    ok('tour: unit saved as typed, on this device', LS(pg, 'bref.unit') == {'name': 'Unit 5', 'type': 'Medical ICU'}, str(LS(pg, 'bref.unit')))
    v = axe(pg); ok('tour: axe clean on the last card (light)', not v, str(v))
    look(pg, 'lowvision'); v = axe(pg); ok('tour: axe clean on the last card (low vision)', not v, str(v)); look(pg, None)
    ok('tour: fits 390 px', pg.evaluate("(()=>{const s=document.getElementById('tourSheet');return s.scrollWidth<=s.clientWidth+1})()"))
    pg.click('#tourNext'); pg.wait_for_timeout(400)
    ok('tour: Done closes it', pg.is_hidden('#tourSheet') and LS(pg, 'bref.tour') == 'done')
    ok('Home: the My unit button shows name and type', 'My unit: Unit 5 (Medical ICU)' in pg.text_content('.hometools [data-go="unit"]'), pg.text_content('.hometools [data-go="unit"] b'))
    pg.click('#menuBtn'); pg.wait_for_timeout(300); pg.click('#drawer [data-act="tour"]'); pg.wait_for_timeout(400)
    for k in range(4): pg.click('#tourNext'); pg.wait_for_timeout(80)
    ok('tour (menu, again): unit fields come back filled', pg.input_value('#tuName') == 'Unit 5' and pg.input_value('#tuType') == 'Medical ICU')
    pg.fill('#tuName', ''); pg.fill('#tuType', ''); pg.click('#tourSkip'); pg.wait_for_timeout(300)
    ok('tour: clearing both fields clears the Home label', pg.text_content('.hometools [data-go="unit"] b') == 'My unit')
    pg.close()
    pg = fresh(b, w=320, h=640, tour=False, disc=False)
    pg.click('#discOk'); pg.wait_for_timeout(600)
    for k in range(4): pg.click('#tourNext'); pg.wait_for_timeout(80)
    ok('tour: last card fits 320 px with no sideways scroll and its buttons reachable', pg.evaluate("(()=>{const s=document.getElementById('tourSheet');return s.scrollWidth<=s.clientWidth+1})()") and pg.is_visible('#tourNext'))
    v = axe(pg); ok('tour: axe clean at 320 px', not v, str(v))
    pg.close()

    # ---------- My unit page ----------
    pg = fresh(b)
    hashgo(pg, '#/unit', 700)
    ok('My unit: has Unit name, Unit type and the notes boxes', pg.locator('[data-unit]').count() == 6 and pg.locator('label[for="unit-type"]').text_content() == 'Unit type', str(pg.locator('[data-unit]').count()))
    ok('My unit: says where the name and type show', 'beside every Institutional variation tag' in pg.text_content('#content'))
    pg.fill('#unit-type', 'Cardiac ICU'); pg.wait_for_timeout(500)
    ok('My unit: a type alone gives the Home label "My unit: Cardiac ICU"', LS(pg, 'bref.unit')['type'] == 'Cardiac ICU')
    pg.click('[data-act="home"]'); pg.wait_for_timeout(500)
    ok('Home: label with the type only', pg.text_content('.hometools [data-go="unit"] b') == 'My unit: Cardiac ICU', pg.text_content('.hometools [data-go="unit"] b'))
    hashgo(pg, '#/unit', 500); pg.fill('#unit-name', '4 West'); pg.wait_for_timeout(500)
    pg.click('[data-act="home"]'); pg.wait_for_timeout(500)
    ok('Home: label with name and type', pg.text_content('.hometools [data-go="unit"] b') == 'My unit: 4 West (Cardiac ICU)')
    # find a section with several Institutional variation tags
    ci_tag = pg.evaluate("""()=>{const META=JSON.parse(document.getElementById('meta').textContent);let best=null;
        META.chapters.forEach((c,i)=>{const t=document.getElementById('c'+i);if(c.kind!=='sec'||!t)return;const n=t.content.querySelectorAll('.ivatag').length;if(n>=3&&(!best||n>best[1]))best=[i,n,c.id]});return best}""")
    ok('found a section with Institutional variation tags (%s)' % str(ci_tag), ci_tag is not None)
    hashgo(pg, '#/' + ci_tag[2], 900)
    cnt = pg.evaluate("()=>[document.querySelectorAll('#content .ivatag').length, document.querySelectorAll('#content .ivunit').length]")
    ok('tags: one "Your unit" link beside every Institutional variation tag (%d)' % cnt[0], cnt[0] >= 3 and cnt[0] == cnt[1], str(cnt))
    info = pg.evaluate("()=>{const a=document.querySelector('#content .ivunit');return {t:a.textContent,ui:a.classList.contains('ui'),h:a.getAttribute('href'),prev:a.previousElementSibling.className,al:a.getAttribute('aria-label')}}")
    ok('tags: text, .ui class, link to My unit, placed right after the tag', info['t'] == 'Your unit: 4 West (Cardiac ICU)' and info['ui'] and info['h'] == '#/unit' and info['prev'] == 'ivatag' and info['al'].startswith('Your unit: 4 West'), str(info))
    v = axe(pg); ok('tags: axe clean in the book (light)', not v, str(v))
    for (tn, th, tone) in (('dark', 'dark', None), ('night', 'dark', 'night'), ('lowvision', 'lowvision', None), ('sepia', 'sepia', None)):
        look(pg, th, tone); v = axe(pg); ok('tags: axe clean in the book (%s)' % tn, not v, str(v))
    look(pg, None)
    ok('tags: digits in the unit link use Atkinson (BR Digits first)', not pg.evaluate(CHECK, [[['ivunit', '#content .ivunit']]][0]))
    # highlight offsets do not depend on the tags
    pg.evaluate("()=>{const a=document.querySelector('#content .ivunit');a.scrollIntoView({block:'center'})}")
    made = pg.evaluate("""()=>{for(const a of document.querySelectorAll('#content .ivunit')){let n=a.nextSibling;while(n&&n.nodeType!==3)n=n.nextSibling;
        if(n&&n.data.trim().length>25){a.scrollIntoView({block:'center'});const r=document.createRange();r.setStart(n,0);r.setEnd(n,Math.min(n.data.length,25));const s=getSelection();s.removeAllRanges();s.addRange(r);return n.data.slice(0,25)}}return false}""")
    pg.wait_for_timeout(700)
    if made and pg.is_visible('#selbar'):
        pg.click('#selbar .dot[data-c="y"]'); pg.wait_for_timeout(300)
        h = LS(pg, 'bref.highlights')[-1]
        pg.evaluate("()=>{localStorage.setItem('bref.unit','{}')}"); pg.reload(); pg.wait_for_timeout(900)
        hashgo(pg, '#/' + ci_tag[2], 900)
        mk = pg.evaluate("id=>[...document.querySelectorAll('mark.hl[data-h=\"'+id+'\"]')].map(m=>m.textContent).join('')", h['id'])
        ok('highlight made with the tags showing is painted on the same text with them gone', norm(mk) == norm(h['text']) and 'orphan' not in (LS(pg, 'bref.highlights')[-1]), '%r vs %r' % (mk, h['text']))
        ok('tags: none shown once the unit is empty', pg.evaluate("document.querySelectorAll('#content .ivunit').length") == 0)
    else:
        ok('highlight next to a tag could be made', False, str(made))
    # print: hidden, page count unchanged, text absent
    LSET(pg, 'bref.unit', {'name': '4 West', 'type': 'Cardiac ICU'}); pg.reload(); pg.wait_for_timeout(900); hashgo(pg, '#/' + ci_tag[2], 900)
    pg.emulate_media(media='print')
    ok('print: .ivunit is display none', pg.evaluate("[...document.querySelectorAll('#content .ivunit')].every(e=>getComputedStyle(e).display==='none')") and pg.evaluate("document.querySelectorAll('#content .ivunit').length") > 0)
    pdf1 = pg.pdf(format='Letter', margin={'top': '0.5in', 'bottom': '0.5in', 'left': '0.5in', 'right': '0.5in'}); pg.emulate_media(media='screen')
    r1 = PdfReader(io.BytesIO(pdf1)); n1 = len(r1.pages)
    alltxt = ' '.join((pp.extract_text() or '') for pp in r1.pages)
    ok('print: the PDF text has no "Your unit: 4 West"', 'Your unit: 4 West' not in alltxt, 'pages %d' % n1)
    LSET(pg, 'bref.unit', {}); pg.reload(); pg.wait_for_timeout(900); hashgo(pg, '#/' + ci_tag[2], 900)
    pg.emulate_media(media='print'); n2 = len(PdfReader(io.BytesIO(pg.pdf(format='Letter', margin={'top': '0.5in', 'bottom': '0.5in', 'left': '0.5in', 'right': '0.5in'}))).pages); pg.emulate_media(media='screen')
    ok('print: page count of the whole section is the same with and without a unit (%d, %d)' % (n1, n2), n1 == n2)
    # subsection print with a unit set
    LSET(pg, 'bref.unit', {'name': '4 West', 'type': 'Cardiac ICU'}); pg.reload(); pg.wait_for_timeout(900); hashgo(pg, '#/' + ci_tag[2], 900)
    sid = pg.evaluate("()=>{const t=document.querySelector('#content .ivatag');const h=t.closest('section').querySelectorAll('h3[id]');let best=null;h.forEach(x=>{if(x.compareDocumentPosition(t)&Node.DOCUMENT_POSITION_FOLLOWING)best=x.id});return best}")
    if sid:
        pg.evaluate("([i,s])=>window.__brPrintPrep(i,s)", [ci_tag[0], sid]); pg.emulate_media(media='print')
        pdf = pg.pdf(format='Letter'); tt = ' '.join((pp.extract_text() or '') for pp in PdfReader(io.BytesIO(pdf)).pages); np_ = len(PdfReader(io.BytesIO(pdf)).pages)
        pg.emulate_media(media='screen')
        ok('print: one subsection with tags prints no unit link (%d pages)' % np_, 'Your unit: 4 West' not in tt and np_ >= 1)
    else:
        ok('print: subsection found for the first tag', False)
    pg.close()

    # ---------- flashcards from the selection bar ----------
    # a paragraph with a citation marker, in a section that has one
    pg = fresh(b, extra={'bref.unit': {}})
    ci_p = pg.evaluate("""()=>{const META=JSON.parse(document.getElementById('meta').textContent);for(let i=0;i<META.chapters.length;i++){const c=META.chapters[i],t=document.getElementById('c'+i);
        if(c.kind!=='sec'||!t||c.num<8)continue;const p=[...t.content.querySelectorAll('p')].find(p=>p.querySelector('sup.cite')&&p.textContent.length>120&&p.textContent.length<600&&!p.closest('table,.scen,.box,.ansbox,.qx'));if(p)return [i,c.id,p.textContent.slice(0,40)]}return null}""")
    ok('found a plain paragraph with a citation marker (%s)' % str(ci_p), ci_p is not None)
    hashgo(pg, '#/' + ci_p[1], 900)
    pcss = pg.evaluate("""t=>{const p=[...document.querySelectorAll('#content p')].find(p=>p.textContent.startsWith(t)&&p.querySelector('sup.cite'));p.id=p.id||'n3p';p.scrollIntoView({block:'center'});return '#'+p.id}""", ci_p[2])
    want = sel_all(pg, pcss); pg.wait_for_timeout(800)
    ok('selection bar: shows a Flashcard button beside Note, Copy and Report', pg.is_visible('#selbar') and pg.is_visible('#selCard') and pg.text_content('#selCard') == 'Flashcard' and pg.get_attribute('#selCard', 'aria-label') == 'Make flashcard')
    pg.click('#selCard'); pg.wait_for_timeout(500)
    ok('flashcard sheet: opens, selection bar and highlight popup closed, focus on the front', pg.is_visible('#fcPop') and pg.is_hidden('#selbar') and pg.is_hidden('#hlpop') and pg.evaluate("document.activeElement.id") == 'fcQ')
    back = pg.input_value('#fcA')
    ok('flashcard sheet: the back is the selected text without citation numbers', norm(back) == norm(want), '%r / %r' % (back[:80], want[:80]))
    ok('flashcard sheet: the front is empty, limits 600 and 2000, "From" line names the section', pg.input_value('#fcQ') == '' and pg.get_attribute('#fcQ', 'maxlength') == '600' and pg.get_attribute('#fcA', 'maxlength') == '2000' and pg.text_content('#fcWhere').startswith('From '), pg.text_content('#fcWhere'))
    ok('flashcard sheet: the title says Make a flashcard and Save says Save to Review', pg.text_content('#fcH') == 'Make a flashcard' and pg.text_content('#fcSave') == 'Save to Review' and pg.is_hidden('#fcDel'))
    v = axe(pg); ok('flashcard sheet: axe clean (light)', not v, str(v))
    for (tn, th, tone) in (('dark', 'dark', None), ('night', 'dark', 'night'), ('lowvision', 'lowvision', None), ('sepia', 'sepia', None)):
        look(pg, th, tone); v = axe(pg); ok('flashcard sheet: axe clean (%s)' % tn, not v, str(v))
    look(pg, None)
    ok('flashcard sheet: digits font on the textareas, label and note', not pg.evaluate(CHECK, [['front', '#fcQ'], ['back', '#fcA'], ['label', '#fcPop .fclab'], ['note', '#fcPop .fine'], ['title', '#fcH']]))
    for k in range(14): pg.keyboard.press('Tab')
    ok('flashcard sheet: Tab stays inside', pg.evaluate("document.getElementById('fcPop').contains(document.activeElement)"))
    for k in range(14): pg.keyboard.press('Shift+Tab')
    ok('flashcard sheet: Shift+Tab stays inside', pg.evaluate("document.getElementById('fcPop').contains(document.activeElement)"))
    # validation
    pg.click('#fcSave'); pg.wait_for_timeout(200)
    ok('flashcard sheet: empty front is refused with a message and focus on the front', 'front' in pg.text_content('#fcMsg') and pg.evaluate("document.activeElement.id") == 'fcQ' and LS(pg, 'bref.flash') is None)
    pg.fill('#fcQ', 'What did the book say here?'); pg.fill('#fcA', '   '); pg.click('#fcSave'); pg.wait_for_timeout(200)
    ok('flashcard sheet: empty back is refused with a message and focus on the back', 'back' in pg.text_content('#fcMsg') and pg.evaluate("document.activeElement.id") == 'fcA' and LS(pg, 'bref.flash') is None)
    pg.fill('#fcA', back)
    # cancel path
    pg.click('#fcCancel'); pg.wait_for_timeout(300)
    ok('flashcard sheet: Cancel closes it and saves nothing', pg.is_hidden('#fcPop') and pg.is_hidden('#scrim') and LS(pg, 'bref.flash') is None and LS(pg, 'bref.review') is None)
    # scrim path
    sel_all(pg, pcss); pg.wait_for_timeout(800); pg.click('#selCard'); pg.wait_for_timeout(300)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('flashcard sheet: Escape closes it and saves nothing', pg.is_hidden('#fcPop') and LS(pg, 'bref.flash') is None)
    # save
    stats0 = [LS(pg, k) for k in ('bref.quizstats', 'bref.tried', 'bref.grades')]
    sel_all(pg, pcss); pg.wait_for_timeout(800); pg.click('#selCard'); pg.wait_for_timeout(300)
    pg.fill('#fcQ', 'Say the point of this paragraph in your own words.'); pg.click('#fcSave'); pg.wait_for_timeout(400)
    fc = LS(pg, 'bref.flash'); rv = LS(pg, 'bref.review')
    ok('flashcard saved: one card with front, back, chapter, subsection and where', fc and len(fc) == 1 and fc[0]['q'].startswith('Say the point') and norm(fc[0]['a']) == norm(want) and fc[0]['ch'] == ci_p[1] and fc[0]['w'], str(fc)[:200])
    ok('flashcard saved: one Review item "fc.<id>", box 0, due today', rv and len(rv) == 1 and rv[0]['k'] == 'fc.' + fc[0]['id'] and rv[0]['box'] == 0, str(rv))
    ok('flashcard saved: toast says it is due today and the sheet is closed', 'due today' in pg.text_content('#toast') and pg.is_hidden('#fcPop') and pg.is_hidden('#scrim'))
    # Review page
    hashgo(pg, '#/review', 700)
    ok('Review: shows 1 due, the card source starts with Flashcard, the front is shown and the back is hidden', pg.text_content('.rvstat').startswith('1 due today') and pg.text_content('.rvsrc').startswith('Flashcard') and 'own words' in pg.text_content('.rvq') and pg.locator('.rvans').count() == 0)
    ok('Review: Edit card, Delete card and Open in the book are offered, Remove from Review is not', pg.locator('[data-act="fcedit"]').count() >= 1 and pg.locator('.rvmeta [data-act="fcdel"]').count() == 1 and pg.locator('.rvmeta [data-act="rvopen"]').count() == 1 and pg.locator('.rvmeta [data-act="rvdel"]').count() == 0)
    v = axe(pg); ok('Review with a flashcard: axe clean (light)', not v, str(v))
    look(pg, 'lowvision'); v = axe(pg); ok('Review with a flashcard: axe clean (low vision)', not v, str(v)); look(pg, 'dark'); v = axe(pg); ok('Review with a flashcard: axe clean (dark)', not v, str(v)); look(pg, None)
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(300)
    ok('Review: Show answer shows the back', norm(pg.text_content('.rvans')).endswith(norm(want)[-40:]) and pg.locator('[data-act="rvgot"]').count() == 1)
    pg.click('[data-act="rvgot"]'); pg.wait_for_timeout(400)
    rv = LS(pg, 'bref.review')
    ok('Review: Got it moves the card to box 1, due in 1 day', rv[0]['box'] == 1 and rv[0]['due'] == pg.evaluate("Math.floor(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate())/864e5)") + 1, str(rv))
    ok('Review: grading a flashcard leaves quiz stats, tries and grades untouched', [LS(pg, k) for k in ('bref.quizstats', 'bref.tried', 'bref.grades')] == stats0, str([LS(pg, k) for k in ('bref.quizstats', 'bref.tried', 'bref.grades')]))
    ok('Review: the list "My flashcards (1)" shows the card as Next <date>', 'My flashcards (1)' in pg.text_content('.fclist summary') and 'Next' in pg.text_content('.fclist'))
    # the ladder to learned
    for k in range(5):
        pg.evaluate("()=>{const r=JSON.parse(localStorage.getItem('bref.review'));if(r.length){r[0].due=0;localStorage.setItem('bref.review',JSON.stringify(r))}}"); pg.reload(); pg.wait_for_timeout(700); hashgo(pg, '#/review', 500)
        if pg.locator('[data-act="rvshow"]').count(): pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(150); pg.click('[data-act="rvgot"]'); pg.wait_for_timeout(250)
    ok('Review: after 5 more Got it grades the card is learned and leaves Review, but stays as a card', (LS(pg, 'bref.review') or []) == [] and len(LS(pg, 'bref.flash')) == 1)
    pg.reload(); pg.wait_for_timeout(700); hashgo(pg, '#/review', 600)
    ok('Review: the list shows Learned and "Back to Review"', 'Learned' in pg.text_content('.fclist') and pg.locator('[data-act="fcback"]').count() == 1)
    pg.click('.fclist summary'); pg.wait_for_timeout(200)
    pg.click('.fclist [data-act="fcback"]'); pg.wait_for_timeout(500)
    rv = LS(pg, 'bref.review')
    ok('Review: Back to Review puts it due today at box 0 again', rv and rv[0]['box'] == 0 and rv[0]['k'].startswith('fc.') and pg.text_content('.rvstat').startswith('1 due today'))
    # miss
    pg.click('[data-act="rvshow"]'); pg.wait_for_timeout(150); pg.click('[data-act="rvmiss"]'); pg.wait_for_timeout(300)
    rv = LS(pg, 'bref.review'); ok('Review: Missed it sets box 1 and due tomorrow', rv[0]['box'] == 1 and rv[0]['due'] == pg.evaluate("Math.floor(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate())/864e5)") + 1)
    # weak areas and Home
    hashgo(pg, '#/quiz', 600)
    ok('Quiz: a flashcard in Review does not create a weak area', 'No weak areas yet' in pg.text_content('#content'), pg.text_content('#content')[:200])
    pg.evaluate("()=>{const r=JSON.parse(localStorage.getItem('bref.review'));r[0].due=0;localStorage.setItem('bref.review',JSON.stringify(r))}"); pg.reload(); pg.wait_for_timeout(700); hashgo(pg, '', 600)
    ok('Home: the Review button counts the flashcard as due', '1 due today' in pg.text_content('.rvhome'), pg.text_content('.rvhome'))
    # edit from Review
    hashgo(pg, '#/review', 600); pg.click('.rvmeta [data-act="fcedit"]'); pg.wait_for_timeout(400)
    ok('edit: the sheet opens as Edit flashcard with Save changes and Delete card, filled', pg.text_content('#fcH') == 'Edit flashcard' and pg.text_content('#fcSave') == 'Save changes' and pg.is_visible('#fcDel') and pg.input_value('#fcQ').startswith('Say the point') and norm(pg.input_value('#fcA')) == norm(want))
    pg.fill('#fcQ', 'Edited front'); pg.fill('#fcA', 'Edited back with 12 and 34.'); pg.click('#fcSave'); pg.wait_for_timeout(400)
    fc = LS(pg, 'bref.flash')
    ok('edit: saved in place (still one card, one Review item, t2 set)', len(fc) == 1 and fc[0]['q'] == 'Edited front' and fc[0]['a'] == 'Edited back with 12 and 34.' and fc[0].get('t2') and len(LS(pg, 'bref.review')) == 1)
    ok('edit: Review shows the edited front', 'Edited front' in pg.text_content('.rvq'))
    ok('Review card: digits in Atkinson (card text and list)', not pg.evaluate(CHECK, [['front', '.rvq'], ['source', '.rvsrc'], ['list', '.fclist summary'], ['edit button', '.rvmeta [data-act="fcedit"]']]))
    # delete + undo
    pg.click('.rvmeta [data-act="fcdel"]'); pg.wait_for_timeout(400)
    ok('delete: card and Review item are gone, Undo is offered', (LS(pg, 'bref.flash') or []) == [] and (LS(pg, 'bref.review') or []) == [] and 'Undo' in pg.text_content('#toast'))
    pg.click('#toast button'); pg.wait_for_timeout(400)
    ok('delete: Undo brings both back', len(LS(pg, 'bref.flash')) == 1 and len(LS(pg, 'bref.review')) == 1 and pg.locator('.rvcard').count() == 1)
    # orphan review item (no card) is dropped quietly
    pg.evaluate("()=>{const r=JSON.parse(localStorage.getItem('bref.review'));r.push({k:'fc.nosuch',ch:'',box:0,due:0,add:1});localStorage.setItem('bref.review',JSON.stringify(r))}"); pg.reload(); pg.wait_for_timeout(700); hashgo(pg, '#/review', 600)
    ok('Review: an item whose card is missing is dropped', len(LS(pg, 'bref.review')) == 1 and not any(x['k'] == 'fc.nosuch' for x in LS(pg, 'bref.review')))
    # open in the book
    pg.click('.rvmeta [data-act="rvopen"]'); pg.wait_for_timeout(900)
    ok('Open in the book goes to the passage section', ci_p[1] in pg.evaluate("location.hash"), pg.evaluate("location.hash"))

    # ---------- flashcard from a highlight ----------
    hashgo(pg, '#/' + ci_p[1], 900)
    pg.evaluate("t=>{const p=[...document.querySelectorAll('#content p')].find(p=>p.textContent.startsWith(t)&&p.querySelector('sup.cite'));p.id='n3p';p.scrollIntoView({block:'center'})}", ci_p[2])
    sel_all(pg, '#n3p'); pg.wait_for_timeout(800); pg.click('#selbar .dot[data-c="g"]'); pg.wait_for_timeout(400)
    pg.click('mark.hl'); pg.wait_for_timeout(400)
    ok('highlight popup: has a Make flashcard button', pg.is_visible('#hlpop') and pg.is_visible('#hlCard'))
    v = axe(pg); ok('highlight popup: axe clean', not v, str(v))
    pg.click('#hlCard'); pg.wait_for_timeout(500)
    ok('highlight to flashcard: sheet open, popup closed, back is the highlight without citation numbers', pg.is_visible('#fcPop') and pg.is_hidden('#hlpop') and norm(pg.input_value('#fcA')) == norm(want), norm(pg.input_value('#fcA'))[:80])
    ok('highlight to flashcard: the section is named', pg.text_content('#fcWhere').startswith('From '))
    pg.fill('#fcQ', 'From a highlight'); pg.click('#fcSave'); pg.wait_for_timeout(300)
    ok('highlight to flashcard: a second card saved, the highlight remains', len(LS(pg, 'bref.flash')) == 2 and len(LS(pg, 'bref.highlights')) == 1)
    # long selection is shortened
    pg.evaluate("()=>{const c=document.querySelector('#content section.chap');const r=document.createRange();r.selectNodeContents(c);const s=getSelection();s.removeAllRanges();s.addRange(r)}"); pg.wait_for_timeout(800)
    if pg.is_visible('#selCard'):
        pg.click('#selCard'); pg.wait_for_timeout(400)
        ln = len(pg.input_value('#fcA'))
        ok('long selection: back is cut to at most 2001 characters and the sheet says so', 0 < ln <= 2001 and 'shortened' in pg.text_content('#fcMsg'), '%d' % ln)
        pg.click('#fcCancel'); pg.wait_for_timeout(200)
    else:
        ok('long selection: Flashcard button reachable', False)
    ok('flashcards: all 2 cards are in Review', len(LS(pg, 'bref.review')) == 2)

    # ---------- backup export and import ----------
    open_notes(pg); pg.wait_for_timeout(400)
    with pg.expect_download() as dl: pg.click('#nBackup')
    path = dl.value.path(); data = json.load(open(path))
    ok('backup: version 5 with 2 flashcards and 2 Review items (fc keys)', data['version'] == 5 and len(data['keys']['bref.flash']) == 2 and sum(1 for r in data['keys']['bref.review'] if r['k'].startswith('fc.')) == 2, str({k: (len(v) if isinstance(v, list) else v) for k, v in data['keys'].items() if k in ('bref.flash', 'bref.review')}))
    pg.evaluate("()=>{localStorage.removeItem('bref.flash');localStorage.removeItem('bref.review')}"); pg.reload(); pg.wait_for_timeout(800)
    open_notes(pg); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', path); pg.wait_for_timeout(700); pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1200)
    ok('restore: cards and Review items return, the restart says Merged', len(LS(pg, 'bref.flash')) == 2 and len(LS(pg, 'bref.review')) == 2 and 'Merged' in pg.text_content('#toast'), pg.text_content('#toast'))
    open_notes(pg); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', path); pg.wait_for_timeout(700); pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1200)
    ok('restore twice: merges without duplicates', len(LS(pg, 'bref.flash')) == 2 and len(LS(pg, 'bref.review')) == 2)
    data['keys']['bref.review'].append({'k': 'fc.ghost', 'ch': '', 'box': 0, 'due': 0, 'add': 1}); data['keys']['bref.flash'].append({'id': 'bad', 'q': 5, 'a': 'x'})
    p2 = '/tmp/n3_bad.json'; json.dump(data, open(p2, 'w'))
    open_notes(pg); pg.wait_for_timeout(300)
    pg.set_input_files('#nFile', p2); pg.wait_for_timeout(700); pg.click('#bkGo'); pg.wait_for_load_state('load'); pg.wait_for_timeout(1200)
    ok('restore: a Review item with no card and a malformed card are ignored', len(LS(pg, 'bref.flash')) == 2 and len(LS(pg, 'bref.review')) == 2)
    pg.close()

    # ---------- narrow phone: the selection bar wraps and stays on screen ----------
    for w in (320, 360):
        pg = fresh(b, w=w, h=640)
        hashgo(pg, '#/' + ci_p[1], 900)
        pcss = pg.evaluate("""t=>{const p=[...document.querySelectorAll('#content p')].find(p=>p.textContent.startsWith(t)&&p.querySelector('sup.cite'));p.id='n3p';p.scrollIntoView({block:'center'});return '#n3p'}""", ci_p[2])
        sel_all(pg, pcss); pg.wait_for_timeout(900)
        r = pg.evaluate("()=>{const e=document.getElementById('selbar').getBoundingClientRect();return [e.left,e.right,e.top,e.bottom,innerWidth,innerHeight,[...document.querySelectorAll('#selbar button')].map(b=>{const q=b.getBoundingClientRect();return [q.width,q.height]})]}")
        small = [x for x in r[6] if x[0] < 24 or x[1] < 24]
        ok('selection bar at %d px: fully on screen, every button at least 24 px' % w, r[0] >= 0 and r[1] <= r[4] and r[3] <= r[5] and not small, str(r[:6]))
        v = axe(pg); ok('selection bar at %d px: axe clean' % w, not v, str(v))
        pg.click('#selCard'); pg.wait_for_timeout(400)
        ok('flashcard sheet at %d px: fits, Save and Cancel reachable' % w, pg.evaluate("(()=>{const s=document.getElementById('fcPop');return s.scrollWidth<=s.clientWidth+1})()") and pg.is_visible('#fcSave') and pg.is_visible('#fcCancel'))
        v = axe(pg); ok('flashcard sheet at %d px: axe clean' % w, not v, str(v))
        pg.close()

    # ---------- My unit and flashcards in the existing screens ----------
    pg = fresh(b)
    hashgo(pg, '#/about', 500)
    ok('no page errors in this run', not errs, str(errs[:3]))
    pg.close(); b.close()

bad = [n for n, c in res if not c]
print('\n%d of %d PASS' % (len(res) - len(bad), len(res)))
if bad: print('FAILED:', bad); raise SystemExit(1)
