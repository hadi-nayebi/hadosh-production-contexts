"""Apply U2-FLIGHT-APEX-2 to live spec anim + intended-differences only.
Run under flock cpu.lock + spec file locks; re-reads inside the lock."""
import copy, fcntl, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import flight_apex as FA

spec = os.path.join(ROOT, 'unit2-build/spec')
locks = []
for n in ('anim.json', 'intended-differences.json'):
    f = open(os.path.join(spec, n + '.lock'), 'w')
    fcntl.flock(f, fcntl.LOCK_EX)
    locks.append(f)

anim = json.load(open(os.path.join(spec, 'anim.json')))
before = copy.deepcopy(anim)
changed = FA.apply_anim(anim)
again = copy.deepcopy(anim)
FA.apply_anim(again)
assert again == anim, 'apply_anim not idempotent on live anim'
# only flight movers' location/scale channels may differ
movers = {fl['owner'] for fl in FA.FLIGHTS}
movers |= {m['owner'] for fl in FA.FLIGHTS for m in fl.get('companions', [])}
diff = []
for a, b in zip(before['channels'], anim['channels']):
    if a != b:
        diff.append((b['owner'], b['path'], b['index']))
        assert b['owner'] in movers and b['path'] in ('location', 'scale'), diff[-1]
assert {k: v for k, v in before.items() if k != 'channels'} == \
       {k: v for k, v in anim.items() if k != 'channels'}
print('changed channels', len(changed), 'diff vs live', len(diff), sorted(set(d[0] for d in diff)))

intended = json.load(open(os.path.join(spec, 'intended-differences.json')))
entry = FA.intended_entry()
hits = [d for d in intended['differences'] if d['id'] == 'U2-FLIGHT-APEX']
assert len(hits) == 1
hits[0].clear(); hits[0].update(entry)

json.dump(anim, open(os.path.join(spec, 'anim.json'), 'w'), indent=1)
json.dump(intended, open(os.path.join(spec, 'intended-differences.json'), 'w'), indent=1)
print('APPLIED U2-FLIGHT-APEX-2 to live spec')
