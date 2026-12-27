import json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
PROJ=os.path.expanduser('~/workspace/projects/section-zero-blender')
jobs={j['id']:j for j in json.load(open(os.path.join(OPS,'jobs.json')))['jobs']}
jf=os.path.join(OPS,'skills-audit/round2/judgments/skills-unjudged-lines-2355.jsonl')
rows=[json.loads(l) for l in open(jf) if l.strip()]
print('judgments',len(rows),'classes',dict(Counter(r['class'] for r in rows)),
      'by',dict(Counter(r['by'] for r in rows)),'sets',dict(Counter(r['set'] for r in rows)))
print('reason reuse max',max(Counter(r['reason'] for r in rows).values()),
      'unique reasons',len(set(r['reason'] for r in rows)))
print('dup skill+sha',len(rows)-len({(r['skill'],r['sha']) for r in rows}))
cited=[]; ghost=[]; verdicts=Counter(); status_mismatch=0
for r in rows:
    m=re.search(r'citing ([A-Z0-9][A-Z0-9\-]+) \(([^,]+),',r['reason'])
    if m:
        cited.append(m.group(1))
        j=jobs.get(m.group(1))
        if not j: ghost.append(m.group(1))
        else:
            verdicts[j.get('method_verdict') or 'none']+=1
            if j.get('status')!=m.group(2): status_mismatch+=1
print('reasons citing a job',len(cited),'ghost cited',ghost,'cited verdicts now',dict(verdicts),
      'status changed since judgment',status_mismatch)
print('count_outside',len(ghost))
print('reasons no citation',sum(1 for r in rows if 'no job citation' in r['reason']))
# opening words still in live skill file?
skilldir=os.path.expanduser('~/workspace/custom-skills')
texts={}
for s in {r['skill'] for r in rows}:
    p=os.path.join(skilldir,s,'SKILL.md'); texts[s]=open(p).read() if os.path.exists(p) else ''
missing=[]
for r in rows:
    m=re.search(r'opening: "([^"]+)"',r['reason'])
    if m and ' '.join(m.group(1).split()[:6]) not in ' '.join(texts[r['skill']].split()):
        missing.append((r['skill'],r['line']))
print('openings not in live skill text',len(missing),missing[:8])
app=json.load(open(os.path.join(OPS,'skills-audit/round2/applied.json')))
mine=[a for a in app if isinstance(a,dict) and a.get('by')=='SKILLS-UNJUDGED-LINES-2355'] if isinstance(app,list) else []
print('applied type',type(app).__name__,'total',len(app),'mine by-field',len(mine))
if isinstance(app,list) and app: print('applied sample keys',sorted(app[-1].keys()) if isinstance(app[-1],dict) else app[-1])
# unseen plants on temp copy
tmp=tempfile.mkdtemp(prefix='rev-skills-'); r2=os.path.join(tmp,'round2')
shutil.copytree(os.path.join(OPS,'skills-audit/round2'),r2)
env=dict(os.environ,SKILLS_AUDIT_R2=r2,SKILLS_AUDIT_OUT=os.path.join(tmp,'out.md'))
def table():
    p=subprocess.run([sys.executable,'skills-audit/table.py'],cwd=OPS,env=env,capture_output=True,text=True)
    return p.returncode,p.stdout+p.stderr
base=rows[0]
plants=[
 ('class spelling right-way',dict(base,**{'class':'right-way','reason':'planted unseen class spelling reason unique words alpha bravo charlie delta'})),
 ('ghost sha item',dict(base,sha='0'*40,reason='planted ghost sha judgment reason unique words echo foxtrot golf hotel')),
 ('empty reason',dict(base,reason='')),
]
for name,plant in plants:
    with open(os.path.join(r2,'judgments','rev-probe.jsonl'),'w') as f: f.write(json.dumps(plant)+'\n')
    rc,out=table(); named=[l.strip() for l in out.splitlines() if 'PROBLEM' in l or 'rev-probe' in l or 'right-way' in l or 'reason' in l.lower()][:4]
    print('plant',name,'table rc',rc,named)
os.remove(os.path.join(r2,'judgments','rev-probe.jsonl'))
rc,out=table(); print('temp copy no plants rc',rc,[l for l in out.splitlines() if 'PROBLEMS' in l or 'live-new' in l])
shutil.rmtree(tmp)
