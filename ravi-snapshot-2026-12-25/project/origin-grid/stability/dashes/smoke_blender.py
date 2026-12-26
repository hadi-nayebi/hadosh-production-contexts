"""Empty-scene check that the GN group equals dashmath (no film scene opened)."""
import bpy, sys, json, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/dashes')
import gn_screen_dash as gd, dashmath as dm
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
for o in list(sc.objects): bpy.data.objects.remove(o)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens, cam.data.sensor_width, cam.data.sensor_fit = 35, 36, 'HORIZONTAL'
A = bpy.data.objects.new('A', None); B = bpy.data.objects.new('B', None)
for o in (A, B): sc.collection.objects.link(o)
A.location = (0, 0, 0); B.location = (1.0, 0.3, 0.2)
ob = gd.make_dash_line('Dash test', A, B, cam, 50, 41, 0, 0.002)
out = []
for i, (loc, tgt) in enumerate((((0.5, -2.0, 0.6), (0.5, 0.15, 0.1)), ((0.9, -0.6, 0.4), (0.7, 0.2, 0.15)), ((1.3, 0.1, 0.35), (0.2, 0.05, 0.0)))):
    cam.location = loc
    d = Vector(tgt) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
    V = np.array([v.co[:] for v in me.vertices]); E = [tuple(e.vertices) for e in me.edges]
    par = list(range(len(V)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a_, b_ in E: par[f(a_)] = f(b_)
    comps = {}
    for vi in range(len(V)): comps.setdefault(f(vi), []).append(vi)
    M = [list(r) for r in cam.matrix_world]
    a0, b0 = np.array(A.location[:]), np.array(B.location[:]); u = (b0 - a0) / np.linalg.norm(b0 - a0)
    s_full, S, z, t = dm.screen_arc(a0, b0, M, n=4096)
    gn = []
    for vs in comps.values():
        tt = (V[vs] - a0) @ u / np.linalg.norm(b0 - a0)
        lo, hi = np.clip(tt.min(), 0, 1), np.clip(tt.max(), 0, 1)
        gn.append(float(np.interp(hi, t, s_full) - np.interp(lo, t, s_full)))
    gn.sort()
    py = sorted(L for k, L, cl, end in dm.runs(dm.mask_screen(s_full, 50, 41), s_full, S, z) if k == 'dash')
    out.append(dict(view=i, gn_dashes=len(gn), py_dashes=len(py), gn_interior_px=[round(x, 1) for x in gn[1:-1]][:12], line_px=round(float(s_full[-1]), 1)))
    ev.to_mesh_clear()
print('SMOKE', json.dumps(out))
