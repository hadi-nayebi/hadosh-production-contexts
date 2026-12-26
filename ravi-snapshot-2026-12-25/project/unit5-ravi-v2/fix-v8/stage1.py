import bpy, json, sys, math
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
from mathutils import Vector, Matrix, Quaternion
sc = bpy.context.scene
O = Vector((3.7927, 2.2242, 1.0270))          # local origin (audit)
FAR = Vector((3.9355, 2.8962, 1.7850))       # distant origin (audit)
AX = [Vector(v).normalized() for v in ((.978, -.208, 0), (.117, .550, .827), (-.172, -.809, .562))]
# orthonormalise exactly (audit numbers are rounded)
ax_z = AX[2]; ax_x = (AX[0] - ax_z * AX[0].dot(ax_z)).normalized(); ax_y = ax_z.cross(ax_x)
print('AX check', ax_x, ax_y, ax_z, 'y vs audit', ax_y.dot(AX[1]))
R = Matrix((ax_x, ax_y, ax_z)).transposed()   # columns = axes; world = O + R @ local
M = Matrix.Translation(O) @ R.to_4x4() @ Matrix.Translation(-O)
Minv = M.inverted()

# ---- proof before: camera-relative matrices of sample objects at sample frames
cam = sc.camera
samples = [o for o in bpy.data.objects if o.parent is None][:40] + [cam]
before = {}
for f in (1, 441, 1101, 1800, 3236):
    sc.frame_set(f); ci = cam.matrix_world.inverted()
    before[f] = {o.name: ci @ o.matrix_world for o in samples}

# ---- FA-J2: re-frame. One rigid transform over every root + camera.
ff = bpy.data.objects.new('FILM_FRAME', None)
sc.collection.objects.link(ff); ff.hide_render = True
ff.matrix_world = Minv
bpy.context.view_layer.update()
roots = [o for o in bpy.data.objects if o.parent is None and o is not ff]
for o in roots:
    o.parent = ff
    o.matrix_parent_inverse = Matrix.Identity(4)
bpy.context.view_layer.update()
print('roots parented', len(roots))

# ---- Hubs (FA-J4 part): one per origin, identity rotation, world-fixed
hub_o = FF.hub('local', location=tuple(O))
hub_far = FF.hub('distant', location=tuple(FAR))
print('hubs', hub_o.location[:], hub_far.location[:])

# ---- proof after: relative matrices identical; grid axes now world
worst = 0.0
for f in (1, 441, 1101, 1800, 3236):
    sc.frame_set(f); ci = cam.matrix_world.inverted()
    for o in samples:
        d = ci @ o.matrix_world - before[f][o.name]
        worst = max(worst, max(abs(d[i][j]) for i in range(4) for j in range(4)))
print('RELATIVE MATRIX worst diff', worst)
sc.frame_set(441)
for g in ('Origin grid', 'Common grid'):
    go = next((o for o in bpy.data.objects if o.name.startswith(g) and o.parent and o.parent.name == 'FILM_FRAME'), None)
    print(g, 'root', go.name if go else None)
    print(g, 'loc', [round(x, 4) for x in go.matrix_world.translation],
          'axes', [[round(x, 3) for x in a] for a in FF.object_axes(go)],
          'basis err deg', round(FF.worst_basis_error(*FF.object_axes(go)), 3))
ax = bpy.data.objects.get('Axis size + 0')
print('Axis size + 0 z', [round(x, 3) for x in FF.object_axes(ax)[2]], 'loc', [round(x, 4) for x in ax.matrix_world.translation])

# ---- report grid alpha / scale windows + dash/arc/camera label facts for stage 2
def alpha(o):
    ad = o.animation_data
    if not ad or not ad.action: return None
    out = []
    for fc in ad.action.fcurves:
        if fc.data_path == 'color' and fc.array_index == 3:
            ks = [(round(k.co[0]), round(k.co[1], 3)) for k in fc.keyframe_points]
            out.append(ks)
    return out
rep = {}
for g in ('Origin grid', 'Common grid'):
    go = next(o for o in bpy.data.objects if o.name.startswith(g) and o.parent and o.parent.name == 'FILM_FRAME')
    rep[g] = dict(alpha=alpha(go), children=len(go.children),
                  child_alpha=[(c.name, alpha(c)) for c in go.children[:3]])
rep['dash'] = [o.name for o in bpy.data.objects if o.name.startswith(('Dash', 'Glow'))][:40]
rep['labels'] = [o.name for o in bpy.data.objects if 'pill' in o.name or o.type == 'FONT' or 'Tag' in o.name][:40]
rep['cam_keys'] = {fc.data_path: len(fc.keyframe_points) for fc in cam.animation_data.action.fcurves}
json.dump(rep, open('/tmp/u5/stage1.json', 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/Direction-05-Ravi-v8.blend', compress=True)
print('SAVED v8')
