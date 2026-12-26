"""Seam + change check: decode each re-rendered segment and the same Cut 16 frames (yuv420p) and report per-frame max/mean diff."""
import subprocess as sp, numpy as np, json, sys, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
W = P + 'unit5-ravi-v1/'; FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF = 10157
FS = 1280 * 720 * 3 // 2
def dec(f, a=None, n=None):
    if a is None:
        raw = sp.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE, check=True).stdout
    else:
        i0 = OFF + a - 1
        raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.6f' % ((i0 - 2) / 30), '-i', f, '-vf', 'select=between(n\\,2\\,%d)' % (n + 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, FS)
out = {}
for seg in json.load(open(W + 'logs/segments.json')):
    f, a, b = seg
    s = dec(W + f).astype(int); c = dec(FILM, a, b - a + 1).astype(int)
    assert len(s) == len(c) == b - a + 1, (f, len(s), len(c))
    y = 1280 * 720
    rows = [(a + i, int(np.abs(s[i, :y] - c[i, :y]).max()), round(float(np.abs(s[i, :y] - c[i, :y]).mean()), 3)) for i in range(len(s))]
    out[f] = dict(first=rows[0], last=rows[-1], changed=[r[0] for r in rows if r[1] > 12], rows=rows)
    print(f, 'first', rows[0], 'last', rows[-1], 'changed frames (luma max>12):', out[f]['changed'][:3], '...', out[f]['changed'][-3:], len(out[f]['changed']))
json.dump(out, open(W + 'logs/seg_check.json', 'w'))
