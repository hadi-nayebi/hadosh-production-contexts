"""REV-SYS-CLAIMPROOF-QUALITY-U3-3 probe."""
import sys, json, ast, collections, subprocess, re
OPS='/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops'
sys.path.insert(0, OPS); sys.path.insert(0, OPS+'/scratch/claimproof-quality-u3-2')
import cpq_enum as C
d=json.load(open(OPS+'/jobs.json')); J={j['id']:j for j in d['jobs']}
out=[]
def P(*a): s=' '.join(map(str,a)); print(s); out.append(s)
# 1. finished_at forms across live register
types=collections.Counter(type(j.get('finished_at')).__name__ for j in d['jobs'])
P('1 finished_at types (all jobs):', dict(types))
ref=[j for j in d['jobs'] if C.gave_verdict(j)]
errs=[]
for j in ref:
    try: C.finished_ts(j)
    except C.FinishedAtError as e: errs.append(str(e))
P('1 review finished_at refusals:', len(errs), errs[:3])
# 2. silent drop path: review, no finished_at, no verdict on entry, but target carries a verdict reviewed_by it
silent=[]
for j in ref:
    if j.get('finished_at') is None and C.verdict(j) is None:
        tg=[J.get(t) for t in (j.get('reviews') or []) if J.get(t)]
        tv=[(t['id'],t.get('method_verdict'),t.get('reviewed_by'),t.get('finished_at')) for t in tg if t.get('method_verdict')]
        silent.append((j['id'],j['status'],tv))
P('2 reviews dropped silently by in_window (no finished_at, no own verdict):', len(silent))
for s in silent: P('   ',s)
# reviews with finished_at in window but verdict only on target
win=[]
for j in ref:
    try: t=C.finished_ts(j)
    except C.FinishedAtError: continue
    if t and C.W0.timestamp()<=t<=C.W1.timestamp() and C.verdict(j) is None: win.append(j['id'])
P('2b in-window reviews with no own verdict:', win)
# 3. pre-snapshot: absent-time reviews whose verdict changed since 11:59 snapshot
snap=C._pre_snapshot(); changed=[]
for j in ref:
    if j.get('finished_at') is None and C.verdict(j):
        sv=C.verdict(snap.get(j['id'],{})) if j['id'] in snap else None
        if sv is None or sv.split()[0]!=C.verdict(j).split()[0]: changed.append((j['id'],sv and sv[:20],C.verdict(j)[:20]))
P('3 absent-time verdict reviews whose verdict word differs from 11:59 snapshot:', changed)
# 4. G2 scope rule applied to the counted G2 catches: do the read sites reach a loader literal in-module?
def loaders(path):
    src=open(path).read(); t=ast.parse(src)
    lits=[n.args[0].value for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'id',None)=='open' and n.args and isinstance(n.args[0],ast.Constant)]
    return lits
K='/home/hatch/workspace/projects/section-zero-blender/'
for f in [K+'unit3-build/kit-staging/arrow_seat.py',K+'unit3-build/kit-staging/world_sizing.py',OPS+'/render_policy.py',OPS+'/drift_check.py',OPS+'/redo_chain.py',K+'draft/draft_core.py']:
    P('4 open() path literals in', f.split('/')[-1], ':', loaders(f)[:6])
g2=[h for h in C.HOLES if h[3] and C.checks_of(h)&{'G2','G2b'}]
P('4 holes counted caught via G2/G2b:', len(g2))
for h in g2: P('   ',h[0],h[1][:60],'|',h[4][:70])
open('probe.log','w').write('\n'.join(out)+'\n')
