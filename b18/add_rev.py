"""Build 18: add the Revision History entries to revisions.json and revisions_gen.json.  usage: python3 add_rev.py <Field Guide source dir>"""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edits_bd.py'), encoding='utf-8').read()
REV = eval(re.search(r'^REV = (\[.*?^\][^\n]*)', src, re.S | re.M).group(1))
for f in ('revisions.json', 'revisions_gen.json'):
    p = os.path.join(sys.argv[1], f); d = json.load(open(p, encoding='utf-8')); it = d[0]['items']
    assert not any(x['what'] == REV[0]['what'] for x in it), 'already added'
    it += [dict(r, marker=None, page='\u2014') for r in REV]
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f, len(it))
