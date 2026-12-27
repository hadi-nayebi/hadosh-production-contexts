"""Live U2/U3 chunks: required_problem + source_span under the new film_gate vs the backed-up old film_gate (same
PROJECT, read-only). Prints one line per (unit, chunk, check) and a final SAME/DIFF count."""
import os, sys, json, types, glob
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
def load(src, name):
    m = types.ModuleType(name); m.__file__ = os.path.join(P, 'draft', 'film_gate.py')
    exec(compile(open(src).read(), m.__file__, 'exec'), m.__dict__); return m
new = load(os.path.join(P, 'draft/film_gate.py'), 'fg_new')
old = load(os.path.join(P, 'work/u4-filmgate-retime/backup/film_gate.py'), 'fg_old')
same = diff = 0
for fc in sorted(glob.glob(os.path.join(P, 'draft/u*/c*/film-checks.json'))):
    d = os.path.dirname(fc); unit, chunk = d.split('/')[-2:]
    checks = json.load(open(fc)).get('checks', {})
    for name in ('draft-frames', 'every-frame-compare'):
        if name not in checks: continue
        a = old.required_problem(name, checks[name], unit, chunk); b = new.required_problem(name, checks[name], unit, chunk)
        ok = a == b; same += ok; diff += not ok
        print(unit, chunk, name, 'SAME' if ok else 'DIFF', repr(b)[:100])
print('SAME %d DIFF %d' % (same, diff))
