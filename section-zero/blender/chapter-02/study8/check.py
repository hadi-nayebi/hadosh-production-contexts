"""Read-only preflight for the house passage. Run python study8/check.py at chapter-02.
Requires NumPy and the existing R6, R4 and motion sources. No Blender import."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / n) for n in ('material-r6', 'house-r4', '', 'r2')]
import map6 as m

names = m.D.HOMES
def ids(*words):
    return [names.index(w) for w in words]

def mean(x, *words):
    return x[ids(*words)].mean(axis=0)

def angle(a, b):
    cosine = (a @ b) / np.linalg.norm(a) / np.linalg.norm(b)
    return np.degrees(np.arccos(np.clip(cosine, -1, 1)))

def first_neighbors(x, examples, count):
    center = mean(x, *examples)
    pool = [w for w in names if w not in examples]
    by_distance = sorted(pool, key=lambda w: np.linalg.norm(x[names.index(w)] - center))
    by_angle = sorted(pool, key=lambda w: angle(x[names.index(w)], center))
    return (by_distance[:count], by_angle[:count])

# The existing story order is illustrative, not a calendar of actual buildings.
# Choose a contemporary villa in this telling. No material score enters either view.
records = m.motion.M['dwellings']['examples']
era = np.array([records[w][0] for w in names], dtype=float)
villa, cabin = ids('villa', 'cabin')
era[villa] = era[cabin]
floor = m.D.START[:, 1]
opening = m.D.standardize(np.column_stack((np.log(floor), era)))
assert np.array_equal(opening[villa], opening[cabin])
assert len(np.unique(opening, axis=0)) == len(names) - 1 == 11
assert floor[names.index('hut')] < floor[names.index('palace')]
assert np.allclose(opening.mean(axis=0), 0)
assert np.allclose(m.B.T @ m.B, np.eye(3), atol=1e-6)
assert np.allclose(m.rot @ m.rot.T, np.eye(3))
assert np.allclose(m.pos.mean(axis=0), m.motion.H)
assert np.linalg.norm(m.local[cabin] - m.local[villa]) > .06
assert np.allclose(m.pos, m.local @ m.B.T + m.motion.H)
assert set(m.D.GROUPS['wood']) == {'cabin','hut','cottage','bungalow'}
assert set(m.D.GROUPS['brick']) == {'villa','high-rise','townhouse','mansion'}
assert set(m.D.GROUPS['stone']) == {'cave','castle','fortress','palace'}
out = {}
for label, x in [('wall measurements', m.X), ('chapter space', m.pos - m.motion.H)]:
    assert np.allclose(x.mean(axis=0), 0)
    assert first_neighbors(x, ['villa'], 1)[0] == ['high-rise']
    assert 'castle' in first_neighbors(x, ['cave'], 3)[0]
    brick = ['villa', 'high-rise', 'townhouse']
    wood = ['cabin','hut']
    assert all(v == ['mansion'] for v in first_neighbors(x, brick, 1))
    assert all(set(v) == {'cottage','bungalow'} for v in first_neighbors(x, wood, 2))
    p = mean(x, *brick)
    q = mean(x, *wood)
    assert np.linalg.norm(x[names.index('mansion')]) > np.linalg.norm(p)
    assert x[names.index('mansion')] @ p > p @ p
    turns = {}
    for name, step in [('brick', p), ('wood', q)]:
        endpoint = mean(x, *m.D.GROUPS[name])
        turns[name] = round(float(angle(step, endpoint)), 3)
        assert turns[name] < 5
        if label == 'chapter space':
            assert np.allclose(m.motion.H + endpoint, m.dest[name])
    out[label] = turns
assert out['chapter space']['wood'] < 0.5
assert out['chapter space']['brick'] < 4
print(json.dumps(out, indent=2))
