"""Verify the house-fix re-assembly (streams luma frame by frame). Frames are 1-based output numbers."""
import subprocess as sp, numpy as np, json, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
W = P + 'unit6-ravi-v1/'
NEW = W + 'deliver/Unit-06-Ravi-v1.mp4'; OLD = W + 'deliver/Unit-06-Ravi-v1-pre-housefix.mp4'
FS = 1280 * 720

def pipe(path):
    return sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=sp.PIPE)

pa, pb = pipe(NEW), pipe(OLD)
mean = []; mx = []; step = []; bri = []; prev = None; n = 0
while True:
    ra = pa.stdout.read(FS); rb = pb.stdout.read(FS)
    if len(ra) < FS or len(rb) < FS:
        assert len(ra) < FS and len(rb) < FS, 'length mismatch'; break
    a = np.frombuffer(ra, np.uint8).astype(np.int16); b = np.frombuffer(rb, np.uint8).astype(np.int16)
    d = np.abs(a - b); mean.append(d.mean()); mx.append(int(d.max())); bri.append(a.mean())
    if prev is not None: step.append(np.abs(a - prev).mean())
    prev = a; n += 1
mean = np.array(mean); mx = np.array(mx)
res = dict(frames=n)
changed = [i + 1 for i in range(n) if mean[i] > 0.05 or mx[i] > 40]
res['changed_vs_old_first_last_count'] = [changed[0], changed[-1], len(changed)] if changed else []
out = [i for i in range(n) if not (1916 <= i + 1 <= 1949)]
res['outside_max_mean_diff'] = round(float(mean[out].max()), 4); res['outside_max_px'] = int(mx[out].max())
res['inside_mean_diff_vs_old'] = {i + 1: round(float(mean[i]), 2) for i in range(1913, 1952)}
for s in (1916, 1950):
    k = s - 2
    nb = [step[j] for j in range(k - 10, k + 11) if j != k]
    res['seam_%d' % s] = dict(step=round(float(step[k]), 3), neighbours_median=round(float(np.median(nb)), 3),
                              neighbours_max=round(float(max(nb)), 3), bright_before=round(float(bri[s - 2]), 2), bright_after=round(float(bri[s - 1]), 2),
                              bright_shift_vs_neighbours=round(float(abs(bri[s - 1] - bri[s - 2]) - np.median([abs(bri[j + 1] - bri[j]) for j in range(k - 10, k + 11) if j != k])), 3))
json.dump(res, open(W + 'logs/verify_housefix.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
