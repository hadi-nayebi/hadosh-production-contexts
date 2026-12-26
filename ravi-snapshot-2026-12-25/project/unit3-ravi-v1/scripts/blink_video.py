"""Frame-diff blink scan of the delivered video: a 1-2 frame blink = frame i differs from both neighbours while the
neighbours (i-1, i+k+1) agree. Reports every candidate with its changed-pixel counts (320x180 gray, >12/255)."""
import subprocess as sp, numpy as np, json, sys
f = sys.argv[1]; W, H = 320, 180
raw = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', 'scale=%d:%d:flags=area,format=gray' % (W, H), '-f', 'rawvideo', '-'], stdout=sp.PIPE, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
cnt = lambda a, b: int((np.abs(fr[a] - fr[b]) > 12).sum())
hits = []
for k in (1, 2):
    for i in range(1, len(fr) - k):
        a, b = i - 1, i + k
        mid = max(cnt(a, i + j) for j in range(k))
        if mid > 40 and cnt(a, b) < mid * 0.15:
            hits.append(dict(frame=i + 1, length=k, changed_px=mid, neighbours_px=cnt(a, b)))
json.dump(dict(frames=len(fr), hits=hits), open(sys.argv[2], 'w'), indent=1)
print(len(fr), 'frames;', len(hits), 'candidates'); [print(h) for h in hits[:30]]
