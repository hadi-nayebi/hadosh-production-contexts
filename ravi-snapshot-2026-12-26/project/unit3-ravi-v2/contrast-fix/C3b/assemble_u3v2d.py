"""Assemble Unit-03-Ravi-v1.mp4 frame-exactly in the yuv420p domain (no rgb round-trip: the Cut 16 lesson).
Picture = the full Unit 3 v1 re-render in 5 chunks (original Unit 3 numbering; the published R4 picture predates the sign). Then the C5 pauses: drop still frames P+1..P+|d|
for trims, hold frame P for d extra frames for the one lengthened pause. Same pause list as build_audio_u3v1.py.
Encode with the kit delivery preset (kit/encode.py), audio = work/audio/u3-v1.wav."""
import sys, os, json, subprocess as sp
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); import encode as ENC
W = P + 'unit3-ravi-v1/'; W2 = P + 'unit3-ravi-v2/'
AUDIO = os.environ.get('AUDIO')  # clean-music mix; None = picture only (audio waits on clean source)
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF = 4104
FS = 1280 * 720 * 3 // 2
PAUSES = [(420, -9), (855, -12), (1098, 11), (1648, -10), (3235, -8), (3480, -16), (4070, -17)]
N0 = 4145
segs = []   # full re-render with the current workshop set (permanent LANGUAGE MODELS sign) - see logs/checkpoint_build.md
for line in open(W + 'scripts/render_full.sh'):
    p = line.split()
    if len(p) == 4 and p[0][0] == 'f' and p[1].isdigit(): segs.append((W + 'work/seg/full/%s.mp4' % p[0], int(p[1]), int(p[2])))
src = {}
for f, a, b in segs:
    assert os.path.exists(f), f
    for g in range(a, b + 1): src[g] = (f, a)
V2SEG = [(W2 + 'work/seg/s1.mp4', 1508, 1536), (W2 + 'work/seg/s2.mp4', 2905, 3012), (W2 + 'work/seg/s3.mp4', 3958, 3994),
         # contrast fix (Dec 23 ~06:10 EST): re-rendered accents override s1/s2/s3 inside their ranges
         (W2 + 'contrast-fix/seg/c1.mp4', 1508, 1536), (W2 + 'contrast-fix/seg/c2.mp4', 2905, 2950), (W2 + 'contrast-fix/seg/c3.mp4', 3958, 3994),
         # C3b visible shimmer bead (Dec 23 ~06:40 EST): overrides c3 inside 3967..3989
         (W2 + 'contrast-fix/C3b/c3b.mp4', 3966, 3990)]
for f, a, b in V2SEG:
    assert os.path.exists(f), f
    for g in range(a + 1, b): src[g] = (f, a)   # keep first/last frame of each segment from v1 (seam check frames)
order = []
for f in range(1, N0 + 1):
    if any(p < f <= p - d for p, d in PAUSES if d < 0): continue
    order.append(f)
    for p, d in PAUSES:
        if d > 0 and f == p: order += [f] * d
assert sorted(src) == list(range(1, N0 + 1)), 'gap in coverage'
N = len(order); assert N == N0 + sum(d for _, d in PAUSES)
runs = []
for g in order:
    f, a = src[g]
    if runs and runs[-1][0] == f and runs[-1][2] == g - 1 and runs[-1][3] == 'run': runs[-1][2] = g
    elif runs and runs[-1][0] == f and runs[-1][2] == g and runs[-1][3] == 'hold': runs[-1][4] += 1
    elif runs and runs[-1][2] == g:   # a hold of the last frame
        runs.append([f, g, g, 'hold', 1, a])
    else: runs.append([f, g, g, 'run', 1, a])
out = W2 + 'contrast-fix/out/Unit-03-Ravi-v2d-PICTURE.mp4'; AUDIO = None
enc = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1280x720', '-r', '30', '-i', '-',
       *(['-i', AUDIO, '-map', '0:v', '-map', '1:a'] if AUDIO else ['-map', '0:v']), *ENC.VIDEO, '-threads', '2', *(ENC.AUDIO if AUDIO else []), *ENC.MUX, out]
pe = sp.Popen(enc, stdin=sp.PIPE); tot = 0
for f, g0, g1, kind, reps, a in runs:
    i0 = g0 - a; n = g1 - g0 + 1
    if f == FILM:
        cmd = ['ffmpeg', '-v', 'error', '-threads', '2', '-ss', '%.6f' % ((i0 - 2) / 30), '-i', f, '-vf', 'select=between(n\\,2\\,%d)' % (n + 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'] if i0 >= 2 else \
              ['ffmpeg', '-v', 'error', '-threads', '2', '-i', f, '-vf', 'select=between(n\\,%d\\,%d)' % (i0, i0 + n - 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']
    else:
        cmd = ['ffmpeg', '-v', 'error', '-threads', '2', '-i', f, '-vf', 'select=between(n\\,%d\\,%d)' % (i0, i0 + n - 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']
    raw = sp.run(cmd, stdout=sp.PIPE, check=True).stdout
    assert len(raw) == n * FS, (f, g0, g1, len(raw) / FS)
    pe.stdin.write(raw * reps if kind == 'hold' else raw); tot += n * (reps if kind == 'hold' else 1)
pe.stdin.close(); assert pe.wait() == 0
assert tot == N
json.dump(dict(frames=N, pauses=PAUSES, runs=[[os.path.relpath(f, P), g0, g1, kind, reps] for f, g0, g1, kind, reps, _ in runs]), open(W2 + 'contrast-fix/C3b/assemble.json', 'w'), indent=1)
print('assembled', N, 'frames from', len(runs), 'runs ->', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
