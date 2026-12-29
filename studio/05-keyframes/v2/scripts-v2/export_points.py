"""Sample points of the world's surfaces for path_check.py (image-speed measure). Run with Blender's python:
MESA_SHADER_CACHE_DISABLE=true python3.13 export_points.py  -> ../points.npz (groups: city, near, deck, rooms, office)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import scene_setup, kfw as K, world as W, sets as S
scene_setup.setup(); W.build_all(); S.build_all()
rng = np.random.default_rng(7)
groups = {'city': ['city', 'city_far', 'trees', 'bridges', 'lamps', 'harbour', 'plant', 'pylons', 'hero_shells', 'ground'],
          'deck': ['deck_under', 'deck_face', 'deck_top'], 'rooms': ['rooms', 'people_open'], 'office': ['office', 'team_read']}
out = {}
for gname, names in groups.items():
    pts = []
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is None:
            continue
        me = ob.data
        co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        mw = np.array(ob.matrix_world, np.float32)
        co = co @ mw[:3, :3].T + mw[:3, 3]
        k = min(len(co), 40000 if gname != 'city' else 25000)
        pts.append(co[rng.choice(len(co), k, replace=False)])
    out[gname] = np.concatenate(pts)
    print(gname, out[gname].shape)
np.savez_compressed(os.path.join(K.ROOT, 'points.npz'), **out)
