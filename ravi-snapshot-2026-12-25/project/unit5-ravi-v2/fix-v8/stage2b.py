"""Unit 5 v8 stage 2b: FA-J5 camera, J6 grid windows, J9 holds, J10 tray, J18 join record.
Camera: keep old positions (re-framed), aim at world objects, up = world Z (no roll).
Holds become a slow orbit about the hub. Look-back keeps O centred."""
import bpy, json, sys, math
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
from mathutils import Vector, Matrix, Quaternion, Euler
exec(open('/tmp/u5/stage2a.py').read().split('# ---------------------------------------------------------------- FA-J3')[0].split('rep =')[0])
FRAMES = range(1, 3237)
cam = sc.camera
rep = {}

# tips (fixed) -> mean tip
tips = {}
for k in NAMES:
    hd = bpy.data.objects['Head | ' + k]
    m = world_at(hd, 3236); tips[k] = m.translation + m.col[2].xyz
MEAN = sum(tips.values(), Vector()) / len(tips)
rep['mean_tip'] = list(MEAN)

# ---- old camera path from fcurves
old_pos, old_quat = {}, {}
for f in FRAMES:
    m = world_at(cam, f)
    old_pos[f] = m.translation.copy(); old_quat[f] = m.to_quaternion()

def aim(pos, target):
    """Camera quaternion looking from pos at target, up as close to world Z as possible."""
    fwd = (target - pos).normalized()
    up = Vector((0, 0, 1))
    right = fwd.cross(up)
    if right.length < 1e-6:
        right = Vector((1, 0, 0))
    right.normalize()
    true_up = right.cross(fwd).normalized()
    # camera local: X right, Y up, Z toward viewer (-fwd)
    m = Matrix((right, true_up, -fwd)).transposed()
    return m.to_quaternion()

def target_at(f):
    # which world object the narration is about
    if f < 880: return O
    if f < 1354: return O.lerp(MEAN, .35)          # follow the arrows back
    if f < 1744: return O.lerp(FAR, .55)           # side view of the common run
    if f < 2225: return O                           # bend / local view
    if f < 2972: return MEAN                        # mean arrow / boatness
    return O                                        # look back to the local origin

pos = dict(old_pos)
# FA-J9: holds (camera identical >= 20 f) -> slow orbit about the hub, 3 deg over the hold
holds = []
f = 1
while f <= 3236:
    g = f
    while g < 3236 and (old_pos[g + 1] - old_pos[f]).length < 1e-6:
        g += 1
    if g - f >= 20:
        holds.append((f, g))
    f = g + 1
rep['holds'] = holds
for a, b in holds:
    hub = target_at((a + b) // 2)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        ang = math.radians(3.0) * (t * t * (3 - 2 * t) - .5)
        rot = Matrix.Rotation(ang, 4, 'Z')
        pos[f] = hub + rot @ (old_pos[f] - hub)
# FA-J5 look-back: keep O centred f2972-3236 (slide the camera so O is on the axis)
# aim handles centring; also ease the position path (no 16 px/frame steps)
for _ in range(2):
    sm = dict(pos)
    for f in range(2973, 3236):
        sm[f] = (pos[f - 1] + pos[f] * 2 + pos[f + 1]) / 4
    pos.update(sm)

quat = {f: aim(pos[f], target_at(f)) for f in FRAMES}
# continuity: keep quaternion sign consistent
prev = None
for f in FRAMES:
    q = quat[f]
    if prev is not None and q.dot(prev) < 0:
        q = Quaternion((-q.w, -q.x, -q.y, -q.z)); quat[f] = q
    prev = q
# write camera keys (parent-local: camera is a child of FILM_FRAME)
inv = cam.parent.matrix_world.inverted() @ cam.matrix_parent_inverse.inverted()
loc = {f: tuple(inv @ pos[f]) for f in FRAMES}
rot = {}
for f in FRAMES:
    q = inv.to_quaternion() @ quat[f]
    rot[f] = (q.w, q.x, q.y, q.z)
cam.rotation_mode = 'QUATERNION'
set_keys(cam, 'location', loc); set_keys(cam, 'rotation_quaternion', rot)
print('J5/J9 camera re-aimed, holds orbited', holds)


def set_alpha_keys(o, pts):
    """pts {frame: alpha}; replaces ONLY the color alpha channel."""
    ad = o.animation_data or o.animation_data_create()
    if not ad.action: ad.action = bpy.data.actions.new(o.name + 'Action')
    act = ad.action
    fc = act.fcurves.find('color', index=3)
    if fc: act.fcurves.remove(fc)
    fc = act.fcurves.new('color', index=3)
    fs = sorted(pts); fc.keyframe_points.add(len(fs))
    co = []
    for f in fs: co += [float(f), float(pts[f])]
    fc.keyframe_points.foreach_set('co', co)
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'; kp.handle_left = kp.handle_right = kp.co
    fc.update()

rep['windows']='done in slim.py (alpha envelopes)'
# ---- FA-J10: tray photo overlay f186-334. The 3D fan now sits in FILM_FRAME at O with
# world axes; the photo card is a camera-plane card. Keep the card, drop the mismatch by
# fading the photo out as the fan appears (the fan IS the tray fan, in world space).
photo = [o for o in bpy.data.objects if o.name.startswith('Memory 01')]
rep['photo_objects'] = [o.name for o in photo]
for o in photo:
    fc = fcurves(o).get(('color', 3))
    if not fc:
        continue
    pts = {int(k.co[0]): k.co[1] for k in fc.keyframe_points}
    for f in range(186, 217):
        pts[f] = fc.evaluate(f) * max(0.0, 1 - (f - 186) / 30.0)
    pts[334] = 0.0
    set_alpha_keys(o, pts)
print('J10 photo faded under the world fan f186-216')

json.dump(rep, open('/tmp/u5/stage2b.json', 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/Direction-05-Ravi-v8.blend', compress=True)
print('SAVED stage2b')
