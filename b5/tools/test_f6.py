# F6 My level checks (Playwright, 390 px, four themes). Run in the cloud after cloud_build.py build: python3 test_f6.py
from playwright.sync_api import sync_playwright
URL = 'file:///root/fg/app/index.html'
res = []; errs = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, info)
ORDER = "Array.from(document.querySelectorAll('.home > div')).map(d=>d.className.split(' ')[0]).filter(c=>['lvlpick','lvllist','homeextra','hometools','shelf'].includes(c)).join(',')"
LISTN = "document.querySelectorAll('.home .lvllist .pitem').length"
NUMS = "Array.from(document.querySelectorAll('.home .lvllist .pitem .n')).map(n=>n.textContent).join(' ')"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    pg.wait_for_timeout(200)
    # default: the usual Home, chooser on All, no list
    ok('chooser on Home', pg.locator('.lvlpick button[data-act="level"]').count() == 4)
    ok('default All pressed', pg.get_attribute('.lvlpick button[data-v="all"]', 'aria-pressed') == 'true')
    ok('default: no level list', pg.locator('.home .lvllist').count() == 0)
    ok('default order (UI1b: tools first)', pg.evaluate(ORDER).startswith('lvlpick,hometools,homeextra'), pg.evaluate(ORDER))
    ok('chooser under Start/Continue, after the Today row (build 5)', pg.evaluate("(() => { let n = document.querySelector('.home .gostart').nextElementSibling; if (n && n.classList.contains('nl-today')) n = n.nextElementSibling; return !!n && n.classList.contains('lvlpick'); })()"))
    ok('tools buttons still on Home', pg.locator('.toolsbtn[data-go="lookup"]').count() == 1 and pg.locator('.toolsbtn[data-go="tools"]').count() == 1)
    # New grad
    pg.click('.lvlpick button[data-v="newgrad"]'); pg.wait_for_timeout(250)
    ok('newgrad saved', pg.evaluate("JSON.parse(localStorage.getItem('bref.settings')).level") == 'newgrad')
    ok('newgrad: Start here list of 9', pg.evaluate(LISTN) == 9 and 'Start here' in pg.inner_text('.lvllist .shh'), str(pg.evaluate(LISTN)))
    ok('newgrad numbers in reading order', pg.evaluate(NUMS) == '1 3 6 7 8 9 10 11 21.1', pg.evaluate(NUMS))
    ok('newgrad order: list first', pg.evaluate(ORDER).startswith('lvlpick,lvllist,homeextra,hometools'), pg.evaluate(ORDER))
    ok('newgrad toast', 'New grad' in pg.inner_text('body'))
    # Experienced
    pg.click('.lvlpick button[data-v="experienced"]'); pg.wait_for_timeout(250)
    ok('experienced: 9 rows', pg.evaluate(LISTN) == 9, pg.evaluate(NUMS))
    ok('experienced numbers', pg.evaluate(NUMS) == '49 50 51 52 25.33 22.59 22.60 26.33 26.35', pg.evaluate(NUMS))
    ok('experienced order: tools first, pearl last', pg.evaluate(ORDER).startswith('lvlpick,hometools') and pg.evaluate(ORDER).endswith('homeextra'), pg.evaluate(ORDER))
    # CCRN prep
    pg.click('.lvlpick button[data-v="ccrn"]'); pg.wait_for_timeout(250)
    ok('ccrn numbers', pg.evaluate(NUMS) == '45.1 45.3 47 46 48', pg.evaluate(NUMS))
    ok('ccrn order: list first', pg.evaluate(ORDER).startswith('lvlpick,lvllist,homeextra'), pg.evaluate(ORDER))
    # every list row resolves to a place in the book, and titles are the book's own
    ok('row titles from the book', pg.evaluate("Array.from(document.querySelectorAll('.lvllist .pitem b')).map(b=>b.textContent).join('|')").startswith('Examination Structure and Weighting|How to Use This Guide to Prepare|Test-Plan Coverage Map'))
    # tap a row: opens the place in the book
    pg.click('.lvllist .pitem[data-id="x36-3"]'); pg.wait_for_timeout(700)
    ok('row opens 45.3', pg.evaluate('location.hash').endswith('/x36-3'), pg.evaluate('location.hash'))
    # survives reload and returning Home
    pg.reload(); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    pg.evaluate("location.hash=''"); pg.wait_for_timeout(500)
    ok('ccrn kept after reload', pg.get_attribute('.lvlpick button[data-v="ccrn"]', 'aria-pressed') == 'true' and pg.evaluate(NUMS) == '45.1 45.3 47 46 48')
    # Aa panel row is in sync and changes Home behind it
    pg.click('#setBtn'); pg.wait_for_timeout(250)
    ok('Aa row shows CCRN prep', pg.get_attribute('#settings .seg[data-key="level"] button[data-v="ccrn"]', 'aria-pressed') == 'true')
    pg.click('#settings .seg[data-key="level"] button[data-v="experienced"]'); pg.wait_for_timeout(250)
    ok('Aa change updates Home', pg.evaluate(NUMS).startswith('49 50'), pg.evaluate(NUMS))
    ok('Aa row wraps inside the panel', pg.evaluate("(()=>{const s=document.querySelector('#settings .seg[data-key=level]').getBoundingClientRect();return s.right<=window.innerWidth+1})()"))
    pg.click('#setReset'); pg.wait_for_timeout(250)
    ok('Reset returns to All', pg.locator('.home .lvllist').count() == 0 and pg.get_attribute('.lvlpick button[data-v="all"]', 'aria-pressed') == 'true')
    pg.click('#setClose'); pg.wait_for_timeout(200)
    # pins: shelf keeps its level position when created while on Home
    pg.click('.lvlpick button[data-v="experienced"]'); pg.wait_for_timeout(200)
    pg.evaluate("localStorage.setItem('bref.pins', JSON.stringify([{id:'s20',t:Date.now()}]))"); pg.reload(); pg.wait_for_timeout(800)
    if pg.is_visible('#discOk'): pg.click('#discOk'); pg.wait_for_timeout(400); pg.is_visible('#tourSkip') and pg.click('#tourSkip')
    ok('experienced with pins: tools, shelf, list, pearl', pg.evaluate(ORDER) == 'lvlpick,hometools,shelf,lvllist,homeextra', pg.evaluate(ORDER))
    pg.click('.lvlpick button[data-v="newgrad"]'); pg.wait_for_timeout(200)
    ok('newgrad with pins: shelf last', pg.evaluate(ORDER) == 'lvlpick,lvllist,homeextra,hometools,shelf', pg.evaluate(ORDER))
    pg.evaluate("window.scrollTo(0, 300)"); pg.wait_for_timeout(100); y0 = pg.evaluate('window.scrollY')
    pg.click('.lvlpick button[data-v="ccrn"]'); pg.wait_for_timeout(200)
    ok('switching level does not jump to the top', y0 > 0 and pg.evaluate('window.scrollY') == y0, '%s -> %s' % (y0, pg.evaluate('window.scrollY')))
    # Home layout at 390 px in four themes, each level
    themes = [('light', "document.documentElement.removeAttribute('data-theme');document.documentElement.removeAttribute('data-tone')"),
              ('sepia', "document.documentElement.setAttribute('data-theme','sepia');document.documentElement.removeAttribute('data-tone')"),
              ('night', "document.documentElement.setAttribute('data-theme','dark');document.documentElement.setAttribute('data-tone','night')"),
              ('lowvision', "document.documentElement.setAttribute('data-theme','lowvision');document.documentElement.removeAttribute('data-tone')")]
    for name, js in themes:
        for lv in ['all', 'newgrad', 'experienced', 'ccrn']:
            pg.click('.lvlpick button[data-v="%s"]' % lv); pg.wait_for_timeout(150); pg.evaluate(js); pg.wait_for_timeout(100)
            ow = pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
            ok('no overflow %s %s' % (name, lv), ow)
        pg.click('.lvlpick button[data-v="experienced"]'); pg.wait_for_timeout(150); pg.evaluate(js)
        pg.evaluate("document.querySelector('.lvlpick').scrollIntoView({block:'start'})"); pg.wait_for_timeout(150)
        pg.screenshot(path='/home/claude/tests/f6_%s.png' % name)
    # chooser buttons stay on screen and readable in low vision
    ok('low vision pressed button readable', pg.evaluate("getComputedStyle(document.querySelector('.lvlpick button[aria-pressed=true]')).color") != pg.evaluate("getComputedStyle(document.querySelector('.lvlpick button[aria-pressed=true]')).backgroundColor"))
    ok('no console errors', not errs, '; '.join(errs[:3]))
    b.close()
fails = [n for n, c in res if not c]
print('%d/%d PASS' % (len(res) - len(fails), len(res)) + ('' if not fails else ' FAILED: ' + ', '.join(fails)))
