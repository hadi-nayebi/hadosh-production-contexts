# W33 analysis: which channels drift in the hold, and are their objects visible (read-only)
import bpy
F = [1560, 1584, 1595, 1606, 1617, 1627]
moving = {}
for ob in bpy.data.objects:
    ad = ob.animation_data
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        v = [fc.evaluate(f) for f in range(1560, 1628)]
        if max(v) - min(v) > 0:
            moving.setdefault(ob.name, []).append((f"{fc.data_path}[{fc.array_index}]", v[0], v[-1], max(abs(v[i+1]-v[i]) for i in range(len(v)-1))))
sc = bpy.context.scene
for name, chans in moving.items():
    ob = bpy.data.objects[name]
    alphas = []
    for f in F:
        sc.frame_set(f)
        alphas.append(round(ob.color[3], 4))
    print("OBJ", name, "type", ob.type, "alpha@", dict(zip(F, alphas)), "hide_render", ob.hide_render)
    for c in chans: print("   ", c[0], f"{c[1]:.5f} -> {c[2]:.5f}  max step {c[3]:.3g}")
cam = sc.camera
print("CAM", cam.name if cam else None)
# keys around the hold for the drifting curves: interpolation type
for name in moving:
    ob = bpy.data.objects[name]
    for fc in ob.animation_data.action.fcurves:
        ks = [k for k in fc.keyframe_points if 1540 <= k.co[0] <= 1650]
        if ks and fc.data_path in ('location',):
            print("KEYS", name, fc.data_path, fc.array_index, len(ks), [ (round(k.co[0]),k.interpolation) for k in ks[:3]])
            break
