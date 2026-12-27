import bpy, sys, json
a = sys.argv[sys.argv.index('--') + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2])
s = bpy.context.scene; c = s.camera
rows = []; prev = None
for f in range(f0, f1 + 1):
    s.frame_set(f); m = c.matrix_world.copy()
    q = m.to_quaternion(); t = m.translation.copy()
    if prev:
        ang = prev[0].rotation_difference(q).angle * 57.29578
        rows.append([f, round(ang, 4), round((t - prev[1]).length, 5), [round(x, 4) for x in t]])
    prev = (q, t)
json.dump(rows, open(out, 'w'))
print('OK')
