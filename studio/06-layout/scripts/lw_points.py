"""Export the layout world's surface points for the path measure (bake/points.npz).

Surfaces are sampled by area (a flat facade has few vertices; an area sample keeps the nearest surface measured).
Run: MESA_SHADER_CACHE_DISABLE=true python3.13 lw_points.py
"""
import os
import sys
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lw_common as C  # noqa: E402
import lw_world as Wd  # noqa: E402


def area_points(obs, step, cap=400000):
    P = []
    for ob in obs:
        me = ob.data
        M = np.array(ob.matrix_world)
        V = np.array([v.co for v in me.vertices])
        if len(V) == 0:
            continue
        V = V @ M[:3, :3].T + M[:3, 3]
        for poly in me.polygons:
            idx = list(poly.vertices)
            Q = V[idx]
            c = Q.mean(0)
            a = poly.area * float(np.linalg.det(M[:3, :3])) ** (2 / 3)
            k = int(min(60, max(1, a / step ** 2)))
            P.append(c)
            if k > 1:
                # fan samples between the centre and the corners
                for j in range(k - 1):
                    w = (j + 1) / k
                    P.append(c * (1 - w) + Q[j % len(Q)] * w)
    P = np.array(P) if P else np.zeros((0, 3))
    if len(P) > cap:
        P = P[np.random.default_rng(1).choice(len(P), cap, replace=False)]
    return P


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Wd.city()
    Wd.ground()
    Wd.her_block()
    Wd.her_rooms()
    Wd.house()
    Wd.station()
    Wd.harbour()
    Wd.region()
    def objs(cname):
        return [o for o in bpy.data.collections[cname].all_objects if o.type == 'MESH']
    out = {}
    out['city'] = area_points(objs('city') + [o for o in objs('ground') if o.name not in ('land', 'sea')], 12.0)
    out['facade'] = area_points(objs('herblock'), 0.5)
    out['rooms'] = area_points(objs('rooms'), 0.25)
    out['house'] = area_points(objs('house'), 0.5)
    out['office'] = area_points(objs('office'), 0.2)
    out['harbour'] = area_points(objs('harbour') + objs('station'), 4.0)
    terr = [o for o in objs('region')]
    R = area_points(terr, 800.0)
    gx = np.arange(-20000.0, 120001.0, 2000.0)
    GX, GY = np.meshgrid(gx, np.arange(-90000.0, 90001.0, 2000.0))
    sea = np.stack([GX.ravel(), GY.ravel(), np.zeros(GX.size)], 1)
    land = np.stack([np.linspace(-3000, 40, 60).repeat(60), np.tile(np.linspace(-3000, 3000, 60), 60), np.zeros(3600)], 1)
    out['region'] = np.concatenate([R, sea[sea[:, 0] > 40], land])
    d = np.load(C.ENV + '/bake/cloud_v2.npz') if os.path.exists(C.ENV + '/bake/cloud_v2.npz') else None
    f = C.ENV + '/blend/cloud_v2.blend'
    with bpy.data.libraries.load(f, link=True) as (src, dst):
        dst.meshes = src.meshes[:1]
    me = dst.meshes[0]
    V = np.array([v.co for v in me.vertices]) + np.array([-3150.0, 900.0, 0.0])
    out['cloud'] = V[::6]
    os.makedirs(C.BAKE, exist_ok=True)
    np.savez(os.path.join(C.BAKE, 'points.npz'), **out)
    for k, v in out.items():
        print(k, v.shape)


if __name__ == '__main__':
    main()
