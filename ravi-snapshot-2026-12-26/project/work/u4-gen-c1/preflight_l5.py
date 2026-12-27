"""One-pass preflight for the layers after L4b: run L5_look, L5b_fades and the
remaining build layers against the REAL build state, collecting every fault
instead of stopping at the first. Usage (from PROJ):
blender -b --factory-startup -P work/u4-gen-c1/preflight_l5.py -- unit4-build/spec 1-680
It builds L0-L4b exactly as kit/build_unit.main does, then for each remaining
layer runs it and records the exception; L5_look is additionally censused
owner by owner (missing / duplicate / unexposed / prop mismatch).
"""
import bpy, json, os, sys, traceback
sys.path.insert(0, 'kit')
import build_unit as B
import chunk_scope

argv = sys.argv[sys.argv.index('--') + 1:]
d0, rng = argv[0], argv[1]
a_, b_ = chunk_scope.parse_range(rng)
d, scope = chunk_scope.scope_spec(d0, a_, b_, chunk_scope.default_dump(d0))
print('PREFLIGHT scoped', d, a_, b_)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# --- same prefix as build_unit.main up to L4b (read from kit/build_unit.py main) ---
B.L0_render(sc, d)
sets_out = B.L1_sets(sc, d)
B.L2_assets(sc, d)
B.L3_desk_words(sc, d, sets_out)
ap = B.L2c_arrows(sc, d)
B.L4_anim(sc, d, sets_out)
hp = B.L4b_hide(sc, d)
print('PREFLIGHT prefix ok (L0-L4b)')

faults = []

# --- L5_look census: every group, every assert ensure_look_input would hit ---
lk = B.spec(d, 'look')
groups = B.look_groups(lk['params'])
for (owner, node, inp), group in sorted(groups.items()):
    mats = [m for m in bpy.data.materials if m.name == owner]
    if len(mats) > 1:
        local = [m for m in mats if m.library is None]
        if len(local) != 1:
            faults.append(('L5_look', owner, node, inp, 'material matches %d local %d' % (len(mats), len(local))))
            continue
        mats = local
    if len(mats) != 1:
        faults.append(('L5_look', owner, node, inp, 'material matches %d' % len(mats)))
        continue
    try:
        B.ensure_look_input(mats[0], node, inp, group)
    except Exception as e:
        faults.append(('L5_look', owner, node, inp, '%s: %s' % (type(e).__name__, e)))
print('PREFLIGHT L5_look groups', len(groups), 'faults', len([f for f in faults if f[0] == 'L5_look']))

# --- remaining layers, in main()'s order, each isolated ---
def attempt(name, fn):
    try:
        r = fn(); print('PREFLIGHT', name, 'ok'); return r
    except Exception as e:
        faults.append((name, '', '', '', '%s: %s' % (type(e).__name__, e)))
        print('PREFLIGHT', name, 'FAULT', type(e).__name__, e)
        return None

fd = attempt('L5b_fades', lambda: B.L5b_fades(sc, d, hp))
cam = attempt('L6_camera', lambda: B.L6_camera(sc, d))
attempt('L6b_rigs', lambda: B.L6b_rigs(sc, d))
if cam is not None:
    attempt('L6d_camera_children', lambda: B.L6d_camera_children(sc, d, cam, ap))
    fc = attempt('L6e_facing', lambda: B.L6e_facing(sc, d, cam))
    attempt('L6c_grid', lambda: B.L6c_grid(sc, ap, cam))
attempt('L7_sound', lambda: B.L7_sound(sc, d))
if cam is not None:
    attempt('verify', lambda: B.verify(sc, d, cam, hp, fd, fc))

print('PREFLIGHT FAULTS total', len(faults))
for f in faults:
    print('FAULT', json.dumps(f))

print('CENSUS objects:')
for o in bpy.data.objects:
    if any(s in o.name for s in ('Grid', 'History axis', 'Size axis')) or o.name.startswith('Origin'):
        print('OBJ', repr(o.name), o.type, 'parent', repr(o.parent.name if o.parent else None),
              'loc', [round(v,4) for v in o.location], 'scale', [round(v,4) for v in o.scale],
              'lib', o.library.filepath if o.library else None, 'override', bool(o.override_library))
print('CENSUS B048 materials:')
for m in bpy.data.materials:
    if 'Glow in deep teal' in m.name:
        users = [o.name for o in bpy.data.objects if o.data and hasattr(o.data, 'materials')
                 and any(s and s.name == m.name for s in o.data.materials)]
        print('MAT', repr(m.name), 'lib', m.library.filepath if m.library else None,
              'users', m.users, 'objects', users[:6])
