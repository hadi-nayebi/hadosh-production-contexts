import subprocess as sp, numpy as np, json, os, csv, hashlib
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
F15 = P + '/cut15-build/out/Direction-Units-01-06-Cut-15.mp4'; F14 = P + '/cut14-build/out/Direction-Units-01-06-Cut-14.mp4'
U2 = P + '/unit2-final/Unit-02-FINAL.mp4'
def frames(path, a, n):  # a = 0-based first frame
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{a/30:.6f}', '-i', path, '-frames:v', str(n),
                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3).astype(np.int16)
out = {}
# re-encoded boundary frames vs Cut 14 (Unit 1 tail 1320-1355 and Unit 3 head 4138-4199 old)
a = frames(F14, 1320, 36); b = frames(F15, 1320, 36); d = np.abs(a - b).mean(axis=(1, 2, 3)); out['u1_tail_reencoded_meandiff_max'] = round(float(d.max()), 3)
a = frames(F14, 4138, 62); b = frames(F15, 4104, 62); d = np.abs(a - b).mean(axis=(1, 2, 3)); out['u3_head_reencoded_meandiff_max'] = round(float(d.max()), 3)
# Unit 2 in film vs Unit-02-FINAL.mp4 (sampled every 100 frames)
ds = []
for k in range(0, 2748, 250):
    ds.append(float(np.abs(frames(U2, k, 1) - frames(F15, 1356 + k, 1)).mean()))
out['u2_vs_final_meandiff_max'] = round(max(ds), 3)
# seams: mean diff across the cut vs within neighbours
def seam(first_new):
    f = frames(F15, first_new - 3, 6); d = [float(np.abs(f[i + 1] - f[i]).mean()) for i in range(5)]
    return dict(across=round(d[2], 2), within=[round(x, 2) for x in d[:2] + d[3:]])
out['seam_1_2'] = seam(1356); out['seam_2_3'] = seam(4104)
print(json.dumps(out))
