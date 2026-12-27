#!/usr/bin/env python3
"""Reviewer unseen plant: class spellings the builder never planted.
'Right Way' (case variant) and 'right_way' (joined) on temp copies must
be refused by name by table.py; live files untouched."""
import json, os, shutil, subprocess, sys, tempfile
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
tmp = tempfile.mkdtemp(prefix='rev-skills-plant-')
r2 = os.path.join(tmp, 'round2')
shutil.copytree(os.path.join(OPS, 'skills-audit', 'round2'), r2)
mine = os.path.join(r2, 'judgments', 'skills-unjudged-lines-1319.jsonl')
rows = [json.loads(l) for l in open(mine) if l.strip()]
os.remove(mine)
plants = []
for row, cls in zip(rows[:2], ['Right Way', 'right_way']):
    p = dict(row); p['class'] = cls; p['by'] = 'REV-PLANT'
    plants.append(p)
with open(os.path.join(r2, 'judgments', 'rev-plant.jsonl'), 'w') as f:
    for p in plants:
        f.write(json.dumps(p) + '\n')
env = dict(os.environ, SKILLS_AUDIT_R2=r2, SKILLS_AUDIT_OUT=os.path.join(tmp, 'out.md'))
p = subprocess.run([sys.executable, 'skills-audit/table.py'], cwd=OPS,
                   env=env, capture_output=True, text=True)
out = p.stdout + p.stderr
print('plant class variants: table rc', p.returncode)
for line in out.splitlines():
    if 'Right Way' in line or 'right_way' in line or 'PROBLEMS' in line:
        print(line)
print('case variant named:', 'Right Way' in out)
print('joined variant named:', 'right_way' in out)
shutil.rmtree(tmp)
