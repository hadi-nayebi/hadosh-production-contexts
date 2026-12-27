# AS-IS build for Hadi (16:32 Dec 26): run the real kit build, but a layer/step that raises is logged and skipped,
# so the scene is saved in its exact current condition. Not a production build.
import sys, os, traceback, functools
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import bpy
import build_unit as BU
SKIPS = []
def guard(name, fn, default=None):
    @functools.wraps(fn)
    def w(*a, **k):
        try:
            return fn(*a, **k)
        except Exception as e:
            SKIPS.append((name, repr(e)[:300])); print('ASIS SKIP', name, repr(e)[:300]); traceback.print_exc()
            return default
    return w
# look: skip per-material instead of whole layer
orig_eli = BU.ensure_look_input
def eli(mat, node, inp, group):
    try: return orig_eli(mat, node, inp, group)
    except Exception as e:
        SKIPS.append(('look '+mat.name, repr(e)[:200])); return {}
BU.ensure_look_input = eli
def L5_look(sc, d):
    lk = BU.spec(d, 'look'); vl = bpy.context.view_layer; n = 0
    for (owner, node, inp), group in BU.look_groups(lk['params']).items():
        mat = [m for m in bpy.data.materials if m.name == owner]
        if len(mat) != 1:
            SKIPS.append(('look owner '+owner, 'matches %d' % len(mat)));
            if not mat: continue
        try:
            for idx, (prop, rest) in sorted(eli(mat[0], node, inp, group).items()):
                path = BU.asset_place.expose_param(vl, prop, 0.0)
                fc = BU.fcurve(sc, path, 0, 'Look | ' + sc.name)
                BU.write_keys(fc, group[idx]['keys'], group[idx].get('extend', 'CONSTANT'), dy=rest); n += 1
        except Exception as e:
            SKIPS.append(('look '+owner, repr(e)[:200]))
    print('ASIS L5 look', n)
BU.L5_look = L5_look
BU.verify = guard('verify', BU.verify, {})
for nm in ['L0_render','L1_sets','L2_assets','L3_desk_words','L2c_arrows','L4_anim','L4b_hide','L5b_fades','L6_camera','L6b_rigs','L6d_camera_children','L6e_facing','L6c_grid','L7_sound','selftest_info']:
    setattr(BU, nm, guard(nm, getattr(BU, nm)))
BU.L5_look = guard('L5_look', L5_look)
BU.AL.verify_layer = guard('verify_layer', BU.AL.verify_layer)
def apply_prints():
    # Hadi 18:28 Dec 26: Unit 5 photo frame empty - photos were exposed + reviewed but no build applied them.
    # After the save, apply every print in spec/photo.json prints[] (cross-unit source_blend binding);
    # a stale source (rebuilt since exposure) still applies the existing exposure and goes on the skip list.
    import json as _j
    argv = sys.argv[sys.argv.index('--') + 1:]
    sp = os.path.join(BU.ROOT if hasattr(BU, 'ROOT') else '/home/hatch/workspace/projects/section-zero-blender', argv[0], 'photo.json')
    if not os.path.isfile(sp) or not bpy.data.filepath:
        return
    d = _j.load(open(sp))
    if 'prints' not in d:
        return
    import photo_apply as PA
    for i, pr in enumerate(d['prints']):
        ent = {k: v for k, v in pr.items() if k in PA.SPEC_KEYS}
        tmp = bpy.data.filepath + '.print%d.json' % i
        _j.dump(ent, open(tmp, 'w'), indent=1, ensure_ascii=False)
        try:
            PA.validate_spec(ent)
            rec = PA.apply_in_blender(bpy, ent, tmp, 'draft', allow_stale=True)
            print('ASIS PHOTO applied', pr.get('name'), 'stale' if rec.get('stale_binding') else 'bound')
            if rec.get('stale_binding'):
                SKIPS.append(('photo ' + str(pr.get('name')), 'applied, but source %s rebuilt since exposure: re-expose' % ent.get('source_blend')))
        except Exception as e:
            SKIPS.append(('photo ' + str(pr.get('name')), repr(e)[:300])); print('ASIS SKIP photo', repr(e)[:300]); traceback.print_exc()
try:
    BU.main()
    apply_prints()
finally:
    print('ASIS SKIPS', len(SKIPS))
    for s in SKIPS: print('ASIS SKIPPED', s)
