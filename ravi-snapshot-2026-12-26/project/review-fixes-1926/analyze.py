# One decode pass per film: per-frame PSNR vs old version, selected RGB frames (new+old),
# and a 640x360 gray stream for a tile-based arrowhead flicker detector.
# usage: analyze.py NAME NEW OLD|- FRAMES(comma, 1-based) [START END]
import sys, os, subprocess, json
import numpy as np
name, new, old, frames = sys.argv[1:5]
start = int(sys.argv[5]) if len(sys.argv) > 5 else 1
end = int(sys.argv[6]) if len(sys.argv) > 6 else None
D = os.path.dirname(os.path.abspath(__file__)) + '/' + name
os.makedirs(D + '/new', exist_ok=True); os.makedirs(D + '/old', exist_ok=True)
fr = sorted({int(x) for x in frames.split(',') if x})
sel = '+'.join(f'eq(n\\,{f - 1})' for f in fr)
W, H = 640, 360
trim = ''
if start > 1 or end:
    trim = f',trim=start_frame={start - 1}' + (f':end_frame={end}' if end else '') + ',setpts=PTS-STARTPTS'
cmd = ['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1', '-i', new]
if old != '-':
    cmd += ['-threads', '1', '-i', old]
    fc = (f'[0:v]split=3[a][b][c];[1:v]split=2[d][e];[a][d]psnr=stats_file={D}/psnr.txt[p];'
          f'[b]scale={W}:{H},format=gray{trim}[g];[c]select=\'{sel}\'[sn];[e]select=\'{sel}\'[so]')
    cmd += ['-filter_complex', fc, '-map', '[p]', '-f', 'null', '-',
            '-map', '[sn]', '-fps_mode', 'passthrough', D + '/new/%04d.png',
            '-map', '[so]', '-fps_mode', 'passthrough', D + '/old/%04d.png']
else:
    fc = f'[0:v]split=2[b][c];[b]scale={W}:{H},format=gray{trim}[g];[c]select=\'{sel}\'[sn]'
    cmd += ['-filter_complex', fc, '-map', '[sn]', '-fps_mode', 'passthrough', D + '/new/%04d.png']
cmd += ['-map', '[g]', '-f', 'rawvideo', 'pipe:1']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
TS = 16
ty, tx = H // TS + (H % TS > 0), W // TS
def tiles(a):
    a = a[:ty * TS] if a.shape[0] >= ty * TS else np.pad(a, ((0, ty * TS - a.shape[0]), (0, 0)))
    return a.reshape(ty, TS, tx, TS).mean(axis=(1, 3))
prev2 = prev = None
d, aba, idx = [], [], []
n = start - 1
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H:
        break
    n += 1
    f = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.int16)
    if prev is not None:
        d.append(tiles(np.abs(f - prev)).astype(np.float32)); idx.append(n)
        if prev2 is not None:
            # A-B-A score for the middle frame (n-1): both steps big, skip-step small
            s = np.minimum(np.abs(prev - prev2), np.abs(f - prev)) - np.abs(f - prev2)
            aba.append(tiles(np.clip(s, 0, None)).astype(np.float32))
    prev2, prev = prev, f
p.wait()
np.savez_compressed(D + '/tiles.npz', d=np.array(d), aba=np.array(aba), idx=np.array(idx))
os.makedirs(D, exist_ok=True)
json.dump({'frames_selected': fr, 'decoded_last': n, 'rc': p.returncode}, open(D + '/meta.json', 'w'))
print(name, 'decoded through frame', n, 'rc', p.returncode)
