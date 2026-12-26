"""J9 + J7b: clean music beds for Units 3, 4, 5 (and plan check for 6) cut straight from the clean recording.
Rules (Hadi): each unit's music is ONE continuous unedited run of workshop-score; only volume changes; restarts only at
unit joins with an equal-power crossfade (placed in the first XF seconds of the incoming unit, so locked Unit 2 is
untouched); seamless joins continue exactly where the last unit was cut; sound effects never in the music.
Envelope per unit = the Cut 16 volume curve of that unit (fitted vs the recording, shutter removed exactly first,
knots every 400 samples), re-timed with the voice pause map (ducking stays under the moved voice), floored at the
under-voice duck level so baked fade-outs/fade-ins at old score ends and the old Unit 3 splice ramp no longer dip.
Bed = recording[p + n] x env[n] (x crossfade gains in the first XF s). Proof recomputed from the formula below."""
import numpy as np, soundfile as sf, json, os, sys
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); C = P + 'clean-music/'
R = 48000; SPF = 1600; K = 400; LEAD = 62 * SPF
REC, r = sf.read(C + 'src/workshop-score.f32.wav', dtype='float64'); assert r == R
XF = R                       # 1.0 s equal-power crossfade (Cut 16 1->2 precedent)
FLOOR = 10 ** (-24.84 / 20)   # under-voice duck level of Units 3-5 (median of fitted envelopes)
PLAN = json.load(open(C + 'logs/plan.json')) if os.path.exists(C + 'logs/plan.json') else None
SCORELEN = {u: sf.info(P + f'unit1-final/work/snd/0{u}/u{u}-score.wav').frames for u in (3, 4, 5, 6)}
KN = {u: np.load(C + f'units/env_u{u}_knots.npy') for u in (3, 4, 5, 6)}

def env_c16(u, tau):
    """Cut 16 envelope for unit u at sample tau of its score (tau may run past the score end -> next score start)."""
    tau = np.asarray(tau, 'float64'); out = np.empty_like(tau); L = SCORELEN[u]
    a = tau < L; out[a] = np.interp(tau[a], np.arange(len(KN[u])) * K, KN[u])
    if (~a).any(): out[~a] = np.interp(tau[~a] - L, np.arange(len(KN[u + 1])) * K, KN[u + 1])
    return out

def order_from_pauses(n_orig, pauses):
    """Output frame -> original frame (1-based). Hold (p,+d): frame p repeated d times. Trim (p,-d): drop next d frames."""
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
    return np.array(o)

def unit_env(u, n_orig, pauses, floor=FLOOR):
    order = order_from_pauses(n_orig, pauses)
    tau = LEAD + ((order[:, None] - 1) * SPF + np.arange(SPF)[None, :]).ravel()
    e = env_c16(u, tau); raw_min = float(e.min()); low = int((e < floor).sum())
    return np.maximum(e, floor), order, dict(frames=len(order), floor_dB=-24.84, raw_min_dB=round(20 * np.log10(max(raw_min, 1e-12)), 1),
                                              samples_raised_to_floor=low, seconds_raised=round(low / R, 2))

def bed(p, env, xf_from=None):
    n = len(env); b = REC[p:p + n] * env[:, None]
    assert p + n <= len(REC), 'run past end of recording'
    if xf_from is not None:
        th = np.linspace(0, np.pi / 2, XF, endpoint=False)
        b[:XF] = REC[p:p + XF] * (env[:XF] * np.sin(th))[:, None] + REC[xf_from:xf_from + XF] * (env[:XF] * np.cos(th))[:, None]
    return b

def proof(path, p, env, xf_from=None):
    a, _ = sf.read(path, dtype='float64'); ref = bed(p, env, xf_from)
    e = np.abs(a - ref).max(); return dict(max_err=float(e), max_err_lsb24=float(e * 2 ** 23), ok=bool(e <= 2 ** -23 * 1.01), samples=len(a))

if __name__ == '__main__':
    out = {}
    for u in map(int, sys.argv[1:]):
        c = PLAN['units'][str(u)]
        env, order, info = unit_env(u, c['orig_frames'], c['pauses'])
        assert len(order) == c['frames'], (len(order), c['frames'])
        xf = c.get('xf_from_sample')
        b = bed(c['p_sample'], env, xf)
        path = C + f'units/u{u}-clean-bed.wav'; sf.write(path, b, R, subtype='PCM_24')
        np.save(C + f'units/u{u}-envelope.npy', env.astype('float64'))
        info.update(p_sample=c['p_sample'], p_s=c['p_sample'] / R, ends_recording_s=(c['p_sample'] + len(env)) / R,
                    next_unit_p_sample=c['p_sample'] + len(env), crossfade_from_sample=xf, proof=proof(path, c['p_sample'], env, xf),
                    peak=float(np.abs(b).max()))
        out[u] = info; print(u, json.dumps(info))
    json.dump(out, open(C + f'logs/build_units_{"".join(sys.argv[1:])}.json', 'w'), indent=1)
