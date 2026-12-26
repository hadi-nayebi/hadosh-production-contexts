#!/usr/bin/env python3
"""REV-SYS-VOCAB-CLOSE independent probe.

Own near-miss spellings (not copied from builder lists), live register,
drift classifier glued-letter ids.
"""
import copy, json, sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb, drift_check

fails = []
def check(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond:
        fails.append(name)

def reg(job):
    return {'jobs': [job], 'requests': []}

base = {'id': 'PROBE-1', 'status': 'scheduled', 'est_min': 5}

# --- accepted values ---
for t in ['build', 'ops', 'research', 'publish', 'review', 'research+build']:
    try:
        jobsdb.validate(reg(dict(base, type=t))); ok = True
    except Exception as e:
        ok = False; print('  ', e)
    check(f'type {t!r} accepted', ok)
for r in ['render', 'film_gate']:
    try:
        jobsdb.validate(reg(dict(base, type='build', admission_role=r))); ok = True
    except Exception as e:
        ok = False; print('  ', e)
    check(f'role {r!r} accepted', ok)
try:
    jobsdb.validate(reg(dict(base))); ok = True
except Exception:
    ok = False
check('absent type+role accepted', ok)

# --- refused: my own spellings ---
bad_types = ['Build', 'BUILD', 'build ', ' build', 'builds', 'buil', 'build+ops',
             'ops+build', 'research + build', 'research-build', 'review+build',
             'publishing', 'reserach', '', ' ', 'build\n', 'build\t', 'bui\u200bld',
             '\uff42uild', 'draft', 'test', 'banana', None, 7, True, 1.0,
             ['build'], {'t': 'build'}, b'build', 'build/ops', 'ops,build']
for t in bad_types:
    try:
        jobsdb.validate(reg(dict(base, type=t))); ok, msg = False, 'accepted!'
    except ValueError as e:
        msg = str(e); ok = 'PROBE-1' in msg and 'type' in msg
    except Exception as e:
        msg = f'{type(e).__name__}: {e}'; ok = False
    check(f'type {t!r} refused by name', ok, msg[:110])

bad_roles = ['Render', 'RENDER', 'renders', 'film gate', 'film__gate', 'film_gate ',
             ' film_gate', 'film-gate', 'film_gate_maybe', 'gate', 'film', '',
             'render+film_gate', 'film_gate\n', 'film\u200b_gate', None, 0, False,
             ['render'], b'render', 'pre-render', 'rendering']
for r in bad_roles:
    try:
        jobsdb.validate(reg(dict(base, type='build', admission_role=r))); ok, msg = False, 'accepted!'
    except ValueError as e:
        msg = str(e); ok = 'PROBE-1' in msg and 'admission_role' in msg
    except Exception as e:
        msg = f'{type(e).__name__}: {e}'; ok = False
    check(f'role {r!r} refused by name', ok, msg[:110])

# --- live register ---
d = json.load(open('/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json'))
try:
    jobsdb.validate(copy.deepcopy(d)); ok = True
except Exception as e:
    ok = False; print('  ', e)
from collections import Counter
tc = Counter(j.get('type', '<absent>') for j in d['jobs'])
rc = Counter(j.get('admission_role', '<absent>') for j in d['jobs'])
print('live jobs', len(d['jobs']), 'types', dict(tc), 'roles', dict(rc))
check('live register validates', ok)
check('live types within vocabulary', set(tc) <= set(jobsdb.TYPES) | {'<absent>'})
check('live roles within vocabulary', set(rc) <= set(jobsdb.ADMISSION_ROLES) | {'<absent>'})

# --- drift classifier: glued-letter near-miss ids decided 'neither' ---
cls = drift_check.classify_job if hasattr(drift_check, 'classify_job') else None
if cls is None:  # find the render/film_gate/neither classifier
    for name in dir(drift_check):
        obj = getattr(drift_check, name)
        if callable(obj):
            try:
                if obj({'id': 'RENDER-U3', 'type': 'build'}) == 'render':
                    cls = obj; print('classifier:', name); break
            except Exception:
                pass
check('classifier found', cls is not None)
if cls:
    for i in ['XU3-RENDER', 'GATE-U3-GENX', 'U3-RENDERX', 'GATEU3-GEN',
              'XGATE-U3-GEN', 'RENDER-U3X', 'GATE-U3-GEN-2X', 'UU3-RENDER']:
        got = cls({'id': i, 'type': 'build'})
        check(f'id {i} -> neither', got == 'neither', f'got {got!r}')
    # controls: real shapes still classify
    for i, want in [('RENDER-U3', 'render'), ('GATE-U3-GEN', 'film_gate')]:
        got = cls({'id': i, 'type': 'build'})
        check(f'id {i} -> {want}', got == want, f'got {got!r}')
    # marker near-misses with plain id + build type
    for r in ['film-gate', 'film_gate_maybe', 'film', 'FILM GATE']:
        got = cls({'id': 'PLAIN-1', 'type': 'build', 'admission_role': r})
        check(f'marker {r!r} -> neither', got == 'neither', f'got {got!r}')
    got = cls({'id': 'GATE-U3-GEN', 'type': 'draft'})
    check("gate id typed 'draft' -> neither", got == 'neither', f'got {got!r}')

print('FAILS:', fails if fails else 'none')
sys.exit(1 if fails else 0)
