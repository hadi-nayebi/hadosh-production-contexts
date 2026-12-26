"""Dump every object's world matrix + colour for every frame (read-only). blender -b X.blend -P dump_all.py -- out.npz"""
import bpy, sys, numpy as np
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
obs = sorted(bpy.data.objects, key=lambda o: o.name)
fr = range(sc.frame_start, sc.frame_end + 1)
M = np.zeros((len(fr), len(obs), 16), 'f4'); C = np.zeros((len(fr), len(obs), 4), 'f4')
for i, f in enumerate(fr):
    sc.frame_set(f)
    for j, o in enumerate(obs):
        M[i, j] = np.array(o.matrix_world, 'f4').ravel()
        C[i, j] = o.color[:]
np.savez_compressed(out, M=M, C=C, names=np.array([o.name for o in obs]), f0=sc.frame_start)
print('DUMPED', out, M.shape)
