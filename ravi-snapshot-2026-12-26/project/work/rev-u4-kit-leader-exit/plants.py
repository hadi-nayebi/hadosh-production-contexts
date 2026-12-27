#!/usr/bin/env python3
"""REV-U4-KIT-LEADER-EXIT unseen plants. Each plant = a text mutation of the LIVE kit/arrow_layer.py or
kit/leader_rig.py, loaded into sys.modules under the real name, then the builder's tests are run in a subprocess
(runpy) that sees the mutated module. A plant is CAUGHT when the test run exits non-zero. Plain Python, no Blender.
Prints one line per plant x test and a final count line."""
import os, subprocess, sys, json
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
K = os.path.join(PROJ, 'kit')

PLANTS = [
    ('P1 production branch never keys the exit (fade=None drops key_leader_exit)', 'arrow_layer',
     "            if 'exit' in req:\n                key_leader_exit(line, req['exit'])\n",
     "            pass\n"),
    ('P2 exit that never hides (hide_after=False)', 'arrow_layer',
     "'exit', hide_after=True, carriers=[line])", "'exit', hide_after=False, carriers=[line])"),
    ('P3 exit window off by the frame count (last = frames, not frame + frames)', 'arrow_layer',
     "ex['frame'], ex['frame'] + ex['frames'], 'exit'", "ex['frame'], ex['frame'] + ex['frames'] + 1, 'exit'"),
    ('P4 exit applied to the wrong leader (every leader gets the first declared exit)', 'leader_rig',
     "    ex = leader_exit(spec, lid, ent)\n    if ex is not None:",
     "    global _FIRST_EX\n    ex = leader_exit(spec, lid, ent) or globals().get('_FIRST_EX')\n    _FIRST_EX = ex\n    if ex is not None:"),
    ('P5 exit allowed to overlap the enter fade (frame >= enter end accepted)', 'leader_rig',
     "if ex['frame'] <= ent['frame'] + ent['frames']:", "if ex['frame'] < ent['frame'] + ent['frames']:"),
]
TESTS = ['kit/selftest_leader_fade.py', 'kit/test_arrow_layer.py', 'work/u4-kit-leader-exit/known_bad_probe.py']
RUNNER = r'''
import importlib.util, runpy, sys, types
K, mod, src, test = sys.argv[1:5]
sys.path.insert(0, K)
m = types.ModuleType(mod); m.__file__ = K + '/' + mod + '.py'
sys.modules[mod] = m
exec(compile(open(src).read(), m.__file__, 'exec'), m.__dict__)
sys.argv = [test]
runpy.run_path(test, run_name='__main__')
'''
out = []
caught_any = {}
for name, mod, old, new in PLANTS:
    text = open(os.path.join(K, mod + '.py')).read()
    assert text.count(old) == 1, (name, text.count(old))
    p = os.path.join(os.path.dirname(__file__), 'mut_%s_%s.py' % (name.split()[0], mod))
    open(p, 'w').write(text.replace(old, new))
    hits = []
    for t in TESTS:
        r = subprocess.run([sys.executable, '-c', RUNNER, K, mod, p, os.path.join(PROJ, t)], cwd=PROJ,
                           capture_output=True, text=True, timeout=900)
        fails = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith('FAIL') or 'Error' in l][:3]
        hits.append(r.returncode != 0)
        print('%s | %s | rc=%d %s' % (name.split()[0], t, r.returncode, ' || '.join(fails)[:300]))
    caught_any[name] = any(hits)
    os.remove(p)
for n, c in caught_any.items():
    print(('CAUGHT ' if c else 'MISSED ') + n)
print('PLANTS caught %d missed %d' % (sum(caught_any.values()), len(caught_any) - sum(caught_any.values())))
