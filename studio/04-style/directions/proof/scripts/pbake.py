"""Bake her block and the quay neighbours with the bible's pipeline (bbake: lightmap UVs, the key's soft cast
shadow and the contact AO baked by Cycles, then the full painted shading baked to a paint map), and save the baked
meshes as a library (bake/blocks_baked.blend; images beside it as PNG) that every proof frame appends.
usage: python3.13 pbake.py [res_core res_rest res_quay]"""
import sys
import math
import time
import json
import numpy as np
import bpy
import pkit as K
import pfacade as F
import bbake

D, A = K.D, K.A
t0 = time.time()
RES = [int(v) for v in sys.argv[1:4]] if len(sys.argv) > 3 else [4096, 4096, 8192]
sc = K.scene('bake', spp=16)
A.sky()
look = dict(F.LOOK_AG, haze_max=0.0)
M = F.painted_mats()
objs, recs = F.build_block(lambda n: M[n])
QM = F.quay_mats()
qb = F.quay_blocks()
qobjs = F.build_quay(qb, lambda n: QM[n])
groups = {}
for (g, m), ob in list(objs.items()) + list(qobjs.items()):
    groups.setdefault(g, []).append(ob)
# the key as a sun lamp of the afterglow's angular size, for the SHADOW bake only
ld = bpy.data.lights.new('key', 'SUN'); ld.angle = math.radians(10.0); ld.energy = 3.0
lo = bpy.data.objects.new('key', ld); sc.collection.objects.link(lo)
from mathutils import Vector
lo.rotation_euler = Vector(tuple(-np.array(A.sun_vec()))).to_track_quat('-Z', 'Y').to_euler()
# texel per group chosen so the paint map lands on the stated resolution
texels = {}
for i, g in enumerate(('blk_core', 'blk_rest', 'quay')):
    area = sum(bbake.mesh_area(o) for o in groups[g])
    texels[g] = math.sqrt(area / 0.55) / RES[i] * 1.002
print('TEXELS', {k: round(v * 100, 2) for k, v in texels.items()})
joined, stats = bbake.bake_groups(groups, look, texel=0.02, lm_div=4, sh_samples=16, ao_samples=12, outdir=K.BAKE, texels=texels)
print('STATS', json.dumps(stats, default=float))
# keep only the baked meshes (their UVs) and save them as the library
for ob in list(sc.objects):
    if ob.name not in joined:
        bpy.data.objects.remove(ob)
for ob in joined.values():
    ob.data.materials.clear()
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)
for im in list(bpy.data.images):
    bpy.data.images.remove(im)
bpy.ops.wm.save_as_mainfile(filepath=f'{K.BAKE}/blocks_baked.blend', compress=True)
import os
if os.path.exists(f'{K.BAKE}/blocks_baked.blend1'):
    os.remove(f'{K.BAKE}/blocks_baked.blend1')
json.dump(dict(stats=stats, texels_cm={k: round(v * 100, 2) for k, v in texels.items()}, total_s=round(time.time() - t0, 1),
               n_quay=len(qb)), open(f'{K.BAKE}/bake_stats.json', 'w'), indent=1, default=float)
print('DONE', round(time.time() - t0, 1))
