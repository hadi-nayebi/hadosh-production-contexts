# A/B two-way proof audio (proof only, never ships). One mix per candidate line A/B/C.
# Voice: v6 stem (u5-v2-voice.wav), words bit-identical, only room tone added/replaced.
#   G1 (speech edges 1594.0 -> 1647.7, v5b/v6 frames) becomes: tone | line speech | tone, region = 151 f
#   (= longest speech 97 f + 27 f gaps); shorter lines get equal larger gaps (A/B 94 f -> 28.5 f = 0.95 s, in range).
#   G2 +9 f (at 1706), G3 +8 f (1774), G4 +10 f (1855), G5 +9 f (1982): room tone inserts, PACING-v2.
# Line level: matched to the neighbour sentences (-13.6 LUFS) with a limiter so true peak stays <= -2.1 dBTP.
# Music: the v2 bed as one continuous slice (never cut); proof clip = new frames CLIP0..CLIP1.
import subprocess, numpy as np, sys, json, os
SR = 48000; SPF = 1600
A = '/home/hatch/workspace/projects/section-zero-blender/'
AB = A + 'origin-grid/grammar/ab-voice/'
OUTD = A + 'origin-grid/grammar/ab/'
CLIP0, CLIP1 = 1440, 2150
def rd(p, extra=()):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, *extra, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True).stdout
    return np.frombuffer(raw, 'f4').reshape(-1, 2).copy()
def S(f): return int(round((f - 1) * SPF))
v = rd(A + 'unit5-ravi-v2/work/audio/u5-v2-voice.wav')
bed = rd(A + 'clean-music/units/u5-clean-bed.wav')
def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
def tone(n, a, z):
    """n samples of the voice's own room tone from [S(a),S(z)), tiled with 20 ms equal-power crossfades."""
    src = v[S(a) + 960:S(z) - 960]; fx = 960; t = np.linspace(0, 1, fx)[:, None]; out = src.copy()
    while len(out) < n:
        out = np.concatenate([out[:-fx], out[-fx:] * np.sqrt(1 - t) + src[:fx] * np.sqrt(t), src[fx:]])
    return out[:n].copy()
def edge_fade(x, n=480):
    t = np.linspace(0, 1, n)[:, None]; x[:n] *= np.sqrt(t); x[-n:] *= np.sqrt(t[::-1]); return x
def speech_bounds(x, thr=-42.):
    hop = 480; e = np.array([db(x[i:i + hop]) for i in range(0, len(x) - hop, hop)])
    on = np.where(e > thr)[0]; return on[0] * hop, (on[-1] + 1) * hop
def lufs_tp(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = [l for l in r.splitlines() if l.strip().startswith('I:')][-1]; P = [l for l in r.splitlines() if 'Peak:' in l][-1]
    return float(I.split()[1]), float(P.split()[1])
REGION = 149 * SPF   # longest speech (C, 95.4 f) + ~27 f gaps; A/B gaps 28.3 f = 0.94 s (sentence range 0.7-0.95)
e0, e1 = S(1594.0 + 1), S(1647.7 + 1)          # speech edges (frame f starts at S(f); measured edges are frame-relative)
INS = [(1706, 9, 1698, 1712), (1774, 8, 1766, 1781), (1855, 10, 1853, 1868), (1982, 9, 1967, 1990)]
report = {}
for cand in sys.argv[1:] or ['A', 'B', 'C']:
    line = rd(AB + cand + '.wav')
    a, b = speech_bounds(line); sp = line[max(0, a - 240):b + 240].copy(); sp = edge_fade(sp, 240)
    # level match to the neighbour sentences, limiter for the -2.1 dBTP ceiling
    tmp = OUTD + 'tmp-%s.wav' % cand
    sp.astype('f4').tofile(tmp + '.f32')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', tmp + '.f32',
                    '-af', 'volume=2.9dB,alimiter=limit=0.76:attack=2:release=40:level=false', '-f', 'f32le', tmp + '.lim'], check=True)
    sp2 = np.fromfile(tmp + '.lim', 'f4').reshape(-1, 2)
    gap = (REGION - len(sp2)) // 2
    reg = tone(REGION, 1597, 1645); reg[gap:gap + len(sp2)] = reg[gap:gap + len(sp2)] * 0 + sp2
    # crossfade line into tone edges (240 samples already faded in sp2)
    vv = np.concatenate([v[:e0], reg, v[e1:]])
    shift = REGION - (e1 - e0)
    out = vv
    acc = shift
    for f, d, ta, tz in INS:
        cut = S(f) + acc
        out = np.concatenate([out[:cut], tone(d * SPF, ta, tz), out[cut:]]); acc += d * SPF
    s0, s1 = S(CLIP0), S(CLIP1 + 1)
    vc = out[s0:s1]; bc = bed[s0:s1]
    if len(bc) < len(vc): bc = np.concatenate([bc, np.zeros((len(vc) - len(bc), 2), 'f4')])
    mix = vc + bc
    wav = OUTD + 'ab-%s-mix.wav' % cand
    mix.astype('f4').tofile(tmp + '.mix')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', tmp + '.mix', '-c:a', 'pcm_f32le', wav], check=True)
    for ext in ('.f32', '.lim', '.mix'): os.remove(tmp + ext)
    sp2.astype('f4').tofile(tmp + '.line'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', tmp + '.line', OUTD + 'ab-%s-line-matched.wav' % cand], check=True); os.remove(tmp + '.line')
    li, lp = lufs_tp(OUTD + 'ab-%s-line-matched.wav' % cand)
    gap_s = (gap + 240) / SR
    report[cand] = dict(speech_frames=round((b - a) / SPF, 1), gap_each_side_s=round(gap_s, 3), line_lufs=li, line_true_peak=lp,
                        line_start_new_frame=round(1594.0 + 1 + (gap + 240) / SPF, 1), line_end_new_frame=round(1594.0 + 1 + (gap + len(sp2) - 240) / SPF, 1),
                        mix=wav, clip_frames=[CLIP0, CLIP1])
    print(cand, report[cand])
json.dump(report, open(OUTD + 'ab-audio.json', 'w'), indent=1)
