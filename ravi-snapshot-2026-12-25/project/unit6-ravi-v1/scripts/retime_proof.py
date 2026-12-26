"""Prove the RETIMED scene == the v1 movie: rendered retimed frames vs v1 movie output frames (same index)."""
import sys, subprocess as sp, numpy as np, json, os
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit6-ravi-v1/')
V1 = W + 'deliver/Unit-06-Ravi-v1.mp4'
def frames(path, start=None, n=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-vf', 'select=between(n\\,%d\\,%d)' % (start - 1, start + n - 2), '-fps_mode', 'passthrough'] if start else []) + ['-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    return np.frombuffer(sp.run(cmd, stdout=sp.PIPE, check=True).stdout, np.uint8).reshape(-1, 720, 1280).astype(int)
res = {}
for a, b in [(378, 384), (1626, 1634), (2340, 2346)]:
    r = frames(W + f'work/seg/rt_{a}_{b}.mp4'); v = frames(V1, a, b - a + 1)
    res[f'{a}-{b}'] = [(a + i, round(float(np.abs(x - y).mean()), 3), int(np.abs(x - y).max())) for i, (x, y) in enumerate(zip(r, v))]
json.dump(res, open(W + 'logs/retime_proof.json', 'w'), indent=1); print(json.dumps(res))
