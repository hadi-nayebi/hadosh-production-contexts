"""REV-U4-SPEC-FILL: is every pending C1 row in spec/DECISIONS-APPLIED.json owned by exactly one live job whose task names it?"""
import json, re, os, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
d = json.load(open(os.path.join(PROJ, 'unit4-build/spec/DECISIONS-APPLIED.json')))
jobs = json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']
live = {j['id']: json.dumps(j) for j in jobs if j.get('status') not in ('done', 'superseded')}
plant = len(sys.argv) > 1 and sys.argv[1] == '--plant'
rows = dict(d['rows'])
if plant:   # unseen spelling: lower-case owner with underscore, a shape no builder row uses
    rows['PLANT-X'] = {'disposition': 'pending', 'what': 'x -> owner u4_gen_c1'}
outside = 0
for k, r in rows.items():
    if r['disposition'] != 'pending':
        continue
    m = re.search(r'owner (.*)$', r['what'])
    owners = re.findall(r'U4-[A-Z0-9-]+|LOCK-U3|ROUNDTRIP|coordinator', m.group(1)) if m else []
    single = len(set(owners)) == 1 and ' or ' not in (m.group(1) if m else '') and '/' not in (m.group(1) if m else '')
    named = [o for o in set(owners) if o in live and re.search(r'(?<![A-Z0-9-])' + re.escape(k) + r'(?![0-9])', live[o])]
    ok = single and bool(named)
    if not ok:
        outside += 1
    print(('OK  ' if ok else 'GAP ') + k, '| owners', sorted(set(owners)) or 'NONE', '| single', single, '| task names row', named)
print('pending rows without a single live owner whose task names them:', outside)
