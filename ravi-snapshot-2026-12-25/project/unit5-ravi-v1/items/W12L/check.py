"""Pixel checks for the leader fix: (a) every frame outside 405-420 / 454-470 identical to the pre-leader file,
(b) inside, per-frame change in the leader regions (no one-frame jump), compared with the pre-leader pop."""
import subprocess as sp, numpy as np, json, sys
W = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/'
A = W + 'deliver/Unit-05-Ravi-v1-pre-leader.mp4'; B = sys.argv[1]
FS = 1280 * 720 * 3 // 2
def stream(p):
    pr = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE)
    while True:
        b = pr.stdout.read(FS)
        if len(b) < FS: break
        yield np.frombuffer(b, np.uint8)
CH = set(range(405, 421)) | set(range(454, 471))
box = (slice(60, 560), slice(440, 960))   # leader + tag region (both tags)
res = dict(outside_max=0, outside_frames_diff=[], n=0, region_step_old={}, region_step_new={})
pa = pb = None
for i, (a, b) in enumerate(zip(stream(A), stream(B))):
    f = i + 1; res['n'] = f
    if f not in CH:
        d = int(np.abs(a.astype(int) - b.astype(int)).max())
        if d: res['outside_frames_diff'].append(f)
        res['outside_max'] = max(res['outside_max'], d)
    ya = a[:1280 * 720].reshape(720, 1280).astype(int); yb = b[:1280 * 720].reshape(720, 1280).astype(int)
    blk = lambda d: float(d.reshape(18, 40, 32, 40).mean(axis=(1, 3)).max())   # worst 40x40 block, mean |step|
    if 400 <= f <= 475 and pa is not None:
        res['region_step_old'][f] = round(blk(np.abs(ya - pa)), 2)
        res['region_step_new'][f] = round(blk(np.abs(yb - pb)), 2)
    pa, pb = ya, yb
json.dump(res, open(W + 'items/W12L/check.json', 'w'), indent=0)
print('frames', res['n'], 'outside max diff', res['outside_max'], 'frames differing outside', len(res['outside_frames_diff']))
for f in list(range(406, 420)) + list(range(455, 469)):
    print(f, 'old', res['region_step_old'][f], 'new', res['region_step_new'][f])
