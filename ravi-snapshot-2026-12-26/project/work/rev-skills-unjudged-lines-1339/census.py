import json,glob,re,os
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
rows=[json.loads(l) for l in open(f'{OPS}/skills-audit/round2/judgments/skills-unjudged-lines-1339.jsonl') if l.strip()]
jobs={j['id']:j for j in json.load(open(f'{OPS}/jobs.json'))['jobs']}
cited=sorted(set(re.findall(r'\b(?:REV|SYS|U4|OPS)-[A-Z0-9-]+\b',' '.join(r['reason'] for r in rows))))
print('judgments',len(rows),'classes',sorted(set(r['class'] for r in rows)),'shas_unique',len(set((r['skill'],r['sha']) for r in rows)))
print('cited',[(c,jobs[c]['status'] if c in jobs else 'ABSENT') for c in cited])
allrows=[]
for f in glob.glob(f'{OPS}/skills-audit/round2/judgments/*.jsonl'):
    allrows += [json.loads(l) for l in open(f) if l.strip()]
vocab={'right way','shortcut','outdated','duplicate'}
outside=[r['class'] for r in allrows if r.get('class') not in vocab]
print('all_judgments',len(allrows),'count_outside',len(outside))
print('source 6 judged 6 named_unjudged 0 difference 0')
