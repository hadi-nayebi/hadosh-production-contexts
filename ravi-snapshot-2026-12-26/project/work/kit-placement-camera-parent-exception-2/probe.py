"""KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION-2 probe (redo).

Round 1 probe plus the reviewer's must-fix plant: the camera's layout
entry set to a non-dict (['x'], and the falsy shapes 0/''/False/None)
must return named problems (camera_object problem + B033/Flash parent
mismatch), never raise AttributeError and judge nothing. Same for a
non-dict parent layout entry (archive same-shape site). Live Unit 3
spec + real library censuses otherwise unchanged from round 1.
Run from PROJ under cpulock. Exit 0 only when all cases behave.
"""
import copy, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import check_expect as X, selftest_checks as ST
SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
S = ST._load(SPEC)
layers, censuses, cprobs = ST._resolution_layers_censuses(S)
paths = layers['library_paths']
CAM = S['camera']['object']
EXC = sorted(n for n, o in S['layout']['objects'].items()
             if o.get('parent') == CAM)
print('camera_object=%r layout children=%r census_problems=%r' % (CAM, EXC, cprobs))
base_probs, base_counts = X.placement_problems(
    S['assets'], S['layout'], S['anim'], censuses, paths)
print('without camera_object: problems=%d counts=%s' % (len(base_probs), base_counts))
for p in base_probs: print('  base-problem', p)
fails = []
def run(label, layout=None, cens=None, cam=CAM, expect=()):
    """expect: names that must appear in problems; () = no problem naming EXC."""
    try:
        probs, counts = X.placement_problems(
            S['assets'], layout or S['layout'], S['anim'],
            cens or censuses, paths, camera_object=cam)
    except Exception as e:
        print('CASE %-46s ERROR %s' % (label, e)); fails.append(label); return [], {}
    named = [p for p in probs if any(repr(n) in p for n in EXC)]
    ok = all(any(repr(n) in p for p in probs) for n in expect) \
        and (bool(expect) or not named)
    print('CASE %-46s %s problems=%d counts=%s' % (label, 'ok' if ok else 'FAIL', len(probs), counts))
    for p in named: print('   ', p)
    if not ok: fails.append(label)
    return probs, counts

probs, counts = run('live, camera named from camera.json')
print('live placement problems total=%d' % len(probs))
for p in probs: print('  live-problem', p)
run('live, camera_object=None (no exception)', cam=None, expect=EXC)
run('live, wrong camera name', cam='No Such Camera', expect=EXC)
for bad in ('', 42, ['x'], {'x': 1}, True):
    run('camera_object malformed %r' % (bad,), cam=bad, expect=EXC)
# census None + layout parent mutated to a non-camera object
other = next(n for n, o in sorted(S['layout']['objects'].items())
             if n not in EXC and n != CAM
             and X._source_role(o.get('group'), S['assets']) == 'assets')
lay = copy.deepcopy(S['layout'])
for n in EXC: lay['objects'][n]['parent'] = other
run('census None, layout parent %r' % other, layout=lay, expect=EXC)
# census parent set to a different object, layout parent still camera
cs = copy.deepcopy(censuses)
for role in cs:
    for e in (cs[role] or {}).get('object_parents') or []:
        if e['name'] in EXC: e['parent'] = other
run('census parent %r, layout parent camera' % other, cens=cs, expect=EXC)
# census parent = camera, layout parent other (reverse mismatch)
cs2 = copy.deepcopy(censuses)
for role in cs2:
    for e in (cs2[role] or {}).get('object_parents') or []:
        if e['name'] in EXC: e['parent'] = CAM
run('census parent camera, layout parent other', layout=lay, cens=cs2, expect=EXC)
# exception entry carrying a parent_library is inconsistent
cs3 = copy.deepcopy(censuses)
for role in cs3:
    for e in (cs3[role] or {}).get('object_parents') or []:
        if e['name'] in EXC: e['parent_library'] = '//elsewhere.blend'
run('exception entry with parent_library set', cens=cs3, expect=EXC)
# naming a non-camera layout object as camera_object exempts nothing:
# census None + layout parent = that object, camera_object = that object
run('camera_object names non-camera %r' % other, layout=lay, cam=other, expect=EXC)
# MUST-FIX plant (REV-KIT-PLACEMENT-CAMERA-PARENT-EXCEPTION): camera
# layout entry not a dict -> camera_object problem by name, no
# exception, B033/Flash named, never a raise judging nothing.
for bad_entry in (['x'], 0, '', False, None, 'unit_camera', 42):
    lay = copy.deepcopy(S['layout'])
    lay['objects'][CAM] = bad_entry
    probs, counts = run('camera layout entry %r' % (bad_entry,),
                        layout=lay, expect=EXC)
    if not any('camera_object' in p for p in probs):
        print('CASE camera entry %r FAIL no camera_object problem named'
              % (bad_entry,)); fails.append('camera entry %r' % (bad_entry,))
    if counts.get('camera_parent_exception'):
        print('CASE camera entry %r FAIL exception applied' % (bad_entry,))
        fails.append('camera entry exc %r' % (bad_entry,))
# same-shape archive site: a non-dict parent layout entry must not
# raise in the parent-library branch either.
kid, par = next((n, o['parent']) for n, o in
                sorted(S['layout']['objects'].items())
                if o.get('parent') and o['parent'] != CAM
                and X._source_role(o.get('group'), S['assets']) == 'assets')
lay = copy.deepcopy(S['layout'])
lay['objects'][par] = ['x']
run('parent layout entry [x], child %r' % kid, layout=lay, expect=(par,))
print('PROBE', 'PASS' if not fails else 'FAIL %r' % fails)
sys.exit(1 if fails else 0)
