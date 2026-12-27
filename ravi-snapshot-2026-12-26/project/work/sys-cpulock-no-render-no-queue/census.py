"""Caller census for SYS-CPULOCK-NO-RENDER-NO-QUEUE. Run from PROJ:
python3 work/sys-cpulock-no-render-no-queue/census.py
Every cpulock caller class: wrapper run-lines (skills, cron bodies, script
docstrings), library acquire() callers, raw flock cpu.lock mentions (these
still queue always; cron bodies need Hadi's yes to edit), and register
overrun_cause queue waits in the measured window.
"""
import json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
WS = os.path.abspath(os.path.join(ROOT, '..', '..'))
OPS = os.path.join(WS, 'goals/section-zero-blender-film/hidden_files/ops')

TREES = [
    ('kit+draft scripts', [os.path.join(ROOT, 'kit'), os.path.join(ROOT, 'draft')]),
    ('ops code', [OPS]),
    ('cron bodies', [os.path.join(WS, 'goals/section-zero-blender-film/crons')]),
    ('skills', [os.path.join(WS, 'custom-skills')]),
]
WRAP = re.compile(r'render-slot/cpulock')
ACQUIRE = re.compile(r'cpulock\.acquire\(')
RAW = re.compile(r'flock\s+\S*cpu\.lock')


def files(dirs):
    for d in dirs:
        for base, sub, names in os.walk(d):
            sub[:] = [s for s in sub if s not in ('__pycache__', 'work', 'archive', 'scratch', 'sync', 'skills-audit', 'runs', 'snapshots')]
            if os.path.basename(base) in ('roles',) and 'ops' in base:
                pass
            for n in names:
                if n.endswith(('.py', '.sh', '.md')):
                    yield os.path.join(base, n)


for label, dirs in TREES:
    wrap = acq = raw = 0
    raw_files = []
    for f in files(dirs):
        if '/work/' in f or 'test_' in os.path.basename(f) or os.path.basename(f).startswith('REV-'):
            continue
        try:
            text = open(f, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        wrap += len(WRAP.findall(text))
        acq += len(ACQUIRE.findall(text))
        r = len(RAW.findall(text))
        raw += r
        if r:
            raw_files.append(os.path.relpath(f, WS))
    print('%s: wrapper mentions %d, library acquire calls %d, raw flock cpu.lock %d'
          % (label, wrap, acq, raw))
    for f in sorted(set(raw_files)):
        print('  raw flock in %s' % f)

jobs = json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']
win = [j for j in jobs if 'cpulock' in str(j.get('overrun_cause', '')).lower()
       or 'cpu.lock' in str(j.get('overrun_cause', '')).lower()
       or 'queue' in str(j.get('overrun_cause', '')).lower()]
print('register jobs whose overrun_cause names cpulock/cpu.lock/queue: %d' % len(win))
for j in win:
    print('  %s est %s' % (j['id'], j.get('est_min')))
