# Labels rollout (items 6/B, 8, 9, 18) on the Unit 6 v2 working scene.
#  - boat names (ID/Follow/Voyage/Destination) and the four group labels (Use 0-3): lowercase, cap height 20 px
#    (= 20.8 px ascender in Workshop Serif Bold), sized per object from its own median on-screen size.
#  - axis names (drum engraved words): CAPITALS, cap height 16 px.
#  - "common origin": boatness size, top-left corner kept, then grown from a dot on the copy's arrival (F1828).
#  - group labels grown from a dot with the kit U1 bounces, each landing on its word (W04 label_grow, imported).
#  - title-safe: labels still outside while settled on screen get one constant screen shift for their whole life;
#    attached leaders are re-solved so they stay attached.
import bpy, sys, json, time, statistics
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0, bpy.path.abspath('//../../../scripts')); import u6lib as L
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W04'); import label_grow as LG
t0 = time.time()
s = bpy.context.scene; cam = s.camera; W, H = s.render.resolution_x, s.render.resolution_y
SAFE = (64, 36, 1216, 684); MARGIN = 6
ASC, CAP = 0.5332858562469482, 0.5119259357452393
BOAT_CAP, AXIS_CAP = 20.0, 16.0
BOATS = ['ID houseboat', 'ID cutter', 'Follow houseboat', 'Follow cutter', 'Voyage', 'Destination']
USES = {'Use 0': (1087, 1052), 'Use 1': (1149, 1121), 'Use 2': (1170, 1146), 'Use 3': (1305, 1208)}
LEADERS = {'ID houseboat': 'ID houseboat • leader', 'ID cutter': 'ID cutter • leader', 'Destination': 'Houseboat tip',
           'Boatness': 'To mean'}
CO_P, CO_FV = 1828, 1808
log = {'resize': {}, 'shift': {}, 'grow': {}, 'drum': {}}
ob = bpy.data.objects
for n in BOATS + list(USES) + ['Common origin', 'Boatness']:
    if ob[n].get('labels_applied'): raise SystemExit('labels already applied')
    assert ob[n].parent is None
def px(p):
    c = w2c(s, cam, p); return Vector((c.x * W, (1 - c.y) * H))
def fcs(o, path):
    return {fc.array_index: fc for fc in o.animation_data.action.fcurves if fc.data_path == path} if o.animation_data and o.animation_data.action else {}
def life(o):
    ks = [k.co[0] for fc in o.animation_data.action.fcurves for k in fc.keyframe_points]
    return int(min(ks)), int(max(ks))
def alpha(o, f):
    c = fcs(o, 'color'); return c[3].evaluate(f) if 3 in c else o.color[3]
def asc_px(o, f):
    s.frame_set(f); m = o.matrix_world; org = m.translation; up = m.to_3x3() @ Vector((0, 1, 0))
    return (px(org + up * 1e-3) - px(org)).length / 1e-3 * o.data.size * ASC
def full_frames(o, step=10):
    a, b = life(o); fa = [f for f in range(a, b + 1, step) if alpha(o, f) > 0.98]
    sc = {f: (fcs(o, 'scale')[0].evaluate(f) if fcs(o, 'scale') else o.scale[0]) for f in fa}
    mx = max(sc.values()); return [f for f in fa if sc[f] > 0.97 * mx]
def med_asc(o):
    return statistics.median(asc_px(o, f) for f in full_frames(o))
def bbox(o, f):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    me = ev.to_mesh(); pts = [px(ev.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; return [min(xs), min(ys), max(xs), max(ys)]
def leader_snap(ld, f):
    loc = Vector([fcs(ld, 'location')[i].evaluate(f) for i in range(3)]) if fcs(ld, 'location') else ld.location.copy()
    q = Quaternion([fcs(ld, 'rotation_quaternion')[i].evaluate(f) for i in range(4)]) if fcs(ld, 'rotation_quaternion') else ld.rotation_quaternion.copy()
    sc = [fcs(ld, 'scale')[i].evaluate(f) for i in range(3)] if fcs(ld, 'scale') else list(ld.scale)
    return loc, q.normalized(), sc
def leader_set(ld, f, tip):
    loc, q, sc = leader_snap(ld, f); old = q @ Vector((0, 0, 1)); d = tip - loc
    if d.length < 1e-9 or sc[2] < 1e-7: return
    q2 = old.rotation_difference(d.normalized()) @ q
    if q2.dot(q) < 0: q2.negate()
    hold = (f, f)
    LG._key(ld, 'rotation_quaternion', f, list(q2), hold); LG._key(ld, 'scale', f, [sc[0], sc[1], d.length], hold)
def loc_of(o, f):
    c = fcs(o, 'location'); return Vector([c[i].evaluate(f) for i in range(3)]) if c else o.location.copy()
def leader_tips(n):
    """{f: tip world} of the label's leader over the label's life, read before any change."""
    if n not in LEADERS: return {}
    ld = ob[LEADERS[n]]; a, b = life(ob[n]); out = {}
    for f in range(a, b + 1):
        loc, q, sc = leader_snap(ld, f); out[f] = (loc + q @ Vector((0, 0, sc[2])), loc_of(ob[n], f))
    return out
def scale_obj(o, k):
    c = fcs(o, 'scale')
    if not c: o.scale = [v * k for v in o.scale]; return
    for fc in c.values():
        for kp in fc.keyframe_points:
            kp.co[1] *= k; kp.handle_left[1] *= k; kp.handle_right[1] *= k
        fc.update()
skip = set(BOATS) | set(USES) | {'Common origin', 'Boatness'} | set(LEADERS.values())
skip |= {o.name for o in ob if o.name.startswith('Drum ') and ' engraved ' in o.name}
sig0 = L.all_curves_signature(skip=skip)

# ---- 1. resize boat names, group labels, common origin (leaders follow the label edge)
targets = {n: BOAT_CAP * ASC / CAP for n in BOATS + list(USES)}
co_box0 = bbox(ob['Common origin'], 1850)
targets['Common origin'] = med_asc(ob['Boatness'])
for n, tgt in targets.items():
    o = ob[n]; cur = med_asc(o); k = tgt / cur
    tips = leader_tips(n)
    scale_obj(o, k)
    for f, (tip, C) in tips.items():
        leader_set(ob[LEADERS[n]], f, C + (tip - C) * k)
    log['resize'][n] = dict(asc_px_before=round(cur, 1), asc_px_target=round(tgt, 1), k=round(k, 4))

# ---- 2. axis names: CAPITALS at 16 px cap height (one factor for the drum, measured on the front words)
drum = [o for o in ob if o.name.startswith('Drum ') and ' engraved ' in o.name]
front = [ob['Drum 1 engraved 00 size'], ob['Drum 2 engraved 00 age'], ob['Drum 3 engraved 00 speed']]
cap_now = statistics.median(asc_px(o, 300) / ASC * CAP for o in front)
kd = AXIS_CAP / cap_now
for o in drum:
    if o.data.users > 1: o.data = o.data.copy()
    o.data.body = o.data.body.upper(); o.data.size *= kd
log['drum'] = dict(words=len(drum), cap_px_before=round(cap_now, 1), k=round(kd, 4))

# ---- 3. screen shifts: common origin keeps its top-left corner; then every label inside title-safe while settled
def shift(n, dx, dy):
    o = ob[n]; a, b = life(o); tips = leader_tips(n)
    hold = (a - 1, b + 1)
    for i in range(3): LG._fc(o, 'location', i, hold)
    vals = {}
    for f in range(a, b + 1):
        s.frame_set(f); p = loc_of(o, f); r = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); u = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
        pr = (px(p + r * 1e-3) - px(p)).length / 1e-3; pu = (px(p + u * 1e-3) - px(p)).length / 1e-3
        vals[f] = (p, r * (dx / pr) - u * (dy / pu))
    for f, (p, d) in vals.items():
        LG._key(o, 'location', f, list(p + d), hold)
        if f in tips: leader_set(ob[LEADERS[n]], f, tips[f][0] + d)
    for fc in o.animation_data.action.fcurves: fc.update()
    log['shift'][n] = log['shift'].get(n, []) + [[round(dx, 1), round(dy, 1)]]
co_box1 = bbox(ob['Common origin'], 1850)
shift('Common origin', co_box0[0] - co_box1[0], co_box0[1] - co_box1[1])
for n in BOATS + list(USES) + ['Common origin', 'Boatness']:
    o = ob[n]; a, b = life(o); fr = [f for f in range(a, b + 1, 2) if alpha(o, f) > 0.5]
    boxes = {f: bbox(o, f) for f in fr}
    settled = [f for f in fr if f - 2 in boxes and abs((boxes[f][0] + boxes[f][2]) / 2 - (boxes[f - 2][0] + boxes[f - 2][2]) / 2) < 1.6
               and abs((boxes[f][1] + boxes[f][3]) / 2 - (boxes[f - 2][1] + boxes[f - 2][3]) / 2) < 1.6]
    if not settled: continue
    ovl = max(SAFE[0] - boxes[f][0] for f in settled); ovr = max(boxes[f][2] - SAFE[2] for f in settled)
    ovt = max(SAFE[1] - boxes[f][1] for f in settled); ovb = max(boxes[f][3] - SAFE[3] for f in settled)
    dx = (ovl + MARGIN) if ovl > 0 else (-(ovr + MARGIN) if ovr > 0 else 0)
    dy = (ovt + MARGIN) if ovt > 0 else (-(ovb + MARGIN) if ovb > 0 else 0)
    if dx or dy: shift(n, dx, dy)

# ---- 4. grow from a dot with the bounces, landing on the words
for n, (P, fv) in list(USES.items()) + [('Common origin', (CO_P, CO_FV))]:
    log['grow'][n] = {k: v for k, v in LG.grow_label(ob[n], None, P=P, first_visible=fv, bounce=True).items() if k in ('P', 'dot_frame', 'contacts', 'guard_frame', 'rest')}
for n in BOATS + list(USES) + ['Common origin', 'Boatness']: ob[n]['labels_applied'] = 1
log['others_unchanged'] = sig0 == L.all_curves_signature(skip=skip)
log['edit_s'] = round(time.time() - t0, 1)
json.dump(log, open(bpy.path.abspath('//../../../logs/c_labels.json'), 'w'), indent=1)
if '--nosave' not in sys.argv: bpy.ops.wm.save_mainfile()
print('LABELS', json.dumps(log))
