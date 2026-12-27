"""Unseen plants for REV-SKILLS-UNJUDGED-LINES-1325: class spellings the
builder's probe did not contain (joined 'right-way', case 'Right Way')
on the judged row, temp round2 copy, live files untouched."""
import json, os, shutil, subprocess, sys, tempfile
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')

for spelling in ['right-way', 'Right Way']:
    tmp = tempfile.mkdtemp(prefix='rev-skills-plant-')
    r2 = os.path.join(tmp, 'round2')
    shutil.copytree(os.path.join(OPS, 'skills-audit', 'round2'), r2)
    mine = os.path.join(r2, 'judgments', 'skills-unjudged-lines-1325.jsonl')
    rows = [json.loads(l) for l in open(mine) if l.strip()]
    rows[0]['class'] = spelling
    with open(mine, 'w') as f:
        for r in rows:
            f.write(json.dumps(r) + '\n')
    env = dict(os.environ, SKILLS_AUDIT_R2=r2,
               SKILLS_AUDIT_OUT=os.path.join(tmp, 'out.md'))
    p = subprocess.run([sys.executable, 'skills-audit/table.py'], cwd=OPS,
                       env=env, capture_output=True, text=True)
    out = p.stdout + p.stderr
    named = [l for l in out.splitlines() if spelling in l]
    print('plant class', repr(spelling), 'table rc', p.returncode)
    for l in named[:2]:
        print(' ', l.strip()[:160])
    shutil.rmtree(tmp)
