# W33: projected pixel jump of the turning houseboat if frames H+1..H+11 are dropped (read-only)
import bpy, sys
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera
names = ["houseboat | rim", "houseboat | line", "houseboat | detail", "houseboat | gold"]
W, Hh = 1280, 720
def proj(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for n in names:
        ob = bpy.data.objects[n].evaluated_get(dg)
        me = ob.to_mesh()
        mw = ob.matrix_world
        for v in me.vertices:
            c = w2c(sc, cam, mw @ v.co); pts.append((c.x * W, (1 - c.y) * Hh))
        ob.to_mesh_clear()
    return pts
def disp(a, b):
    pa, pb = proj(a), proj(b)
    d = [((x1-x0)**2 + (y1-y0)**2) ** 0.5 for (x0, y0), (x1, y1) in zip(pa, pb)]
    return max(d), sum(d)/len(d)
for H in (1584, 1600, 1610, 1612, 1613, 1614, 1617):
    m1, a1 = disp(H, H+1); m12, a12 = disp(H, H+12)
    print(f"H {H}: per-frame max {m1:.3f}px mean {a1:.3f}px | jump F{H}->F{H+12} max {m12:.2f}px mean {a12:.2f}px")
q0 = bpy.data.objects[names[0]]
for H in (1613,):
    sc.frame_set(H); qa = q0.rotation_quaternion.copy(); sc.frame_set(H+12); qb = q0.rotation_quaternion.copy()
    print("angle F%d->F%d deg" % (H, H+12), qa.rotation_difference(qb).angle * 57.2958)
sc.frame_set(1504); qa = q0.rotation_quaternion.copy(); sc.frame_set(1646); qb = q0.rotation_quaternion.copy()
print("angle F1504->F1646 deg", qa.rotation_difference(qb).angle * 57.2958)
# find when the houseboat turn starts/stops
fc = [f for f in q0.animation_data.action.fcurves if f.data_path == "rotation_quaternion" and f.array_index == 1][0]
v = [fc.evaluate(f) for f in range(1400, 1700)]
mov = [1400+i+1 for i in range(len(v)-1) if v[i+1] != v[i]]
print("houseboat q.x changes from F", mov[0], "to F", mov[-1], "count", len(mov))
