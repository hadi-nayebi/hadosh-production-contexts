"""Leader-fix splice (W12L): same as assemble_u5v1.py plus two re-rendered leader segments; audio = existing final mix, untouched."""
"""Assemble Unit-05-Ravi-v1.mp4 frame-exactly in yuv420p (no RGB round-trip).
Picture: Cut 16 Unit 5 frames (film index 10157 + F-1) except the re-rendered segments (seg list in logs/segments.json),
then the pauses (hold frame H for `add` extra frames). Audio (FINAL: clean-music/units/u5-clean-bed.wav): voice = Cut 16 voice slice with silence
inserted at each pause; bed = one continuous slice of the Cut 16 film bed from Unit 5's first sample, N frames long
(the clean-recording re-cut is job J9). Mix = bed + voice (Cut 16 film-mix is exactly bed + voice)."""
import sys, os, json, subprocess as sp, numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
W = P + 'unit5-ravi-v1/'
sys.path.insert(0, P + 'kit'); sys.path.insert(0, W + 'scripts')
import encode as ENC, wavio
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF = 10157; N0 = 3075
FS = 1280 * 720 * 3 // 2
segs = json.load(open(W + 'logs/segments.json')) + [['work/seg/leader_405.mp4', 405, 420], ['work/seg/leader_454.mp4', 454, 470]]      # [[mp4, first_frame, last_frame], ...] rendered frames a..b
pauses = json.load(open(W + 'logs/pauses.json'))      # [[H, add], ...]
src = {f: (FILM, 1) for f in range(1, N0 + 1)}   # overridden by segments; v1 uses one full re-render (seam check: splicing failed)
for f, a, b in segs:
    for g in range(a, b + 1): src[g] = (W + f, a)
order = []
for f in range(1, N0 + 1):
    order.append(f)
    for H, add in pauses:
        if f == H: order += [f] * add
N = len(order)
runs = []
for g in order:
    f, a = src[g]
    if runs and runs[-1][0] == f and runs[-1][2] == g - 1: runs[-1][2] = g
    elif runs and runs[-1][2] == g: runs.append([f, g, g, a])            # hold = repeat of the same frame
    else: runs.append([f, g, g, a])
# audio: re-use the FINAL mix unchanged (no rewrite)
assert os.path.exists(W + 'work/audio/u5-v1-mix.wav')
out = W + 'work/Unit-05-Ravi-v1-leader.mp4'
enc = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1280x720', '-r', '30', '-i', '-',
       '-i', W + 'work/audio/u5-v1-mix.wav', '-map', '0:v', '-map', '1:a', *ENC.VIDEO, '-threads', '1', *ENC.AUDIO, *ENC.MUX, out]
pe = sp.Popen(enc, stdin=sp.PIPE); tot = 0
for f, g0, g1, a in runs:
    n = g1 - g0 + 1
    if f == FILM:
        i0 = OFF + g0 - 1
        cmd = ['ffmpeg', '-v', 'error', '-threads', '1', '-ss', '%.6f' % ((i0 - 2) / 30), '-i', f, '-vf', 'select=between(n\\,2\\,%d)' % (n + 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']
    else:
        i0 = g0 - a
        cmd = ['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', 'select=between(n\\,%d\\,%d)' % (i0, i0 + n - 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']
    raw = sp.run(cmd, stdout=sp.PIPE, check=True).stdout
    assert len(raw) == n * FS, (f, g0, g1, len(raw) / FS)
    pe.stdin.write(raw); tot += n
pe.stdin.close(); assert pe.wait() == 0; assert tot == N
json.dump(dict(frames=N, pauses=pauses, segments=segs, runs=[[os.path.relpath(f, P), g0, g1] for f, g0, g1, _ in runs]), open(W + 'logs/assemble_leader.json', 'w'), indent=1)
print('assembled', N, 'frames,', len(runs), 'runs ->', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
