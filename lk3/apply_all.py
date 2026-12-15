"""Apply the whole Dec 15 preview (LK3 Quick lookup, tap-to-define, section links, HIG1, and optionally the
copyright lines) to app sources or to a built index.html. Every step asserts exactly one match.
usage: python3 apply_all.py --css <app.css or index.html> --js <app.js or index.html> [--copyright <shell.html or index.html>]
(for a built index.html pass the same file to each flag)"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()
def one(s, a, what):
    c = s.count(a)
    if c != 1: sys.exit('%s: expected 1 match, found %d' % (what, c))
def css(path):
    s = open(path, encoding='utf-8').read()
    if 'HIG1 (Dec 15, 2026)' in s: sys.exit('css already applied: ' + path)
    add = rd('scale.css').rstrip('\n') + '\n' + rd('lk.css').rstrip('\n') + '\n' + rd('hig.css').rstrip('\n') + '\n'
    if path.endswith('.html'):
        one(s, '</style>', 'style end'); s = s.replace('</style>', add + '</style>')
    else:
        s = s.rstrip('\n') + '\n' + add
    open(path, 'w', encoding='utf-8').write(s); print('css ok', path)
def js(path):
    s = open(path, encoding='utf-8').read()
    if 'function addDefs' in s: sys.exit('js already applied: ' + path)
    a = s.index("    const row = (id, inner"); b = s.index("    if (!L.length) {", a)
    one(s, "    const row = (id, inner", 'drawLookup row'); 
    s = s[:a] + rd('newdraw.js').rstrip('\n') + '\n' + s[b:]
    one(s, "  function makeSection(i) {", 'makeSection'); s = s.replace("  function makeSection(i) {", rd('gdef.js').rstrip('\n') + '\n' + "  function makeSection(i) {")
    m = re.findall(r"\n(\s*)unitTags\(sec\);", s)
    if len(m) != 1: sys.exit('unitTags(sec): expected 1, found %d' % len(m))
    s = re.sub(r"\n(\s*)unitTags\(sec\);", lambda k: k.group(0) + "\n" + k.group(1) + "addDefs(sec, i);", s)
    open(path, 'w', encoding='utf-8').write(s)
    import hig_patch; hig_patch.run(path); print('js ok', path)
def cr(path):
    import copyright; copyright.run(path, copyright.R_INDEX)
if __name__ == '__main__':
    sys.path.insert(0, HERE); a = sys.argv[1:]
    for i in range(0, len(a), 2):
        {'--css': css, '--js': js, '--copyright': cr}[a[i]](a[i + 1])
