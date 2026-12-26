"""Frame-to-frame difference scan of a film segment.
python3 diff_scan.py FILM.mp4 START_SECONDS NFRAMES OUTPREFIX
Writes OUTPREFIX_cnt.npy (changed pixels >6/255 at 320x180) and _mean.npy, plus _bbox.npy
(row/col bounds of change at 320x180) and a 64x36 thumb per frame (_thumbs.npy).
Index i = difference between frame i and frame i-1 (i=0 vs previous frame of film)."""
import sys, subprocess as sp, numpy as np
film, ss, n, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
W, H = 320, 180
# start one frame earlier so index 0 diff is vs the previous film frame
cmd = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % (ss - 1/30), '-i', film, '-frames:v', str(n + 1),
       '-vf', 'scale=%d:%d:flags=area,format=gray' % (W, H), '-f', 'rawvideo', '-']
raw = sp.run(cmd, stdout=sp.PIPE, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
assert len(fr) == n + 1, len(fr)
d = np.abs(np.diff(fr, axis=0))
m = d > 6
cnt = m.reshape(n, -1).sum(1)
mean = d.reshape(n, -1).mean(1)
bbox = np.full((n, 4), -1)
for i in range(n):
    if cnt[i]:
        ys, xs = np.nonzero(m[i])
        bbox[i] = [ys.min(), ys.max(), xs.min(), xs.max()]
np.save(out + '_cnt.npy', cnt); np.save(out + '_mean.npy', mean); np.save(out + '_bbox.npy', bbox)
thumbs = fr[1:].reshape(n, 36, 5, 64, 5).mean((2, 4)).astype(np.uint8)
np.save(out + '_thumbs.npy', thumbs)
print('frames', n, 'changed(>20px)', int((cnt > 20).sum()))
