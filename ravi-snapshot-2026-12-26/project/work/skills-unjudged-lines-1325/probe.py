"""Known-bad probe: a judgment written without reading the line's source
must be caught. Three plants on temp copies (live files untouched):
1. round-1 default reason -> table.py refuses by name.
2. same reason reused on 3 items -> table.py refuses by name.
3. line citing a job id absent from the register -> judge.py refuses."""
import json, os, shutil, subprocess, sys, tempfile
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge as J

tmp = tempfile.mkdtemp(prefix='skills-probe-')
r2 = os.path.join(tmp, 'round2'); shutil.copytree(os.path.join(OPS, 'skills-audit', 'round2'), r2)
# remove my own judgments so plants are the only change vs a known state
mine = os.path.join(r2, 'judgments', 'skills-unjudged-lines-1325.jsonl')
if os.path.exists(mine):
    os.remove(mine)
rows = [r for r in json.load(open(os.path.join(HERE, 'census.json'))) if r['kind'] != 'pre-stale']
env = dict(os.environ, SKILLS_AUDIT_R2=r2, SKILLS_AUDIT_OUT=os.path.join(tmp, 'out.md'))

def run_table():
    p = subprocess.run([sys.executable, 'skills-audit/table.py'], cwd=OPS,
                       env=env, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

# plant 1+2: default reason on one item, identical reason on three others
plants = [{'skill': rows[0]['skill'], 'sha': rows[0]['sha'], 'set': 'live-new',
           'line': rows[0]['line'], 'class': 'right way',
           'reason': "Hadi's standard, current and not contradicted by anything newer at all",
           'fix': '', 'by': 'PROBE'}]
# scope may hold <4 rows: reuse the planted reason on 3 already-judged
# items in the temp copy instead
import glob
planted = 'generic planted reason reused across several unrelated skill items here'
done = 0
for jf in sorted(glob.glob(os.path.join(r2, 'judgments', '*.jsonl'))):
    entries = [json.loads(l) for l in open(jf) if l.strip()]
    for e in entries:
        if done < 3 and e.get('reason') != planted:
            e['reason'] = planted; done += 1
    with open(jf, 'w') as f:
        for e in entries:
            f.write(json.dumps(e) + '\n')
    if done >= 3:
        break
print('reused-reason plants written', done)
with open(os.path.join(r2, 'judgments', 'probe.jsonl'), 'w') as f:
    for p in plants:
        f.write(json.dumps(p) + '\n')
rc, out = run_table()
print('plant default+reused: table rc', rc)
print('default reason named:', 'round-1 keyword default' in out)
print('reused reason named:', 'reason reused on 3 items' in out)

# plant 3: ghost citation refused by judge source check
ghost = dict(rows[0]); ghost['cited'] = []; ghost['ghost'] = ['REV-NO-SUCH-JOB-999']
saved = J.rows; J.rows = [ghost]
rc3 = J.main(); J.rows = saved
print('plant ghost citation: judge rc', rc3)
ok = rc == 1 and 'round-1 keyword default' in out and 'reason reused on 3 items' in out and rc3 == 1
print('KNOWN-BAD PASS' if ok else 'KNOWN-BAD FAIL')
shutil.rmtree(tmp)
sys.exit(0 if ok else 1)
