"""U1-DICT-LIB link proof: link kit/assets/dictionary.blend into an EMPTY factory scene the way kit/build_unit.py
does (asset_place.override_rigged: one override hierarchy at the asset root; key only DICT | controls with the two
LINEAR keys per prop from spec/dictionary_rig.json) and compare the evaluated result with Unit 1 FIX1's evaluated
dumps at every dumped frame (15 in-motion + 1/300/700/1016/1100/1356). Proves that the override remaps every
driver -- including the shape-key drivers on the meshes -- to the overridden control.

  blender -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/check_dictionary.py
No save, no render. Sources: Blender manual Library Overrides (override hierarchy from the linked collection
root); Blender Studio shot builder (one override per rigged prop, shot keys control props).
"""
import bpy, os, sys, json, hashlib

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import asset_place as ap, rig_control as rc  # noqa: E402

J = lambda p: json.load(open(os.path.join(ROOT, p)))
RIG = J('unit1-build/spec/dictionary_rig.json')
HIDE = J('unit1-build/spec/u1-hide-render.json')
DD = J('unit1-build/proof/dump-fix1-dict.json')
D6 = J('unit1-fix2/proof/dump-fix1.json')
MEMBERS = J('unit1-build/spec/sets.json')['groups']['rigged_assets']['dictionary']['members']
LIB = os.path.join(ROOT, 'kit/assets/dictionary.blend')
TOL = 1e-5
sc = bpy.context.scene
fails = []

ov = ap.override_rigged(sc, bpy.context.view_layer, LIB, 'Dictionary')
if ov.name not in sc.collection.children:
    sc.collection.children.link(ov)
obs = {o.name: o for o in ov.all_objects}
missing = [n for n in MEMBERS if n not in obs]
if missing:
    fails.append('missing %s' % missing)
for n, o in obs.items():
    if o.library is not None or o.override_library is None:
        fails.append('%s is not an override (appended or plain linked)' % n)
ctl = ap.controls(ov, RIG['control_object'])
for p in RIG['rig']:
    if abs(ctl[p] - 1.0) > 1e-9:
        fails.append('control %s rest %s != 1.0' % (p, ctl[p]))
# drivers must read the OVERRIDE control, never the linked one
for n in MEMBERS:
    o = obs.get(n)
    for idb in (o, getattr(getattr(o, 'data', None), 'shape_keys', None)):
        if idb is None or not idb.animation_data:
            continue
        for fc in idb.animation_data.drivers:
            for v in fc.driver.variables:
                if v.targets[0].id != ctl:
                    fails.append('driver %s.%s reads %r' % (n, fc.data_path, v.targets[0].id))

rc.key_controls(ctl, RIG['rig'])
for fc in ctl.animation_data.action.fcurves:
    fc.extrapolation = 'CONSTANT'
# presence: the library carries NO visibility driver; the shot keys hide_render CONSTANT on each leaf override
# (asset_place.key_presence, exactly what kit/build_unit.L4b_hide does), keys from spec/u1-hide-render.json
for n in MEMBERS:
    o = obs.get(n)
    if o is not None and o.animation_data and any(fc.data_path in ('hide_render', 'hide_viewport')
                                                  for fc in o.animation_data.drivers):
        fails.append('visibility driver left in library on %s' % n)
for i in (1, 2, 3):
    n = 'B002 | turning leaf %d' % i
    if not obs[n].hide_render:
        fails.append('library rest: %s must be render-hidden' % n)
    ap.key_presence(obs[n], [k['co'] for k in HIDE['objects'][n]['channels'][0]['keys']])


def ghash(oe):
    me = oe.to_mesh()
    if me is None:
        return None
    h = hashlib.sha1()
    for v in me.vertices:
        h.update(('%.5f,%.5f,%.5f;' % tuple(v.co)).encode())
    for p in me.polygons:
        h.update((','.join(map(str, p.vertices)) + '|%d;' % p.material_index).encode())
    r = [len(me.vertices), len(me.polygons), h.hexdigest()[:16]]
    oe.to_mesh_clear()
    return r


worst, flips, hide_err = 0.0, [], []
frames = sorted(set(DD['frames']) | set(D6['frames']) |
                {int(x) + d for v in RIG['rig'].values() for x in v['span'] for d in (-1, 0, 1)})   # + span edges
LEAF = {'B002 | turning leaf %d' % i: 'leaf_%d' % i for i in (1, 2, 3)}
for f in frames:
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    dump = DD if str(f) in DD['per_frame'] else (D6 if str(f) in D6['per_frame'] else None)
    for n in MEMBERS:
        oe = obs[n].evaluated_get(dg)
        if dump is not None:          # span-edge frames are only for the hide check
            ref = dump['per_frame'][str(f)]['objects'][n]
            e = max(abs(oe.matrix_world[i][j] - ref['mw'][i][j]) for i in range(4) for j in range(4))
            worst = max(worst, e)
            if e > TOL:
                fails.append('mw %s f%d %.3g' % (n, f, e))
            if ref.get('geo') and ghash(oe) != ref['geo']:
                flips.append((n, f))
        if n in LEAF:
            s, e2 = RIG['rig'][LEAF[n]]['span']
            if bool(oe.hide_render) != (f <= s or f >= e2):
                hide_err.append((n, f, bool(oe.hide_render)))
if hide_err:
    fails.append('hide_render %s' % hide_err)
# geometry: shape-keyed meshes must hash-equal the dump (rounded 1e-5); report all flips
# (a flip can be a 1e-5 rounding boundary; build_dictionary.py compares the vertices themselves to FIX1 at <=1e-5)
out = dict(frames=frames, worst_mw=worst, geo_flips=flips, fails=fails, result='PASS' if not fails else 'FAIL')
json.dump(out, open(os.path.join(ROOT, 'unit1-build/proof/dictionary-link-proof.json'), 'w'), indent=1)
print('DICT LINK', out['result'], 'frames', len(frames), 'worst mw', worst, 'geo flips', len(flips), 'fails', fails[:5])
if fails:
    raise RuntimeError('DICT LINK FAIL')
