"""Unit 5 v7 voice+mix rebuild (job J03), parameterized by Hadi's A/B/C line choice. Prep: J49.

PACING-v2: G1 becomes tone|chosen line|tone (149 f slot, gaps 0.92-0.94 s, sentence range 0.7-0.95);
G2 +9, G3 +8, G4 +10, G5 +9, G6 +10 f room-tone inserts. Words bit-identical, voice only moves.
Line level: ab_audio.py proven method (volume + limiter), true peak <= -2.1 dBTP ceiling,
loudness checked against neighbour sentences (-13.6 LUFS). C take has a word flag
("buries with sets") - see ab-voice/NOTES.md; do not ship C without Hadi's listening check.
Music: one continuous clean run via clean-music/build_units.py (only volume envelope changes,
duck held through inserts); Unit 6 in-point shifts by the length delta, margin checked.
Total: 3095 + 95 + 46 = 3236 frames. A 151 f slot would give A/B gaps of 0.97 s, above the
0.95 s sentence ceiling, so the slot is 149 f. Picture re-timed to 3236 f in J50 (g3_build_u5v7.py + u5-timemap-v7.json).

Commands (J03, after Hadi chooses; default is dry-run, writes nothing):
  ~/workspace/tools/audioenv/bin/python origin-grid/grammar/build_u5_v7_voice_mix.py --choice A --dry-run
  ~/workspace/tools/audioenv/bin/python origin-grid/grammar/build_u5_v7_voice_mix.py --choice A --run
  (same with B or C; --force to overwrite existing v7 outputs)
"""
import argparse, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
SR, SPF = 48000, 1600
VOICE = P + 'unit5-ravi-v2/work/audio/u5-v2-voice.wav'
AB = P + 'origin-grid/grammar/ab-voice/'
OUTD = P + 'unit5-ravi-v2/work/audio/'
REGION = 149 * SPF - 480            # speech-edge slot; -480 samples makes total exactly 3236 f
E0, E1 = int(1593.0 * SPF), int(1646.7 * SPF)   # G1 speech edges measured J03: origin tail ends ~1593.0, 'Or' rise starts ~1646.7 (sample/SPF); span 53.7 f keeps shift exactly 95 f. J49's 1595/1648.7 cut 2 f into 'Or' (join step 0.35) and made the first gap 1.0 s
INS = [(1706, 9, 1698, 1712), (1774, 8, 1766, 1781), (1855, 10, 1853, 1868),
       (1982, 9, 1967, 1990), (2944, 10, 2938, 2950)]  # G2..G6 (v5b frame, +f, tone window)
FRAMES = 3236

def rd(p):
    x, r = sf.read(p, dtype='float64'); assert r == SR, (p, r); return x
def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
def S(f): return int(round((f - 1) * SPF))
def speech_bounds(x, thr=-42.):
    hop = 480; e = np.array([db(x[i:i + hop]) for i in range(0, len(x) - hop, hop)])
    on = np.where(e > thr)[0]; return on[0] * hop, (on[-1] + 1) * hop
def lufs_tp(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    return (float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]),
            float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]))

def validate(choice):
    for p in [VOICE, AB + choice + '.wav', P + 'clean-music/src/workshop-score.f32.wav',
              P + 'clean-music/logs/plan.json', P + 'origin-grid/grammar/PACING-v2.md']:
        assert os.path.exists(p), 'missing input ' + p
    v, line = rd(VOICE), rd(AB + choice + '.wav')
    assert len(v) == 3095 * SPF, len(v)
    a, b = speech_bounds(line); speech = (b - a + 480) / SPF
    gap_s = ((REGION - (b - a + 480)) // 2 + 240) / SR
    assert 0.70 <= gap_s <= 0.95, f'gap {gap_s:.3f}s outside sentence range'
    total = len(v) - (E1 - E0) + REGION + sum(d for _, d, _, _ in INS) * SPF
    assert total == FRAMES * SPF, total
    plan = json.load(open(P + 'clean-music/logs/plan.json'))['units']
    p5 = plan['5']['p_sample']; rec = sf.info(P + 'clean-music/src/workshop-score.f32.wav').frames
    u6_end_s = (p5 + total + 2346 * SPF) / SR
    rep = dict(choice=choice, frames=FRAMES, seconds=FRAMES / 30, line_speech_frames=round(speech, 1),
               gap_each_side_s=round(gap_s, 3), u6_inpoint_shift_s=round((FRAMES - 3095) / 30, 4),
               u6_music_end_s=round(u6_end_s, 2), margin_to_250s=round(250 - u6_end_s, 2),
               margin_to_recording_end_s=round(rec / SR - u6_end_s, 2))
    assert rep['margin_to_250s'] > 0 and rep['margin_to_recording_end_s'] > 0
    g3 = open(P + 'origin-grid/grammar/g3_build_u5v7.py').read()
    if '3330' in g3:
        rep['FLAG'] = 'g3_build_u5v7.py still mentions the superseded long timing; picture must be 3236 f (J50)'
    if choice == 'C':
        rep['FLAG_C'] = 'word flag "buries with sets" in every take; listening check / reword before shipping'
    return v, line, plan, rep

def tone(v, n, a, z):
    src = v[S(a) + 960:S(z) - 960]; fx = 960
    t = np.linspace(0, 1, fx)[:, None]; out = src.copy()
    while len(out) < n:
        out = np.concatenate([out[:-fx], out[-fx:] * np.sqrt(1 - t) + src[:fx] * np.sqrt(t), src[fx:]])
    return out[:n].copy()

def run(choice, v, line, plan, rep, force):
    outs = {k: OUTD + f'u5-v7{choice}-{k}.wav' for k in ('voice', 'bed', 'mix')}
    for p in outs.values():
        assert force or not os.path.exists(p), 'refusing overwrite ' + p + ' (use --force)'
    a, b = speech_bounds(line); sp = line[max(0, a - 240):b + 240].copy()
    t = np.linspace(0, 1, 240)[:, None]; sp[:240] *= np.sqrt(t); sp[-240:] *= np.sqrt(t[::-1])
    tmp = OUTD + f'tmp-v7{choice}'
    sp.astype('f4').tofile(tmp + '.f32')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2',
                    '-i', tmp + '.f32', '-af',
                    'volume=2.9dB,alimiter=limit=0.76:attack=2:release=40:level=false',
                    '-f', 'f32le', tmp + '.lim'], check=True)
    sp2 = np.fromfile(tmp + '.lim', 'f4').reshape(-1, 2).astype('float64')
    sf.write(tmp + '-line.wav', sp2.astype('float32'), SR, subtype='FLOAT')
    li, lp = lufs_tp(tmp + '-line.wav')
    assert lp <= -2.1 and -14.2 <= li <= -12.8, (li, lp)   # ceiling + neighbour -13.6 LUFS
    gap = (REGION - len(sp2)) // 2
    reg = tone(v, REGION, 1597, 1645); reg[gap:gap + len(sp2)] = sp2
    xf = np.linspace(0, 1, 240)[:, None]  # crossfade joins: origin tail decay in, 'Or' pre-onset out
    reg[:240] = v[E0:E0 + 240] * np.sqrt(1 - xf) + reg[:240] * np.sqrt(xf)
    reg[-240:] = reg[-240:] * np.sqrt(1 - xf) + v[E1 - 240:E1] * np.sqrt(xf)
    out = np.concatenate([v[:E0], reg, v[E1:]]); acc = REGION - (E1 - E0)
    for f, d, ta, tz in INS:
        cut = S(f) + acc
        out = np.concatenate([out[:cut], tone(v, d * SPF, ta, tz), out[cut:]]); acc += d * SPF
    assert len(out) == FRAMES * SPF
    # music: one continuous run, envelope duck held through inserts (build_units method)
    sys.path.insert(0, P + 'clean-music/'); import build_units as bu
    c = plan['5']; order_v2 = bu.order_from_pauses(c['orig_frames'], c['pauses'])
    holds = [(1610, 95)] + [(f, d) for f, d, _, _ in INS]
    new_p = [[int(order_v2[p - 1]), d] for p, d in holds]
    env, order, _ = bu.unit_env(5, c['orig_frames'], c['pauses'] + new_p)
    assert len(order) == FRAMES, len(order)
    bed = bu.bed(c['p_sample'], env, c['xf_from_sample'])
    sf.write(outs['voice'], out.astype('float32'), SR, subtype='FLOAT')
    sf.write(outs['bed'], bed, SR, subtype='PCM_24')
    sf.write(outs['mix'], (out + bed).astype('float32'), SR, subtype='FLOAT')
    for x in ('.f32', '.lim', '-line.wav'): os.remove(tmp + x)
    rep.update(line_lufs=li, line_true_peak=lp, outputs=outs, mix_lufs_tp=lufs_tp(outs['mix']))
    json.dump(rep, open(OUTD + f'u5-v7{choice}-audio.json', 'w'), indent=1)
    return rep

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--choice', choices='ABC', required=True)
    ap.add_argument('--run', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--force', action='store_true'); a = ap.parse_args()
    v, line, plan, rep = validate(a.choice)
    if a.run: rep = run(a.choice, v, line, plan, rep, a.force)
    print(json.dumps(rep, indent=1)); print('DRY-RUN OK - nothing written' if not a.run else 'WROTE v7' + a.choice)
