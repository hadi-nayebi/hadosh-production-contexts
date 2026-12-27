"""REV-KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION reviewer census + unseen plants.
Live shapes the exception claims, plus plants the builder did not contain:
census entry missing 'parent' key, camera layout entry not a dict,
camera_object trailing-space/case variants, basis mutation on an
exception object, second unit_camera-group object named as camera."""
import copy, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import check_expect as X, selftest_checks as ST

for unit in ('unit1-build', 'unit2-build', 'unit3-build'):
    spec = os.path.join(ROOT, unit, 'spec')
    if not os.path.isdir(spec):
        print(unit, 'no spec dir'); continue
    S = ST._load(spec)
    objs = S['layout']['objects']
    cams = sorted(n for n, o in objs.items()
                  if isinstance(o, dict) and o.get('group') == 'unit_camera')
    print(unit, 'unit_camera objects', len(cams), cams,
          'camera.json object', (S.get('camera') or {}).get('object'))

S = ST._load(os.path.join(ROOT, 'unit3-build', 'spec'))
layers, censuses, cprobs = ST._resolution_layers_censuses(S)
paths = layers['library_paths']
CAM = S['camera']['object']
EXC = sorted(n for n, o in S['layout']['objects'].items() if o.get('parent') == CAM)
# census shape census: entries missing parent key / parent_library values
missing_parent = 0; plib_vals = {}
for role, c in censuses.items():
    for e in (c or {}).get('object_parents') or []:
        if 'parent' not in e: missing_parent += 1
        v = e.get('parent_library')
        plib_vals[type(v).__name__] = plib_vals.get(type(v).__name__, 0) + 1
print('census entries missing parent key', missing_parent,
      'parent_library types', plib_vals, 'exception objects', EXC)

def run(label, layout=None, cens=None, cam=CAM):
    try:
        probs, counts = X.placement_problems(
            S['assets'], layout or S['layout'], S['anim'],
            cens or censuses, paths, camera_object=cam)
    except Exception as ex:
        print('PLANT %-52s RAISED %s: %s' % (label, type(ex).__name__, ex)); return
    named = [p for p in probs if any(repr(n) in p for n in EXC)]
    print('PLANT %-52s problems=%d counts=%s named=%d'
          % (label, len(probs), counts, len(named)))
    for p in probs:
        if 'camera_object' in p or any(repr(n) in p for n in EXC):
            print('   ', p)

run('live control')
# unseen 1: census entry with parent key deleted entirely
cs = copy.deepcopy(censuses)
for role in cs:
    for e in (cs[role] or {}).get('object_parents') or []:
        if e['name'] in EXC: del e['parent']
run('census entry parent key missing', cens=cs)
# unseen 2: camera layout entry is a list (malformed layout)
lay = copy.deepcopy(S['layout']); lay['objects'][CAM] = ['x']
run('camera layout entry is a list', layout=lay)
# unseen 3: spelling variants of the camera name
run('camera_object trailing space', cam=CAM + ' ')
run('camera_object lowercase', cam=CAM.lower())
# unseen 4: basis mutation on exception object must still fail
lay = copy.deepcopy(S['layout'])
lay['objects'][EXC[0]]['loc'] = [x + 0.5 for x in lay['objects'][EXC[0]]['loc']]
run('exception object loc shifted +0.5', layout=lay)
cs = copy.deepcopy(censuses)
for role in cs:
    for e in (cs[role] or {}).get('object_parents') or []:
        if e['name'] == EXC[0]:
            e['parentinv'] = [x + 0.5 for x in e['parentinv']]
run('exception object census parentinv shifted', cens=cs)
# unseen 5: second unit_camera-group object named as the camera
lay = copy.deepcopy(S['layout'])
lay['objects']['Fake Cam'] = dict(lay['objects'][CAM])
for n in EXC: lay['objects'][n]['parent'] = 'Fake Cam'
run('second unit_camera object named as camera', layout=lay, cam='Fake Cam')
# unseen 6: parent_library falsy non-None shapes
for v in ('', 0, False):
    cs = copy.deepcopy(censuses)
    for role in cs:
        for e in (cs[role] or {}).get('object_parents') or []:
            if e['name'] in EXC: e['parent_library'] = v
    run('parent_library %r' % (v,), cens=cs)
