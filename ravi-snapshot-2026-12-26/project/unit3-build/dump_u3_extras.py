"""U3-DUMP extras (Dec 25 2026): read-only fields the Unit 3 checks need (kit/world_sizing /
kit/leader_rig, merged KIT-MERGE-STAGING), from the v6 reference. Never saves, never renders.

Run: blender -b Picture-03-Ravi-v6.blend --factory-startup -t 1 --python-exit-code 1 -P dump_u3_extras.py -- OUT.json

Writes:
  arrows[name]  for every object named Arrowhead* / *| arrowhead* / Arrow*  (the v6 heads + rods):
      scale_keys {frame: [x,y,z]} and delta_scale_keys (F-curve key frames, value evaluated at the key),
      world_scale per frame where it changes (evaluated matrix_world column lengths, run-length),
      parent, location keys present (bool), first/last presence frame (hide_render keys).
  tethers[name] for every annotation object matching leader_rig.ANNOTATION_NAME:
      parent, parent_type, local location, matrix_parent_inverse is identity, constraints,
      animated paths, per frame (run-length) line world start (origin) and world end (origin + local +Y axis
      x object Y length) -- the v6 lines are KEYED (no Tether.A/B empties); missing empties named in 'missing'.
  frame_start, frame_end, fps.
"""
import bpy, sys, json, re, os

out = sys.argv[sys.argv.index('--') + 1]
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
from leader_rig import ANNOTATION_NAME  # kit/ is the one source (KIT-MERGE-STAGING-2); import error stops
ARROW = re.compile(r'(?i)^(arrowhead|arrow)|\| arrow')
sc = bpy.context.scene
F0, F1 = sc.frame_start, sc.frame_end
R = lambda v: [round(float(x), 6) for x in v]

def keys(ob, path):
    ad = ob.animation_data
    if not ad or not ad.action:
        return {}
    fcs = [fc for fc in ad.action.fcurves if fc.data_path == path]
    if not fcs:
        return {}
    frames = sorted({int(round(k.co.x)) for fc in fcs for k in fc.keyframe_points})
    base = list(getattr(ob, path))
    res = {}
    for f in frames:
        v = list(base)
        for fc in fcs:
            v[fc.array_index] = fc.evaluate(f)
        res[str(f)] = R(v)
    return res

def paths(ob):
    ad = ob.animation_data
    return sorted({fc.data_path for fc in ad.action.fcurves}) if ad and ad.action else []

arrows = {n: None for n in [o.name for o in bpy.data.objects if ARROW.search(o.name)]}
teth = {n: None for n in [o.name for o in bpy.data.objects if ANNOTATION_NAME.match(o.name)]}
A = {}
for n in arrows:
    ob = bpy.data.objects[n]
    A[n] = dict(type=ob.type, parent=ob.parent.name if ob.parent else None, scale_keys=keys(ob, 'scale'),
                delta_scale_keys=keys(ob, 'delta_scale'), animated=paths(ob), rest_scale=R(ob.scale),
                world_scale_runs=[])
T = {}
for n in teth:
    ob = bpy.data.objects[n]
    mpi = ob.matrix_parent_inverse
    ident = all(abs(mpi[i][j] - (1.0 if i == j else 0.0)) < 1e-9 for i in range(4) for j in range(4))
    T[n] = dict(type=ob.type, parent=ob.parent.name if ob.parent else None, parent_type=ob.parent_type,
                local=R(ob.location), parent_inverse_identity=ident,
                constraints=[dict(type=c.type, target=getattr(getattr(c, 'target', None), 'name', None))
                             for c in ob.constraints], animated=paths(ob),
                dims=R(ob.dimensions), runs=[])
names = set(bpy.data.objects.keys())
missing = [m for m in ('Tether.A', 'Tether.B') if m not in names]

def run_add(lst, f, val):
    if lst and lst[-1]['v'] == val:
        lst[-1]['f1'] = f
    else:
        lst.append(dict(f0=f, f1=f, v=val))

for f in range(F0, F1 + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for n in A:
        m = bpy.data.objects[n].evaluated_get(dg).matrix_world
        run_add(A[n]['world_scale_runs'], f, R([m.col[i].xyz.length for i in range(3)]))
    for n in T:
        ob = bpy.data.objects[n].evaluated_get(dg)
        m = ob.matrix_world
        start = m.translation
        ylen = ob.dimensions.y if ob.type == 'MESH' else 0.0
        end = start + m.col[1].xyz.normalized() * ylen if m.col[1].xyz.length > 0 else start
        run_add(T[n]['runs'], f, dict(start=R(start), end=R(end)))
    if f % 500 == 0:
        print('EXTRAS frame', f, flush=True)

json.dump(dict(source=bpy.data.filepath, frame_start=F0, frame_end=F1, fps=sc.render.fps,
               arrows=A, tethers=T, missing=missing,
               note='v6 lines are keyed (no Tether.A/B rig): parent/local offset recorded per line; '
                    'pin/word world points come from the main eval dump mw by name'),
          open(out, 'w'), indent=1)
print('EXTRAS OK', len(A), 'arrows', len(T), 'tethers', 'missing', missing)
