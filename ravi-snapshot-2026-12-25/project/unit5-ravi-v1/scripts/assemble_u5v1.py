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
segs = json.load(open(W + 'logs/segments.json'))      # [[mp4, first_frame, last_frame], ...] rendered frames a..b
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
# ---- audio
voice, sr = wavio.read(P + 'cut16-build/work/film-voice.wav', OFF * 1600, N0 * 1600)
parts = []; prev = 0
for H, add in sorted(pauses):
    cut = json.load(open(W + 'logs/pause_%d.json' % H))['voice_insert_sample_local']
    parts += [voice[prev:cut], np.zeros((add * 1600, 2))]; prev = cut
parts.append(voice[prev:]); v = np.concatenate(parts); assert len(v) == N * 1600
bed, _ = wavio.read(P + 'clean-music/units/u5-clean-bed.wav')   # J9 clean recording run (one continuous run, volume only)
assert len(bed) == N * 1600, (len(bed), N * 1600)
os.makedirs(W + 'work/audio', exist_ok=True)
wavio.write_f32(W + 'work/audio/u5-v1-voice.wav', v); mix = bed + v; assert np.abs(mix).max() < 1.0
wavio.write_f32(W + 'work/audio/u5-v1-mix.wav', mix)
out = W + 'deliver/Unit-05-Ravi-v1.mp4'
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
json.dump(dict(frames=N, pauses=pauses, segments=segs, runs=[[os.path.relpath(f, P), g0, g1] for f, g0, g1, _ in runs]), open(W + 'logs/assemble.json', 'w'), indent=1)
print('assembled', N, 'frames,', len(runs), 'runs ->', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
