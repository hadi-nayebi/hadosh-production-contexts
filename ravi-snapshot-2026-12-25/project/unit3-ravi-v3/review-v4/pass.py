import subprocess, numpy as np, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
dl = os.path.join(D, '..', 'deliver')
A = os.path.join(dl, 'Unit-03-Ravi-v3b.mp4'); B = os.path.join(dl, 'Unit-03-Ravi-v4.mp4')
frames = sorted(set([1, 86, 380, 400, 420, 446, 466, 470, 500, 540, 560, 580, 600, 1249, 2000, 2680, 2890, 2930,
                     2976, 3010, 3047, 3240, 3283, 3331, 3360, 3800, 4084] + list(range(2893, 2918))))
os.makedirs(os.path.join(D, 'fr'), exist_ok=True)
sel = '+'.join('eq(n\\,%d)' % (f - 1) for f in frames)
W, H = 1280, 720
fc = ("[0:v]split=2[a][a2];[1:v]split=2[b][b2];[a][b]blend=all_mode=difference,format=gray[d];"
      "[a2]select='%s'[sa];[b2]select='%s'[sb]" % (sel, sel))
cmd = ['nice', '-n', '10', 'ffmpeg', '-v', 'error', '-threads', '1', '-i', A, '-i', B, '-filter_complex', fc,
       '-map', '[d]', '-f', 'rawvideo', '-pix_fmt', 'gray', 'pipe:1',
       '-map', '[sa]', '-fps_mode', 'passthrough', os.path.join(D, 'fr', 'v3b_%03d.png'),
       '-map', '[sb]', '-fps_mode', 'passthrough', os.path.join(D, 'fr', 'v4_%03d.png')]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
rows = []
acc = np.zeros((H, W), np.uint32)
n = 0
while True:
    buf = p.stdout.read(W * H)
    if len(buf) < W * H: break
    n += 1
    d = np.frombuffer(buf, np.uint8).reshape(H, W)
    m = d > 12
    cnt = int(m.sum())
    r = {'f': n, 'mean': round(float(d.mean()), 3), 'max': int(d.max()), 'px12': cnt}
    if cnt:
        ys, xs = np.nonzero(m)
        r['box'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        acc += m
    rows.append(r)
p.wait()
np.save(os.path.join(D, 'diffacc.npy'), acc)
json.dump({'frames_decoded': n, 'rows': rows, 'extracted': frames}, open(os.path.join(D, 'framediff.json'), 'w'))
# rename extracted
for pre in ('v3b', 'v4'):
    for i, f in enumerate(frames, 1):
        src = os.path.join(D, 'fr', '%s_%03d.png' % (pre, i))
        if os.path.exists(src): os.rename(src, os.path.join(D, 'fr', '%s_f%04d.png' % (pre, f)))
print('decoded', n, 'rc', p.returncode)
