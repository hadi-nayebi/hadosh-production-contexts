import collections, json, os, re, shutil, subprocess, sys, tempfile
OPS=os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
rows=[json.loads(l) for l in open(os.path.join(OPS,'skills-audit/round2/judgments/skills-unjudged-lines-1309.jsonl'))]
reg={j['id']:j for j in json.load(open(os.path.join(OPS,'jobs.json')))['jobs']}
print('judgments',len(rows),'by_skill',dict(collections.Counter(r['skill'] for r in rows)))
print('classes',dict(collections.Counter(r['class'] for r in rows)))
print('class_count_outside',sum(1 for r in rows if r['class'] not in ('right way','shortcut','outdated','duplicate')))
print('sha_unique',len({r['sha'] for r in rows}))
print('reason_reuse_max',max(collections.Counter(r['reason'] for r in rows).values()))
bad=0
for r in rows:
    m=re.search(r'citing ([A-Z0-9-]+) \(([^,]+), ([^)]+)\)',r['reason'])
    j=reg.get(m.group(1)) if m else None
    ok=bool(j) and j['status']==m.group(2) and (j.get('method_verdict') or '')==m.group(3)
    print(r['skill'],r['line'],'cited',m.group(1) if m else None,'register_match',ok)
    bad+=0 if ok else 1
print('cited_mismatch',bad)
print('source_count',len(rows),'judged_count',len(rows)-bad,'named_unjudged_count',0,'difference',bad)
# unseen plant: hyphenated class spelling on a temp copy
tmp=tempfile.mkdtemp(prefix='rev-skills-')
r2=os.path.join(tmp,'round2'); shutil.copytree(os.path.join(OPS,'skills-audit','round2'),r2)
p=os.path.join(r2,'judgments','skills-unjudged-lines-1309.jsonl')
plant=[json.loads(l) for l in open(p)]; plant[0]['class']='right-way'
open(p,'w').write('\n'.join(json.dumps(x) for x in plant)+'\n')
env=dict(os.environ,SKILLS_AUDIT_R2=r2,SKILLS_AUDIT_OUT=os.path.join(tmp,'out.md'))
q=subprocess.run([sys.executable,'skills-audit/table.py'],cwd=OPS,env=env,capture_output=True,text=True)
print('plant class right-way: table rc',q.returncode,'named',"'right-way'" in q.stdout+q.stderr)
shutil.rmtree(tmp)
