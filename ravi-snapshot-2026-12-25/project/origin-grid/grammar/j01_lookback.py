"""J01 — Unit 5 look-back proof (grid grammar, Hadi 12:09/12:14). Builds on a COPY of the v6 scene.
blender -b Direction-05-Ravi-v6.blend -P j01_lookback.py -- OUT.blend LOG.json
Timing is a parameter: env J01_T = JSON dict overriding T below (v6 frames by default). Pacing-v2 sets the final values.
Beats (v6 frames): "Now look back down that arrow" 2841; orbit 2852-2996; "toward the local origin." ends 2928;
"As the shafts line up the pattern ... comes back into view." 2954-3072; end 3095 (Unit 6 join).
Grammar: SHARED wide view -> common grid at the distant origin; camera slides toward the tips, arrows bunch, solid
straight shafts turn DASHED (kept); curved lines + local grid fade in at the hub; on landing the dashed lines vanish
behind the curves (tip side last) and the common grid dissolves; the local grid holds to the end; the curves hand back
to the solid shafts before the end so the Unit 6 join frame is unchanged.
"""
import sys, json, math, time, os
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector
import grid_prep as gp
import u5geom as g
og = gp.og
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(argv[0]); LOGP = Path(argv[1])
sc = bpy.context.scene; log = {}; t0 = time.time()
T = dict(common_in=2841, common_out0=2948, common_out1=2992,      # common grid: appear / dissolve on landing
         dash_in0=2872, dash_in1=2912,                            # solid -> dashed while the arrows bunch
         curve_in0=2900, curve_in1=2950,                          # curved lines fade in at the hub
         dash_out0=2950, dash_out1=2990, dash_lag=12,             # dashes vanish behind the curves, tip side last
         local_in=2944, local_leave=3200,                         # local grid builds on landing, held past the end
         handback0=3040, handback1=3072,                          # curves hand back to solid shafts (join unchanged)
         bend_src=1840, kc=0.30, kl=2.925, tilt=35.)
T.update(json.loads(os.environ.get('J01_T', '{}'))); log['T'] = T

# ---- remove every old grid event (proof scene only shows the look-back grammar)
grid = [o for o in bpy.data.objects if o.name.startswith('Origin grid')]
acts = {o.animation_data.action for o in grid if o.animation_data and o.animation_data.action}
bpy.data.batch_remove(grid); bpy.data.batch_remove([a for a in acts if a.users == 0]); log['grid_removed'] = len(grid)

L = g.median_len(g.O); O = g.W(g.O); FARw = g.W(g.FAR)
hearth = sc.objects['Distant | hearth']
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
def fork(f):
    p, d = g.fork_from_hearth(sc.camera.matrix_world.translation, ctr(hearth)); return p
for f in (2845, 2900, 2990):
    sc.frame_set(f); log['fork_%d' % f] = dict(to_FAR=(fork(f) - FARw).length, to_O=(fork(f) - O).length)

def common_axes(f, tilt):
    sc.frame_set(f); M = sc.camera.matrix_world.to_3x3()
    d = (O - FARw).normalized(); up = M @ Vector((0, 1, 0)); fw = M @ Vector((0, 0, -1))
    u = (up - d * up.dot(d)).normalized(); v = fw - d * fw.dot(d); v = (v - u * v.dot(u)).normalized()
    a = math.radians(tilt); n = (u * math.cos(a) - v * math.sin(a)).normalized()
    return (d, n.cross(d).normalized(), n)

LABELS = og.LABEL_PATTERNS + ('Name •',)
rects = lambda f, cf: og.scene_label_rects(sc, cf, patterns=LABELS)
floor = lambda f: gp.onscreen_floor(sc)
DIST = (O - FARw).length
COMMON = [og.Spec(FARw, common_axes(T['common_in'], T['tilt']), DIST * T['kc'], appear=T['common_in'], pulse_word=None,
                  leave=T['common_out1'], exit_thin=int((T['common_out1'] - T['common_out0']) * .43),
                  exit_retract=int((T['common_out1'] - T['common_out0']) * .57), role='common', name='U5 C3 common')]
MAPJ = os.environ.get('J01_MAP')   # J07 14:00: landed-map grid must equal Unit 6 #14 (u6-frame-in-u5.json)
if MAPJ:
    mj = json.load(open(MAPJ)); MFLOOR = float(os.environ.get('J01_MAP_FLOOR', '0.108'))
    LOCAL = [og.Spec(Vector(mj['origin']), (Vector(mj['ax']), Vector(mj['ay']), Vector(mj['az'])), mj['L'],
                     appear=T['local_in'], pulse_word=None, leave=T['local_leave'], z_axis=False, cap='frame',
                     name='U5 LM landed (U6 #14 frame)')]
    lfloor = lambda f: MFLOOR
    log['map'] = dict(src=MAPJ, floor=MFLOOR, L=mj['L'])
else:
    LOCAL = [og.Spec(O, g.AX, L * T['kl'], appear=T['local_in'], pulse_word=None, leave=T['local_leave'], name='U5 LM landed')]
    lfloor = floor
rep = []
og.bake_objects(sc, LOCAL, prefix='Origin grid', rects=rects, shaft_floor=lfloor, report=rep, fast=True)
if MAPJ:
    sc.frame_set(sc.frame_end); cf = og._cam_frame(sc.camera, sc)
    log['map_screen_end'] = dict(origin=list(og._project(Vector(mj['origin']), cf)),
                                 x=list(og._project(Vector(mj['origin']) + Vector(mj['ax']) * mj['L'], cf)),
                                 y=list(og._project(Vector(mj['origin']) + Vector(mj['ay']) * mj['L'], cf)),
                                 lens=sc.camera.data.lens, sensor=sc.camera.data.sensor_width)
og.bake_objects(sc, COMMON, prefix='Common grid', rects=rects, shaft_floor=floor, report=rep, fast=True)
log['bake_report'] = rep
log['specs'] = [dict(name=s.name, role=s.role, appear=s.appear, full=s.full_at, exit0=s.exit0, leave=s.leave, L=s.L, notes=s.notes) for s in LOCAL + COMMON]

# ---- material check: does object colour alpha drive transparency?
shafts = sorted([o for o in sc.objects if o.name.startswith('Shaft |')], key=lambda o: o.name)
arcs = [o for o in sc.objects if o.name.startswith('Arc |')]
m = shafts[0].active_material
log['shaft_mat'] = dict(name=m.name, nodes=[n.bl_idname for n in m.node_tree.nodes], method=getattr(m, 'surface_render_method', None))
am = arcs[0].active_material; log['arc_mat'] = dict(name=am.name, nodes=[n.bl_idname for n in am.node_tree.nodes])

def set_keys(o, path, idx, pairs, interp='BEZIER'):
    """Replace keys of o.path[idx] inside [first,last] frame of pairs with pairs."""
    ad = o.animation_data_create(); act = ad.action or bpy.data.actions.new(o.name); ad.action = act
    fc = act.fcurves.find(path, index=idx)
    if fc is None:
        fc = act.fcurves.new(path, index=idx)
        fc.keyframe_points.insert(1, getattr(o, path)[idx])
    lo, hi = pairs[0][0], pairs[-1][0]
    for k in reversed(list(fc.keyframe_points)):
        if lo - 1e-6 <= k.co[0] <= hi + 1e-6: fc.keyframe_points.remove(k, fast=True)
    for f, v in pairs:
        k = fc.keyframe_points.insert(f, v, options={'FAST'}); k.interpolation = interp
    fc.update()

# ---- arcs: full-bend state (from the bend view) appears in the look-back
sc.frame_set(T['bend_src'])
bend = {o.name: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy(), tuple(o.color)) for o in arcs}
sc.frame_set(T['curve_in0'] - 1)
pre = {o.name: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy(), tuple(o.color)) for o in arcs}
END = sc.frame_end
nvis = sum(1 for o in arcs if max(bend[o.name][2]) > 1e-4)
log['arcs'] = dict(count=len(arcs), visible_at_src=nvis)
for o in arcs:
    loc, rot, scl, col = bend[o.name]; ploc, prot, pscl, pcol = pre[o.name]
    a_full = col[3]
    F0, F1, H0, H1 = T['curve_in0'], T['curve_in1'], T['handback0'], T['handback1']
    for i in range(3):
        set_keys(o, 'location', i, [(F0 - 1, ploc[i]), (F0, loc[i]), (H1, loc[i]), (H1 + 1, ploc[i]), (END, ploc[i])], 'CONSTANT')
        set_keys(o, 'scale', i, [(F0 - 1, pscl[i]), (F0, scl[i]), (H1, scl[i]), (H1 + 1, pscl[i]), (END, pscl[i])], 'CONSTANT')
    for i in range(4):
        set_keys(o, 'rotation_quaternion', i, [(F0 - 1, prot[i]), (F0, rot[i]), (H1, rot[i]), (H1 + 1, prot[i]), (END, prot[i])], 'CONSTANT')
    for i in range(3):
        set_keys(o, 'color', i, [(F0 - 1, pcol[i]), (F0, col[i]), (H1, col[i]), (H1 + 1, pcol[i]), (END, pcol[i])], 'CONSTANT')
    set_keys(o, 'color', 3, [(F0 - 1, 0.), (F0, 0.), (F1, a_full), (H0, a_full), (H1, 0.), (H1 + 1, pcol[3]), (END, pcol[3])])

# ---- shafts: solid -> dashed copies -> vanish behind the curves; solid returns at hand-back
coll = bpy.data.collections.new('Grammar dashes'); sc.collection.children.link(coll)
sc.frame_set(T['dash_in0'])
ND, DUTY = 14, .55; nd = 0; shaft_info = []
for s in shafts:
    zs = [c[2] for c in s.bound_box]; zmin, zmax = min(zs), max(zs)
    M = s.matrix_world; p0 = M @ Vector((0, 0, zmin)); p1 = M @ Vector((0, 0, zmax))
    rev = (p1 - FARw).length < (p0 - FARw).length
    col = tuple(s.color); rot = s.matrix_world.to_quaternion(); sclz = s.scale[2]
    shaft_info.append(dict(name=s.name, len=(p1 - p0).length, rev=rev, alpha=col[3]))
    a_s = col[3]
    set_keys(s, 'color', 3, [(T['dash_in0'], a_s), (T['dash_in1'], 0.), (T['handback0'], 0.), (T['handback1'], a_s)])
    for j in range(ND):
        a_, b_ = j / ND, j / ND + DUTY / ND
        ob = bpy.data.objects.new('Dash | %s | %02d' % (s.name.split('| ')[-1], j), s.data); coll.objects.link(ob)
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = rot
        ob.scale = (s.scale[0], s.scale[1], sclz * (b_ - a_))
        ob.location = p0 + (p1 - p0) * a_ - (rot @ Vector((0, 0, zmin * ob.scale[2])))
        ob.color = (*col[:3], 0.)
        tipdist = a_ if rev else (1 - a_)          # 0 at the tip
        lag = int(round((1 - tipdist) * T['dash_lag']))   # FAR side goes first, tip side last
        set_keys(ob, 'color', 3, [(T['dash_in0'], 0.), (T['dash_in1'], a_s), (T['dash_out0'] + lag - T['dash_lag'] // 2, a_s),
                                  (T['dash_out1'] + lag - T['dash_lag'] // 2, 0.)])
        nd += 1
log['dashes'] = dict(count=nd, per_line=ND, duty=DUTY); log['shafts'] = shaft_info
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=False)
log['secs'] = round(time.time() - t0, 1); LOGP.write_text(json.dumps(log, indent=1, default=str))
print('J01 BUILD OK', json.dumps({k: log.get(k) for k in ('arcs', 'dashes', 'secs', 'map', 'map_screen_end')}, default=str))
for r in rep: print('REPORT', r)
