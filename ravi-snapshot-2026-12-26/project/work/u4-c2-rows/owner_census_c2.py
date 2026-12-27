"""Rule 13 census for C2: every requirement entry in unit4-build/spec-c2-fill.json has exactly one owner, the owner is a live job,
and that job's task names the row id. cwd PROJ: python3 work/u4-c2-rows/owner_census_c2.py [--plant]"""
import json, os, re, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
fill = json.load(open(os.path.join(PROJ, 'unit4-build/spec-c2-fill.json')))
jobs = json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']
live = {j['id']: json.dumps(j) for j in jobs if j.get('status') not in ('done', 'superseded')}
reqs = [(e['row'], e['value']['owner']) for e in fill['entries'] if e['op'] == 'requirement']
if len(sys.argv) > 1 and sys.argv[1] == '--plant':
    reqs.append(('PLANT-C2', 'U4-GEN-C2 or U4-GEN-C1'))
gaps = 0
for row, owner in reqs:
    single = bool(re.fullmatch(r'U4-[A-Z0-9-]+', owner))
    named = single and owner in live and re.search(r'(?<![A-Z0-9-])' + re.escape(row) + r'(?![0-9])', live[owner])
    ok = bool(single and named)
    gaps += not ok
    print(('OK  ' if ok else 'GAP ') + row, '| owner', owner, '| single', single, '| live', owner in live, '| task names row', bool(named))
print('C2 requirement rows without a single live owner whose task names them:', gaps)
sys.exit(1 if gaps else 0)
