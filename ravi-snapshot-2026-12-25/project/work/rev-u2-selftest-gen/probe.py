import copy, json, os, shutil, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import selftest_checks as ST

# A: U1 broken hide layer -- hide an object at a proof frame where reference shows it
S1 = ST._load(os.path.join(ROOT, 'unit1-build/spec'))
ok, ev = ST.chk_hide(S1); print('A0 U1 hide clean:', ok, ev['keyed'], ev['n_bad'])
S = copy.deepcopy(S1)
# find a hide object shown at a proof frame, extend its hidden_runs over that frame
import spec_eval as E
target = None
for nm, v in S['hide']['objects'].items():
    for f in S['proof_frames']:
        fr = S['ref']['per_frame'][str(f)]['objects'].get(nm)
        if fr and not fr.get('hide') and not E.in_runs(v['hidden_runs'], f):
            target = (nm, f); break
    if target: break
nm, f = target
S['hide']['objects'][nm]['hidden_runs'] = sorted(S['hide']['objects'][nm]['hidden_runs'] + [[f, f]])
try:
    ok, ev = ST.chk_hide(S); print('A U1 hide broken (%s hidden at shown frame %d):' % (nm, f), ok, ev['bad'][:2])
except AssertionError as e:
    print('A U1 hide broken (%s hidden at shown frame %d): raised' % (nm, f), e)

# B: U2 broken hide layer -- object in both objects and always_visible (overlap)
S2 = ST._load(os.path.join(ROOT, 'unit2-build/spec'))
ok, ev = ST.chk_hide(S2); print('B0 U2 hide clean:', ok, ev['keyed'], ev['n_bad'])
S = copy.deepcopy(S2)
victim = sorted(S['hide']['objects'])[0]
S['hide'].setdefault('always_visible', []).append(victim)
try:
    ok, ev = ST.chk_hide(S); print('B U2 hide overlap (%s):' % victim, ok, ev['bad'][:2])
except AssertionError as e:
    print('B U2 hide overlap (%s): raised' % victim, e)

# C: dash fail-closed end-to-end -- copy of actual U1 spec, declared proof path missing
dst = os.path.join(ROOT, 'work/rev-u2-selftest-gen/spec-u1-noproof')
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(os.path.join(ROOT, 'unit1-build/spec'), dst)
a = json.load(open(os.path.join(dst, 'assets.json')))
for ent in a.get('procedural') or []:
    if ent.get('spec'): ent['proof'] = 'unit1-build/proof/DOES-NOT-EXIST.json'
json.dump(a, open(os.path.join(dst, 'assets.json'), 'w'))
o = ST.run(dst)
print('C U1 dash proof declared-but-missing:', o['verdict'], o['passed'], '/', o['total'], 'failed:', o['failed'])

# D (flag probe): pencil ref declared but file missing -> feature vanishes?
dst2 = os.path.join(ROOT, 'work/rev-u2-selftest-gen/spec-u1-nopencil')
if os.path.exists(dst2): shutil.rmtree(dst2)
shutil.copytree(os.path.join(ROOT, 'unit1-build/spec'), dst2)
an = json.load(open(os.path.join(dst2, 'anim.json')))
for rig in an.get('rigs') or []:
    if (rig.get('asserts') or {}).get('ref'): rig['asserts']['ref'] = 'unit1-build/proof/DOES-NOT-EXIST.json'
json.dump(an, open(os.path.join(dst2, 'anim.json'), 'w'))
o = ST.run(dst2)
print('D U1 pencil ref declared-but-missing:', o['verdict'], o['passed'], '/', o['total'], 'features:', o['features'])

# E: dash spec declared but file missing
dst3 = os.path.join(ROOT, 'work/rev-u2-selftest-gen/spec-u1-nodashspec')
if os.path.exists(dst3): shutil.rmtree(dst3)
shutil.copytree(os.path.join(ROOT, 'unit1-build/spec'), dst3)
a = json.load(open(os.path.join(dst3, 'assets.json')))
for ent in a.get('procedural') or []:
    if ent.get('spec'): ent['spec'] = 'unit1-fix2/spec/DOES-NOT-EXIST.json'
json.dump(a, open(os.path.join(dst3, 'assets.json'), 'w'))
o = ST.run(dst3)
print('E U1 dash spec declared-but-missing:', o['verdict'], o['passed'], '/', o['total'], 'dash feature:', o['features']['dash'])

# F: reference dump declared in INDEX inputs but missing -> silent downgrade to spec-internal?
dst4 = os.path.join(ROOT, 'work/rev-u2-selftest-gen/spec-u1-noref')
if os.path.exists(dst4): shutil.rmtree(dst4)
shutil.copytree(os.path.join(ROOT, 'unit1-build/spec'), dst4)
idx = json.load(open(os.path.join(dst4, 'INDEX.json')))
idx['inputs'] = {('unit1-fix2/proof/DOES-NOT-EXIST-dump.json' if 'dump' in os.path.basename(k).lower() else k): v
                 for k, v in idx.get('inputs', {}).items()}
json.dump(idx, open(os.path.join(dst4, 'INDEX.json'), 'w'))
o = ST.run(dst4)
print('F U1 reference dump declared-but-missing:', o['verdict'], o['passed'], '/', o['total'], 'reference feature:', o['features']['reference'])
