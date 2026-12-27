"""Unit audio under Hadi's music rule: ONE continuous, unedited run of the score per unit, volume only;
voice takes placed whole (sample for sample), moved only by timing.remap_fn. Generalises
unit1-final/scripts/build_audio_final.py and unit2-ravi-v1/scripts/build_audio_u2v1.py.
numpy/soundfile are imported inside functions (system python3 has them; Blender's python may not).
"""
R = 48000; FPS = 30; SPF = R // FPS
LOUDNESS_TARGET = -14.5; LOUDNESS_TOL = 0.5; TRUE_PEAK_MAX = -1.0
# Ducking levels of Units 3-6 (clean-music/PLAN.md, TAIL-PLAN.md): music sits at DUCK_DB under voice
# and rises to GAP_DB in long voice gaps. Ramp profile measured Dec 23, 2026 from the shipped
# Units 3-5 envelopes (clean-music/units/u{3,4,5}-envelope.npy): rise is linear in dB at
# +10.0 dB/s (full 6 dB rise = 0.60 s, median segment 0.57 s between -24.7 and -19.0 dB);
# fall is linear in dB at about -150 dB/s (median segment 0.040 s, full fall ~40 ms).
DUCK_DB = -24.84; GAP_DB = -18.84; RISE_DB_PER_S = 10.0; FALL_DB_PER_S = 150.0

def envelope(gain_env, total, env_unit='sample'):
    """Volume-only gain curve over the unit's output samples. gain_env: [(position, gain), ...], linear between
    points, held flat before the first and after the last. env_unit 'sample' = output sample index (0-based);
    'frame' = unit frame number, 1-based like takes (frame 1 = sample 0). Empty/None -> all ones."""
    import numpy as np
    if not gain_env: return np.ones(total)
    pts = sorted((float((p - 1) * SPF if env_unit == 'frame' else p), float(g)) for p, g in gain_env)
    return np.interp(np.arange(total, dtype='float64'), [p for p, _ in pts], [g for _, g in pts])

def _order_from_pauses(n_orig, pauses):
    """Output frame -> original frame (1-based), same hold/trim semantics as
    clean-music/build_units.py order_from_pauses: hold (p,+d) repeats frame p d times;
    trim (p,-d) drops the d frames after p (successive trims at one p accumulate)."""
    hold = {}; drop = set(); cur = {}
    for p, d in sorted(pauses):
        if d > 0: hold[p] = hold.get(p, 0) + d
        else:
            s = cur.get(p, p)
            for f in range(s + 1, s + 1 - d): drop.add(f)
            cur[p] = s - d
    o = []
    for f in range(1, n_orig + 1):
        if f in drop: continue
        o.append(f); o += [f] * hold.get(f, 0)
    return o

def remap_envelope(env, pauses, orig_frames):
    """Apply a pause map to a per-sample envelope exactly as to the voice: each output frame
    takes the envelope samples of its original frame, so ducking stays under the moved takes.
    env must be orig_frames * SPF samples (the pre-pause unit length)."""
    import numpy as np
    env = np.asarray(env, dtype='float64')
    if len(env) != orig_frames * SPF:
        raise ValueError('envelope is %d samples, orig_frames=%d needs %d' % (len(env), orig_frames, orig_frames * SPF))
    order = _order_from_pauses(orig_frames, pauses)
    return env.reshape(orig_frames, SPF)[[f - 1 for f in order]].ravel()

def apply_fade_out(env, fade_start_sample):
    """Authored film-end fade (TAIL-PLAN Unit 14): raised-cosine amplitude multiplier from
    fade_start_sample, reaching EXACT silence (0.0) on the last sample. Samples before the
    fade are unchanged; the multiplier never rises. This is the only place the envelope may
    go below DUCK_DB. Returns a new array."""
    import numpy as np
    env = np.array(env, dtype='float64', copy=True); n = len(env); s = int(fade_start_sample)
    if not 0 <= s < n: raise ValueError('fade_start_sample %d outside envelope of %d samples' % (s, n))
    if s == n - 1:
        env[-1] = 0.0; return env
    t = np.arange(n - s, dtype='float64') / (n - 1 - s)
    env[s:] *= 0.5 * (1.0 + np.cos(np.pi * t))
    env[-1] = 0.0
    return env

def join_step_db(prev_env, env):
    """Envelope step across a seamless join, in dB: first sample of env minus last of prev_env.
    Target 0.00 (TAIL-PLAN proof step 2)."""
    import numpy as np
    return float(20 * np.log10(env[0]) - 20 * np.log10(prev_env[-1]))

def author_envelope(voice, pauses=(), orig_frames=None, start_db=None, prev_env=None,
                    thresh_db=-45.0, hangover_s=0.3, min_gap_s=1.0,
                    fade_start_sample=None, fade_s=None, hop=480):
    """Author a Units 7-14 music volume envelope from voice activity (clean-music/TAIL-PLAN.md).
    Units 7-14 have no Cut 16 curve to inherit, so the curve is derived from the voice stem:
    DUCK_DB (-24.84) under voice, rising at the measured Units 3-5 rate (+10 dB/s) to GAP_DB
    (-18.84) in voice gaps, falling at the measured rate (~150 dB/s, ~40 ms) so the music is
    ducked again as speech returns. Never below DUCK_DB and never above GAP_DB, except an
    authored fade-out (below). No boundary fades.

    voice: mono/stereo samples at 48 kHz, or a 1-D bool activity array (True = speaking).
    Activity = RMS over hop-sample blocks (default 480 = 10 ms) above thresh_db dBFS;
    inactive runs shorter than hangover_s are bridged (word gaps do not pump the music), and
    the music only rises in gaps of at least min_gap_s (default 1.0 s: idea/section pauses
    rise, sentence gaps stay ducked -- on Unit 5 this keeps the curve at the floor ~89% of
    the time, matching Units 3-5's 85-90%; set min_gap_s=0 to rise in every gap).
    The fall is pre-rolled so it completes as the voice returns.

    pauses/orig_frames: if the voice is still at its ORIGINAL timing, pass the pause map and
    original frame count; the envelope is authored on the original timing and then remapped
    frame-for-frame exactly as the voice will be (remap_envelope), so ducking stays under the
    moved takes. If the voice is already at final timing, pass neither.
    start_db / prev_env: seamless joins carry the curve across with a 0.00 dB step -- pass
    prev_env (previous unit's envelope) or its last value as start_db; sample 0 then equals
    that level exactly and ramps toward the target from there. Default start is DUCK_DB.
    fade_s / fade_start_sample: authored raised-cosine fade-out ending at exact silence on
    the last sample (Unit 14); fade_s is its duration in seconds. Applied after any pause
    remap. Returns per-sample gain (float64), ready for bed = recording x envelope and for
    verify_music_run via gain_env points if needed."""
    import numpy as np
    v = np.asarray(voice)
    if v.dtype == bool:
        act_samp = v
    else:
        v = v.astype('float64')
        if v.ndim == 2: v = v.mean(1)
        act_samp = None
    n = len(v)
    if pauses:
        if orig_frames is None: raise ValueError('pauses need orig_frames (voice at original timing)')
        if n != orig_frames * SPF:
            raise ValueError('voice is %d samples but orig_frames=%d is %d; pass the voice at original timing, or drop pauses if it is already final' % (n, orig_frames, orig_frames * SPF))
    if prev_env is not None:
        if start_db is not None: raise ValueError('pass prev_env or start_db, not both')
        start_db = float(20 * np.log10(prev_env[-1]))
    if start_db is None: start_db = DUCK_DB
    if not DUCK_DB - 1e-9 <= start_db <= GAP_DB + 1e-9:
        raise ValueError('start_db %.2f outside [DUCK_DB, GAP_DB]; a seamless join cannot start below the duck floor' % start_db)
    if fade_s is not None and fade_start_sample is not None:
        raise ValueError('pass fade_s or fade_start_sample, not both')
    nb = max(1, (n + hop - 1) // hop)
    if act_samp is not None:
        act = np.array([act_samp[i * hop:(i + 1) * hop].any() for i in range(nb)])
    else:
        pad = np.zeros(nb * hop); pad[:n] = v
        rms = np.sqrt((pad.reshape(nb, hop) ** 2).mean(1))
        act = 20 * np.log10(rms + 1e-12) > thresh_db
    # bridge short inactive runs (hangover), then mark target level per block
    a = act.copy(); i = 0
    while i < nb:
        if not a[i]:
            j = i
            while j < nb and not a[j]: j += 1
            if (j - i) * hop / R < hangover_s: a[i:j] = True
            i = j
        else: i += 1
    target = np.full(nb, DUCK_DB); i = 0
    while i < nb:
        if not a[i]:
            j = i
            while j < nb and not a[j]: j += 1
            if (j - i) * hop / R >= min_gap_s: target[i:j] = GAP_DB
            i = j
        else: i += 1
    # slew in dB at the measured rates; pre-roll the fall so it lands on the voice return:
    # look ahead fall_blocks and aim at DUCK_DB that early when the target is about to drop.
    rise = RISE_DB_PER_S * hop / R; fall = FALL_DB_PER_S * hop / R
    fall_blocks = int(np.ceil((GAP_DB - DUCK_DB) / fall))
    aim = target.copy()
    drops = np.where((target[:-1] == GAP_DB) & (target[1:] == DUCK_DB))[0] + 1
    for d0 in drops: aim[max(0, d0 - fall_blocks):d0] = DUCK_DB
    db = np.empty(nb); cur = start_db; db[0] = cur
    for i in range(1, nb):
        if aim[i] > cur: cur = min(aim[i], cur + rise)
        elif aim[i] < cur: cur = max(aim[i], cur - fall)
        db[i] = cur
    # block dB -> per-sample gain, linear in dB between block starts; sample 0 is start_db exact
    env = 10 ** (np.interp(np.arange(n, dtype='float64'), np.arange(nb) * hop, db) / 20)
    env[0] = 10 ** (start_db / 20)
    if pauses: env = remap_envelope(env, pauses, orig_frames)
    if fade_s is not None: fade_start_sample = max(0, len(env) - 1 - int(round(fade_s * R)))
    if fade_start_sample is not None: env = apply_fade_out(env, fade_start_sample)
    return env

def build_unit_audio(score_wav, takes, frames, out_wav, pauses=(), score_offset=0, gain=1.0,
                     gain_env=None, env_unit='sample', effects=(), end_fade='inclusive'):
    """takes: list of (wav_path, original_start_frame). Music starts at score_offset samples (to continue the
    previous unit's run) and is never cut inside the unit; a 10 ms fade only where the unit ends inside the score.
    gain_env: optional volume-only envelope on the score (see envelope()); bed = score x gain x envelope.
    effects: [(wav_path, output_sample_offset)] placed whole (stereo kept) into the mix, NOT into the music bed.
    end_fade: shape of the 10 ms end fade. 'inclusive' = linspace(1, 0, 480) (Unit 1 and later units);
    'exclusive' = linspace(1, 0, 481)[1:] (the shipped Unit 2 v1/FINAL build, build_audio_u2v1.py), so the
    locked Unit 2 mix is reproduced sample for sample. Volume only either way."""
    import numpy as np, soundfile as sf, json
    from timing import remap_fn
    W = remap_fn(list(pauses)); total = frames * SPF
    score, r = sf.read(score_wav, dtype='float64'); assert r == R
    if score.ndim == 1: score = score[:, None].repeat(2, 1)
    src = score[score_offset:]; n = min(len(src), total)
    env = envelope(gain_env, total, env_unit)
    bed = np.zeros((total, 2)); bed[:n] = src[:n] * gain * env[:n, None]
    fade = 480 if n < len(src) else 0
    if fade:
        assert end_fade in ('inclusive', 'exclusive'), end_fade
        ramp = np.linspace(1, 0, fade) if end_fade == 'inclusive' else np.linspace(1, 0, fade + 1)[1:]
        bed[n - fade:n] *= ramp[:, None]
    mix = bed.copy(); placed = []
    for path, f0 in takes:
        t, rr = sf.read(path, dtype='float64'); assert rr == R
        if t.ndim == 2: t = t.mean(1)
        a = (W(f0) - 1) * SPF; t = t[:max(0, total - a)]
        mix[a:a + len(t)] += t[:, None]
        placed.append(dict(take=path, old=f0, new=W(f0)))
    fx = []
    for path, off in effects:
        e, rr = sf.read(path, dtype='float64'); assert rr == R
        if e.ndim == 1: e = e[:, None].repeat(2, 1)
        off = int(off); e = e[:max(0, total - off)]
        mix[off:off + len(e)] += e
        fx.append(dict(wav=path, sample_offset=off, samples=len(e), frame=1 + off / SPF))
    sf.write(out_wav, mix, R, subtype='PCM_24'); sf.write(out_wav.replace('.wav', '-music-bed.wav'), bed, R, subtype='PCM_24')
    log = dict(frames=frames, score=score_wav, offset=score_offset, used=n, end_fade=fade, end_fade_shape=end_fade, gain=gain,
               next_unit_offset=score_offset + n, covers_unit=n >= total, takes=placed, peak=float(abs(mix).max()))
    if gain_env: log.update(gain_env=[list(p) for p in gain_env], env_unit=env_unit)
    if effects: log['effects'] = fx
    json.dump(log, open(out_wav.replace('.wav', '.json'), 'w'), indent=1)
    return log

def verify_music_run(bed_wav, score_wav, score_offset=0, gain=1.0, fade=480, gain_env=None, env_unit='sample', tol=1e-4):
    """Sample-exact proof that the bed is ONE untouched run (cross-correlation alone is fooled by quiet beds):
    bed == score[score_offset + i] x gain x envelope(i) for every sample i before the end fade. Only volume differs.
    With a gain_env, tol should be 1 LSB of PCM_24 (2**-23); the report gives max_err in LSB too."""
    import numpy as np, soundfile as sf
    bed, _ = sf.read(bed_wav, dtype='float64'); sc, _ = sf.read(score_wav, dtype='float64')
    if sc.ndim == 1: sc = sc[:, None].repeat(2, 1)
    n = min(len(bed), len(sc) - score_offset) - fade
    env = envelope(gain_env, n, env_unit)
    err = float(np.abs(bed[:n] - sc[score_offset:score_offset + n] * gain * env[:, None]).max())
    out = dict(ok=err < tol, max_err=err, max_err_lsb24=err * 2 ** 23, samples=n)
    if gain_env: out.update(envelope_points=len(gain_env), min_gain=float(env.min()), samples_below_unity=int((env < 1).sum()))
    return out

def loudness(path):
    """Integrated LUFS and true peak via ffmpeg ebur128."""
    import subprocess, re
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
    return dict(lufs=I, true_peak=P, ok=abs(I - LOUDNESS_TARGET) <= LOUDNESS_TOL and P <= TRUE_PEAK_MAX)

def loudness_span(path, start=None, end=None, stream='a:0'):
    """EBU R128 (ITU-R BS.1770-4) over [start, end) s of a file via ffmpeg ebur128 (ASM-LOUDNESS-GATE, Dec 25 2026).
    Returns integrated LUFS, LRA, true peak dBTP, max short-term (3 s) LUFS and the short-term series [(t, S)].
    Times in the series are relative to `start`. Trim with atrim (sample-accurate), not input seek."""
    import subprocess, re
    tr = ''
    if start is not None or end is not None:
        tr = 'atrim=%s%s,asetpts=PTS-STARTPTS,' % ('start=%.6f' % start if start is not None else '',
                                                  (':' if start is not None else '') + 'end=%.6f' % end if end is not None else '')
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-v', 'verbose', '-i', path, '-map', '0:' + stream, '-af',
                        tr + 'ebur128=peak=true:framelog=verbose', '-f', 'null', '-'], capture_output=True, text=True).stderr
    summ = e[e.rfind('Summary:'):]
    if not summ:
        raise RuntimeError('ebur128 produced no summary for %s' % path)
    I = float(re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', summ).group(1))
    LRA = float(re.search(r'LRA:\s+(-?[\d.]+) LU', summ).group(1))
    TP = float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', summ).group(1))
    ser = [(float(t), float(S)) for t, S in re.findall(r't:\s*([\d.]+)\s+TARGET:\S+ LUFS\s+M:\s*\S+\s+S:\s*(-?[\d.]+|-inf)', e)]  # frame log needs -v verbose (ffmpeg 9)
    st = [S for t, S in ser if t >= 3.0]          # first 3 s of the S window is partly empty
    return dict(lufs=I, lra=LRA, true_peak=TP, short_term_max=max(st) if st else None, short_term=ser)


def loudness_step_gate(step_delivered, step_reference, limit=1.0, same_tol=0.2):
    """Join loudness gate. PASS if |step| <= limit; FLAG if over the limit but the reference (shipped cut) already has
    the same step within same_tol (music rule: only volume may change, and Hadi judges a shipped step); else FAIL."""
    if abs(step_delivered) <= limit:
        return 'PASS'
    if step_reference is not None and abs(step_reference) > limit and abs(step_delivered - step_reference) <= same_tol:
        return 'FLAG'
    return 'FAIL'

def clicks(wav, thresh=0.25):
    """Sample-to-sample jumps larger than thresh (full scale = 1). Returns times in seconds."""
    import numpy as np, soundfile as sf
    a, r = sf.read(wav, dtype='float64'); a = a if a.ndim == 1 else a.mean(1)
    j = np.where(np.abs(np.diff(a)) > thresh)[0]
    return [round(i / r, 4) for i in j[:50]]

def selftest():
    """Audio self-test (system/audioenv python with numpy+soundfile; Blender's selftest can't import soundfile).
    Builds a synthetic unit and proves: plain build unchanged, envelope proof exact, a 1-LSB bed edit is caught,
    effect lands at its sample offset outside the bed."""
    import numpy as np, soundfile as sf, tempfile, os
    with tempfile.TemporaryDirectory(prefix='audio-selftest-') as d:
        rng = np.random.default_rng(3); ok = True
        def chk(name, c, det=''):
            nonlocal ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + name, det)
        sc = rng.uniform(-.3, .3, (R * 3, 2)); sf.write(d + '/s.wav', sc, R, subtype='PCM_24')
        v = np.zeros(R // 2); v[100] = .5; sf.write(d + '/v.wav', v, R, subtype='PCM_24')
        fx = np.zeros((4800, 2)); fx[0] = .25; sf.write(d + '/fx.wav', fx, R, subtype='PCM_24')
        o = d + '/a.wav'; build_unit_audio(d + '/s.wav', [(d + '/v.wav', 5)], 60, o, score_offset=SPF)
        r0 = verify_music_run(o.replace('.wav', '-music-bed.wav'), d + '/s.wav', score_offset=SPF, fade=480)
        chk('plain build: bed == score (old callers)', r0['ok'] and r0['max_err'] == 0, r0)
        E = [(20 * SPF, 1), (22 * SPF, 0), (30 * SPF, 0), (32 * SPF, 1)]
        o2 = d + '/b.wav'; lg = build_unit_audio(d + '/s.wav', [(d + '/v.wav', 5)], 60, o2, score_offset=SPF, gain_env=E, effects=[(d + '/fx.wav', 40 * SPF)])
        bw = o2.replace('.wav', '-music-bed.wav')
        r1 = verify_music_run(bw, d + '/s.wav', score_offset=SPF, fade=480, gain_env=E, tol=2 ** -23)
        chk('envelope build: bed == score x envelope within 1 LSB', r1['ok'], r1)
        Ef = [(21, 1), (23, 0), (31, 0), (33, 1)]
        chk('frame units == sample units', np.array_equal(envelope(Ef, 60 * SPF, 'frame'), envelope(E, 60 * SPF)))
        r2 = verify_music_run(bw, d + '/s.wav', score_offset=SPF, fade=480, tol=2 ** -23)
        chk('proof without the envelope fails (duck is detected)', not r2['ok'], round(r2['max_err'], 3))
        b, _ = sf.read(bw, dtype='float64'); b[25 * SPF + 7, 0] += 2 * 2 ** -23; sf.write(d + '/t.wav', b, R, subtype='PCM_24')
        r3 = verify_music_run(d + '/t.wav', d + '/s.wav', score_offset=SPF, fade=480, gain_env=E, tol=2 ** -23)
        b2, _ = sf.read(bw, dtype='float64'); b2[10 * SPF, 1] += 2 * 2 ** -23; sf.write(d + '/t2.wav', b2, R, subtype='PCM_24')
        r4 = verify_music_run(d + '/t2.wav', d + '/s.wav', score_offset=SPF, fade=480, gain_env=E, tol=2 ** -23)
        chk('a 2-LSB tamper is caught (inside duck and at unity)', not r3['ok'] and not r4['ok'])
        m, _ = sf.read(o2, dtype='float64')
        chk('effect at its sample offset, mix - bed', abs(m[40 * SPF, 0] - b[40 * SPF, 0] - .25) < 2 ** -22 and lg['effects'][0]['frame'] == 41)
        # author_envelope (Units 7-14): synthetic voice, speech / 2 s gap / speech / 0.5 s gap / speech
        rng2 = np.random.default_rng(7); vv = np.zeros(R * 6)
        for a, b_ in [(0, 2), (4, 5), (5.5, 6)]: vv[int(a * R):int(b_ * R)] = rng2.uniform(-.3, .3, int((b_ - a) * R))
        ae = author_envelope(vv); adb = 20 * np.log10(ae)
        chk('author: floor under voice, never below duck, never above gap',
            abs(adb[R] - DUCK_DB) < .01 and adb.min() >= DUCK_DB - 1e-9 and adb.max() <= GAP_DB + 1e-9,
            (round(float(adb.min()), 2), round(float(adb.max()), 2)))
        chk('author: rises at measured +10 dB/s to gap level in a long gap',
            abs(adb[int(2.3 * R)] - (DUCK_DB + 3.0)) < .15 and abs(adb[int(3.9 * R)] - GAP_DB) < .01,
            (round(float(adb[int(2.3 * R)]), 2), round(float(adb[int(3.9 * R)]), 2)))
        chk('author: fall pre-rolled, ducked again as voice returns; short gap stays ducked',
            abs(adb[4 * R] - DUCK_DB) < .2 and adb[int(5.25 * R)] < DUCK_DB + .5,
            (round(float(adb[4 * R]), 2), round(float(adb[int(5.25 * R)]), 2)))
        chk('author: seamless start carries previous level, 0.00 dB join step',
            abs(join_step_db(ae, author_envelope(vv, prev_env=ae))) < 1e-9 and
            abs(20 * np.log10(author_envelope(vv, start_db=-20.0)[0]) + 20.0) < 1e-9)
        # pause map: author on original timing (180 frames), hold frame 90 by 30, trim after 150 by 10
        vp = np.zeros(180 * SPF); vp[:60 * SPF] = rng2.uniform(-.3, .3, 60 * SPF); vp[120 * SPF:] = rng2.uniform(-.3, .3, 60 * SPF)
        pe = author_envelope(vp, pauses=[(90, 30), (150, -10)], orig_frames=180)
        chk('author+pauses: length remapped, ducking moves with voice',
            len(pe) == 200 * SPF and abs(20 * np.log10(pe[170 * SPF]) - DUCK_DB) < .01 and
            20 * np.log10(pe[100 * SPF]) > DUCK_DB + 3, len(pe) // SPF)
        fe = author_envelope(vv, fade_s=2.0)
        chk('author fade: exact silence on last sample, raised-cosine, pre-fade untouched',
            fe[-1] == 0.0 and np.array_equal(fe[:4 * R - 1], ae[:4 * R - 1]) and
            bool(np.all(np.diff(fe[4 * R:]) <= 1e-12)) and abs(fe[5 * R] / ae[5 * R] - .5) < .01,
            (float(fe[-1]), round(float(fe[5 * R] / ae[5 * R]), 3)))
        print('AUDIO SELFTEST', 'ALL OK' if ok else 'FAILED'); return ok

if __name__ == '__main__':
    import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
    sys.exit(0 if selftest() else 1)
