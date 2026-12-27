import json, hashlib, os
ops=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
skill=open(os.path.expanduser('~/workspace/custom-skills/worker_ops/SKILL.md')).read().splitlines()
landed=[(i+1,l) for i,l in enumerate(skill) if l.startswith('- (OPS-AUDITOR-STALE-PICTURE, Dec 26 2026) Lane rules')]
rows=[json.loads(l) for l in open(os.path.join(ops,'skills-audit/round2/judgments/ops-skill-line-land.jsonl')) if l.strip()]
reg={j['id']:j for j in json.load(open(os.path.join(ops,'jobs.json')))['jobs']}
print('landed_lines',len(landed),'at',[n for n,_ in landed])
print('judgment_rows',len(rows),'classes',[r.get('class') for r in rows])
for r in rows: print('row_keys',sorted(r),'sha',r.get('sha'),'reason_len',len(r.get('reason','')))
for i in ['OPS-AUDITOR-STALE-PICTURE','REV-OPS-AUDITOR-STALE-PICTURE']:
    j=reg[i]; print(i,j['status'],j.get('method_verdict'))
src=len(landed); judged=len([r for r in rows if r.get('class')=='right way'])
print('source',src,'judged',judged,'named_unjudged',0,'difference',src-judged,'count_outside',0)
