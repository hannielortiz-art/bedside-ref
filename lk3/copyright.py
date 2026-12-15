import sys
R_INDEX = [
 ("&copy; 2026 Hanniel G. Ortiz &middot; <a", "&copy; 2026 Vantage Infusions, LLC &middot; <a", 2),
 ('<p class="tiny">&copy; 2026 Hanniel G. Ortiz. Licensed under', '<p class="tiny">&copy; 2026 Vantage Infusions, LLC. Licensed under', 1),
 ("<h3>10. Copyright</h3>\n<p>&copy; 2026 Hanniel G. Ortiz. The original content of the app (its text, tables, diagrams, waveforms, and illustrations, to the extent the author holds rights in them)",
  "<h3>10. Copyright</h3>\n<p>Copyright &copy; 2026 Vantage Infusions, LLC. Written by Hanniel G. Ortiz. The original content of the app (its text, tables, diagrams, waveforms, and illustrations, to the extent the owner holds rights in them)", 1),
 ("in any medium, if you credit Hanniel G. Ortiz, link to the license", "in any medium, if you credit Bedside Ref by Hanniel G. Ortiz, Vantage Infusions, LLC, link to the license", 1),
]
R_LIC = [
 ("Copyright (c) 2026 Hanniel G. Ortiz", "Copyright (c) 2026 Vantage Infusions, LLC", 1),
 ("to the extent the author holds rights in them", "to the extent the owner holds rights in them", 1),
 ("- credit Hanniel G. Ortiz,", "- credit Bedside Ref by Hanniel G. Ortiz, Vantage Infusions, LLC,", 1),
]
def run(path, R):
    s = open(path, encoding='utf-8').read()
    for a, b, n in R:
        c = s.count(a)
        if c != n: sys.exit('%s: expected %d of %r, found %d' % (path, n, a[:60], c))
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        run(p, R_LIC if p.endswith('LICENSE.md') else R_INDEX)
