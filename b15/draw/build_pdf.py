# All strip previews in one PDF, two to a page: python3 build_pdf.py out.html, then print out.html with Playwright.
import sys
PAGES = [('normal-sinus-rhythm', 'sinus-rhythms'), ('pac', 'mat'), ('atrial-fibrillation', 'atrial-flutter'), ('svt', 'focal-atrial-tachycardia'), ('wpw', 'pre-excited-af'),
         ('junctional-rhythm', 'av-block-2to1-high-grade'), ('av-blocks', 'pvcs'), ('monomorphic-vt', 'torsades'), ('r-on-t', 'arrest-rhythms'), ('idioventricular-aivr', 'tachy-brady-pause'),
         ('pacing', 'synchronized-cardioversion'), ('mi-leads', 'st-t-q-changes'), ('stemi-equivalents', 'sgarbossa'), ('potassium-ecg', 'pericarditis-stemi'), ('bundle-branch-blocks', 'brugada'), ('epsilon-wave', 'osborn-wave'), ('s1q3t3', 'electrical-alternans')]
WHERE = {'normal-sinus-rhythm': '22.1, 22.2', 'sinus-rhythms': '22.2', 'pac': '22.2', 'mat': '22.2, 22.36', 'atrial-fibrillation': '22.2, 22.35', 'atrial-flutter': '22.2, 22.36', 'svt': '22.2, 22.34, 22.37', 'wpw': '22.37',
         'junctional-rhythm': '22.2, 22.37', 'av-block-2to1-high-grade': '22.39', 'av-blocks': '22.2, 22.39', 'pvcs': '22.2, 22.38', 'monomorphic-vt': '22.2, 22.38', 'torsades': '22.2, 22.38', 'arrest-rhythms': '22.2',
         'idioventricular-aivr': '22.2, 22.38', 'pacing': '22.3, 22.40, 33.5', 'synchronized-cardioversion': '33.4', 'potassium-ecg': '27.7', 'pericarditis-stemi': '23.8, 23.19',
         'focal-atrial-tachycardia': '22.36, 22.37', 'pre-excited-af': '22.34, 22.37', 'r-on-t': '22.33, 22.38', 'tachy-brady-pause': '22.39', 'mi-leads': '22.10', 'st-t-q-changes': '22.1, 22.12, 22.43',
         'stemi-equivalents': '22.10, 22.43', 'sgarbossa': '22.43', 'bundle-branch-blocks': '22.33, 22.39, 22.43', 'brugada': '22.43, 22.54', 'epsilon-wave': '23.11', 'osborn-wave': '46.6', 's1q3t3': '22.29', 'electrical-alternans': '22.28, 23.9, 23.20'}
css = '@page{size:letter;margin:.45in}body{margin:0;font:10pt Helvetica,Arial,sans-serif;color:#234a63}section{break-after:page}section:last-child{break-after:auto}.r{display:flex;gap:.3in;align-items:flex-start}.r>div{flex:0 0 3.65in}.w{font-size:9.5pt;color:#4a5560;margin:0 0 4pt}h1{font-size:13pt;margin:0 0 10pt}'
body = ''.join('<section><h1>Bedside Ref rhythm strips: previews, not in the app yet <span style="float:right;font-weight:400;font-size:10pt">Page %d of %d</span></h1><div class="r">%s</div></section>' % (i + 1, len(PAGES),
       ''.join('<div><p class="w">Goes in section %s</p>%s</div>' % (WHERE[n], open(n + '.svg').read()) for n in pg)) for i, pg in enumerate(PAGES))
open(sys.argv[1], 'w').write('<!doctype html><html lang="en"><meta charset="utf-8"><title>Bedside Ref Rhythm Strip Previews</title><style>%s</style>%s</html>' % (css, body))
