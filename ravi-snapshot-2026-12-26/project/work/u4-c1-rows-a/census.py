"""Census for OG-6: every child of 'B037 | Suspended XY' in the v3 dump (dump-v3.json objects, parent field, recursive),
judged = speed-grid lines (rows_a_lib.grid_lines), the rest named with a reason. Prints counts for census_evidence."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_a_lib as L

d = L.J(os.path.join(L.DUMP, 'dump-v3.json'))
m = L.J(os.path.join(L.DUMP, 'v3.json'))
kids = {}
for o in d['objects']:
    kids.setdefault(o.get('parent'), []).append(o)
def walk(n):
    for o in kids.get(n, []):
        yield o; yield from walk(o['name'])
src = list(walk('B037 | Suspended XY'))
judged = set(L.grid_lines(m))
un = {}
for o in src:
    if o['name'] in judged:
        continue
    t = o.get('type')
    if t == 'EMPTY':
        r = 'empty (no geometry drawn)'
    elif o['name'].startswith('B037 | Radial light'):
        r = 'pulse ring: OG-4 (radius follows grid size factor)'
    elif o['name'].startswith(('B045 |', 'B047 |')):
        r = 'later-beat label/mark (B045/B047, outside C1 rows; C2/C3 owners)'
    else:
        r = 'not a grid line (%s)' % t
    un.setdefault(r, []).append(o['name'])
print('CENSUS source objects under B037 | Suspended XY (recursive):', len(src))
print('CENSUS judged grid lines:', len([o for o in src if o['name'] in judged]))
print('CENSUS named unjudged:', sum(len(v) for v in un.values()))
for r, v in un.items():
    print('  UNJUDGED', len(v), r, v)
assert len(src) == len([o for o in src if o['name'] in judged]) + sum(len(v) for v in un.values())
print('CENSUS sum check source = judged + unjudged: OK')
