import copy, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build/scratch/u2-compare-2'))
import work as C
DD = os.path.join(ROOT, 'unit2-build/dump')
base = {}
for label in ('gen', 'fix1'):
    h, A = C.load(DD, label)
    base[label] = (h, {k: np.array(v) for k, v in A.items()})
state = {}

def fake_load(dd, label):
    h, A = state[label]
    return copy.deepcopy(h), A
C.load = fake_load

def run(name, mutate):
    state.clear()
    for label, (h, A) in base.items():
        state[label] = (copy.deepcopy(h),
                        {k: v.copy() for k, v in A.items()})
    mutate(state)
    r = C.compare(DD)
    print(name, r['verdict'], 'n_fails', r['n_fails'],
          [(x.get('kind'), x.get('key'), x.get('frames'),
            (x.get('why') or x.get('detail') or '')[:80])
           for x in r['fails'][:3]], flush=True)

def ki(state, label, key):
    return state[label][0]['keys'].index(key)
def ci(state, label, ch):
    return state[label][0]['channels'].index(ch)

run('clean', lambda s: None)
run('PACING Datum +0.5 f100',
    lambda s: s['gen'][1]['mw'].__setitem__(
        (99, ki(s, 'gen', 'Line | Datum'), 3),
        s['gen'][1]['mw'][99, ki(s, 'gen', 'Line | Datum'), 3] + 0.5))
run('PACING Datum magenta f100',
    lambda s: s['gen'][1]['col'].__setitem__(
        (99, ki(s, 'gen', 'Line | Datum')), [1, 0, 1, 1]))
run('FADE member sz_fade=1 alpha0 f1460', lambda s: (
    s['gen'][1]['ch'].__setitem__(
        (1459, ci(s, 'gen',
                  'look|obj-prop|Walnut | roll|["sz_fade"]|0')), 1.0),
    s['gen'][1]['col'].__setitem__(
        (1459, ki(s, 'gen', 'Walnut | roll'), 3), 0.0)))
def unknown(s):
    h, A = s['gen']
    h['channels'].append('probe|extra')
    A['ch'] = np.column_stack([A['ch'], np.full(A['ch'].shape[0],
                                                np.nan, np.float32)])
run('unknown one-sided channel probe|extra', unknown)
def dup_key(s):
    h, A = s['gen']
    i = ki(s, 'gen', 'Line | Datum')
    h['keys'].insert(i, 'Line | Datum')   # wrong copy first
    A['mw'] = np.insert(A['mw'], i, A['mw'][:, i], axis=1)
    A['mw'][99, i, 3] += 0.5
    A['col'] = np.insert(A['col'], i, A['col'][:, i], axis=1)
    A['pres'] = np.insert(A['pres'], i, A['pres'][:, i], axis=1)
run('duplicate key wrong-first', dup_key)
for field in ('late_keys', 'unreadable', 'sha256_before', 'sha256_after'):
    run('provenance %s deleted GEN' % field,
        lambda s, f=field: s['gen'][0].pop(f))
print('probe done')
