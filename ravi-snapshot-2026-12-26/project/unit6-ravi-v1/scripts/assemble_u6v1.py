"""Assemble Unit-06-Ravi-v1.mp4 frame-exactly in yuv420p (no RGB round-trip). Model: unit5-ravi-v1/scripts/assemble_u5v1.py.
Picture: Cut 16 Unit 6 frames (film index 13232 + F-1) except re-rendered segments (logs/segments.json: [[mp4, a, b], ...]),
then pauses (logs/pauses.json: [[H, add], ...]; add>0 holds frame H for add extra frames, add<0 drops frames H+1..H+|add|).
Audio: voice = Cut 16 voice slice with silence inserted / removed at each pause (logs/pause_<H>.json:
voice_insert_sample_local or voice_cut_sample_local). Bed: B = clean-music/units/u6-clean-bed.wav (delivered);
A = Cut 16 film bed slice for Unit 6, laid untouched from the unit's first sample, padded with silence at the end (comparison only).
usage: python3 assemble_u6v1.py [--audio-only]"""
import sys, os, json, subprocess as sp, numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
W = P + 'unit6-ravi-v1/'
sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit5-ravi-v1/scripts')
import encode as ENC, wavio
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF = 13232; N0 = 2340
FS = 1280 * 720 * 3 // 2
segs = json.load(open(W + 'logs/segments.json')) if os.path.exists(W + 'logs/segments.json') else []
pauses = sorted(json.load(open(W + 'logs/pauses.json')))
if '--check-only' in sys.argv:
    aj = json.load(open(W + 'logs/assemble.json'))
    have = {tuple(x) for x in aj['segments']}; want = {tuple(x) for x in segs}
    miss = sorted(want - have); assert not miss, 'ASSEMBLY STALE: movie built without %s' % miss
    mv = os.path.getmtime(W + 'deliver/Unit-06-Ravi-v1.mp4')
    newer = [f for f, a, b in segs if os.path.getmtime(W + f) > mv]; assert not newer, ('segments newer than movie', newer)
    print('assembly check ok:', len(segs), 'segments all in movie'); sys.exit(0)
src = {f: (FILM, 1) for f in range(1, N0 + 1)}
for f, a, b in segs:
    for g in range(a, b + 1): src[g] = (W + f, a)
drop = set()
for H, add in pauses:
    if add < 0: drop |= set(range(H + 1, H + 1 - add))
order = []
for f in range(1, N0 + 1):
    if f in drop: continue
    order.append(f)
    for H, add in pauses:
        if f == H and add > 0: order += [f] * add
N = len(order)
json.dump(order, open(W + 'logs/order.json', 'w'))
# ---- audio
voice, sr = wavio.read(P + 'cut16-build/work/film-voice.wav', OFF * 1600, N0 * 1600)
parts = []; prev = 0
for H, add in pauses:
    pj = json.load(open(W + 'logs/pause_%d.json' % H))
    if add > 0:
        cut = pj['voice_insert_sample_local']; parts += [voice[prev:cut], np.zeros((add * 1600, 2))]; prev = cut
    else:
        cut = pj['voice_cut_sample_local']; n = -add * 1600
        assert np.abs(voice[cut:cut + n]).max() < 0.01, 'voice cut is not silence'
        parts.append(voice[prev:cut]); prev = cut + n
parts.append(voice[prev:]); v = np.concatenate(parts); assert len(v) == N * 1600, (len(v), N * 1600)
os.makedirs(W + 'work/audio', exist_ok=True)
wavio.write_f32(W + 'work/audio/u6-v1-voice.wav', v)
bedB, _ = wavio.read(P + 'clean-music/units/u6-clean-bed.wav')
assert len(bedB) == N * 1600, (len(bedB), N * 1600)
mixB = bedB + v; assert np.abs(mixB).max() < 1.0
wavio.write_f32(W + 'work/audio/u6-v1-mix-B.wav', mixB)
bedA, _ = wavio.read(P + 'cut16-build/work/film-bed.wav', OFF * 1600, N0 * 1600)
bedA = np.concatenate([bedA, np.zeros((max(0, N - N0) * 1600, 2))])[:N * 1600]
mixA = bedA + v; wavio.write_f32(W + 'work/audio/u6-v1-mix-A.wav', mixA)
print('audio ok', N, 'frames')
if '--audio-only' in sys.argv: sys.exit(0)
runs = []
for g in order:
    f, a = src[g]
    if runs and runs[-1][0] == f and runs[-1][2] == g - 1: runs[-1][2] = g
    else: runs.append([f, g, g, a])
out = W + 'deliver/Unit-06-Ravi-v1.mp4'
enc = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1280x720', '-r', '30', '-i', '-',
       '-i', W + 'work/audio/u6-v1-mix-B.wav', '-map', '0:v', '-map', '1:a', *ENC.VIDEO, '-threads', '1', *ENC.AUDIO, *ENC.MUX, out]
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
# Completeness gate (added Dec 23 after review FAIL 1: the 1910-1943 segment was rendered but left out of the movie).
# Every segment listed in logs/segments.json must be used in the assembly, for every one of its frames that survives the pauses.
used = {os.path.relpath(f, W) for f, _, _, _ in runs if f != FILM}
listed = {f for f, _, _ in segs}
missing = sorted(listed - used)
assert not missing, 'ASSEMBLY INCOMPLETE: segments in segments.json not used: %s' % missing
for f, a, b in segs:
    for g in range(a, b + 1):
        if g not in drop: assert src[g] == (W + f, a), ('segment frame not mapped', f, g)
for f, a, b in segs:
    assert os.path.getmtime(W + f) <= os.path.getmtime(out), ('segment newer than movie', f)
# Option A comparison: same picture, Cut 16 music (re-mux, no re-encode of video)
sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', out, '-i', W + 'work/audio/u6-v1-mix-A.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', *ENC.AUDIO, *ENC.MUX,
        W + 'deliver/Unit-06-Ravi-v1-musicA-compare.mp4'], check=True)
json.dump(dict(frames=N, pauses=pauses, segments=segs, runs=[[os.path.relpath(f, P), g0, g1] for f, g0, g1, _ in runs]), open(W + 'logs/assemble.json', 'w'), indent=1)
print('assembled', N, 'frames,', len(runs), 'runs ->', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
# Same gate, re-checkable later without re-assembling:  python3 assemble_u6v1.py --check-only (run before QA/delivery)
