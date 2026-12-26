"""Assemble Unit-02-Ravi-v1.mp4 frame-exactly from rendered pieces (later pieces override earlier ones), then encode
with the kit delivery preset (kit/encode.py: libx264 CRF 15, yuv420p, AAC 256k 48 kHz, +faststart, 2 threads)."""
import sys, os, json, subprocess as sp
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import encode as ENC
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-ravi-v1/')
S = W + 'work/seg/'
N = 2748
pieces = [  # (file, first new frame it holds, last) - in priority order, later wins
    (S + 's04.mp4', 361, 699), (S + 's06.mp4', 836, 1499), (S + 's10.mp4', 1768, 2748),          # pass 1: untouched stretches (pauses only)
    (S + 'pass3/n01.mp4', 1, 175), (S + 'pass3/n02.mp4', 176, 360), (S + 'pass3/n05.mp4', 700, 835),  # pass 3: sign, arcs, bounces
    (S + 'pass3/n07.mp4', 1500, 1750), (S + 'pass3/n09.mp4', 1751, 1800)]
for line in open(W + 'scripts/render_segments_pass4.sh'):
    p = line.split()
    if len(p) == 4 and p[0][0] == 'r' and p[1].isdigit(): pieces.append((S + 'pass4/%s.mp4' % p[0], int(p[1]), int(p[2])))
F = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-final/')
pieces += [(F + 'seg/f1.mp4', 1100, 1110), (F + 'seg/f2.mp4', 2396, 2424)]   # FINAL fixes: canoe blink, reader overshoot
if len(sys.argv) > 1 and sys.argv[1] == '--lookfix':      # whole-unit re-render after a fast-path change
    pieces.append((S + 'pass4/full.mp4', 1, N))
src = {}
for i, (f, a, b) in enumerate(pieces):
    assert os.path.exists(f), f
    for g in range(a, b + 1): src[g] = (f, a)
assert sorted(src) == list(range(1, N + 1)), 'gap in coverage'
runs = []
for g in range(1, N + 1):
    f, a = src[g]
    if runs and runs[-1][0] == f and runs[-1][2] == g - 1: runs[-1][2] = g
    else: runs.append([f, g, g, a])
out = F + 'Unit-02-FINAL.mp4'
enc = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', '30', '-i', '-',
       '-i', W + 'work/audio/u2-v1.wav', '-map', '0:v', '-map', '1:a', *ENC.VIDEO, '-threads', '2', *ENC.AUDIO, '-shortest', *ENC.MUX, out]
pe = sp.Popen(enc, stdin=sp.PIPE)
total = 0
for f, g0, g1, a in runs:
    i0 = g0 - a; n = g1 - g0 + 1
    raw = sp.run(['ffmpeg', '-v', 'error', '-threads', '2', '-i', f, '-vf', 'select=between(n\\,%d\\,%d)' % (i0, i0 + n - 1), '-fps_mode', 'passthrough',
                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE, check=True).stdout
    assert len(raw) == n * 1280 * 720 * 3, (f, g0, g1, len(raw) / (1280 * 720 * 3))
    pe.stdin.write(raw); total += n
pe.stdin.close(); assert pe.wait() == 0
json.dump(dict(runs=[[os.path.relpath(f, W), g0, g1] for f, g0, g1, _ in runs], frames=total), open(F + 'logs/assemble.json', 'w'), indent=1)
print('assembled', total, 'frames from', len(runs), 'runs ->', out, os.path.getsize(out) / 1e6, 'MB')
