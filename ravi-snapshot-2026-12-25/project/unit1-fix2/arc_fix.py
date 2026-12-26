"""Unit 1 arc/grow/bounce label fix: per-frame bake -> minimal exact Bezier keys (jobs U1-ARC-*).
Pure Python, no Blender. Reads the REAL stored keys of Unit 1 (keys-FIX1.json, extracted read-only from
unit1-final/Atelier-Ravi-FIX1.blend by read_keys.py; FINAL holds identical actions for these objects).

  python3 arc_fix.py JOB_ID "OBJECT NAME"     -> spec/JOB_ID.json  (+ prints the proof)

Spec = builder data for kit/build_unit.py (U1-SCENE-FROM-CODE) and for the optional FIX2 patch session:
  channels[] = {path, index, extrapolation, keys (WHOLE sparse curve: Free handles on the new keys,
               stored keys outside the bake kept as they were), ref: old per-frame values f1..f1356}
  motion     = analytic grammar parameters recovered from the keys (launch L, landing, contacts, g, g_bounce,
               apex), and kit.sparse_keys.arc_keys_1d / grow_keys are proven to give the same curve.
Apply in Blender: kit.sparse_keys.apply_spec_channels(obj, spec) (asserts Blender's own evaluate() every frame).

Proof (all in plain Python, Blender's F-curve evaluation emulated in kit/sparse_keys.py, float32 storage,
auto handles recomputed as fc.update() would):
  1. new curve == old curve within 1e-5 u at every integer frame 1..1356 (motion blur off -> only integer frames render)
  2. analytic writers == decimated keys within 1e-5 at every frame
  3. sub-frame report (old bake was linear between frames; new is the true parabola) - info only
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import sparse_keys as S

FRAMES = list(range(1, 1357))          # scene frame_start..frame_end (dump-FIX1.json: 1..1356)
TOL = 1e-5


def main(job, name):
    t0 = time.time()
    d = json.load(open(os.path.join(HERE, 'keys-FIX1.json')))
    act = d['object_action'][name]
    users = [o for o, a in d['object_action'].items() if a == act]
    assert users == [name], 'action shared: %s' % users
    chans, rep = [], []
    for c in d['actions'][act]:
        assert c['extend'] == 0, 'expected constant extrapolation'
        old = c['keys']
        old_vals = [S.eval_fcurve(old, f) for f in FRAMES]
        if not S.baked_runs(old):
            chans.append(dict(path=c['path'], index=c['index'], extrapolation='CONSTANT', keys=old, unchanged=True,
                              ref=dict(frames=FRAMES, values=old_vals)))
            continue
        new, r = S.decimate_baked(old, FRAMES, tol=TOL)
        new, holds = S.drop_redundant_holds(new, FRAMES, old_vals, tol=TOL)
        new_upd = S.recalc_handles(new)                 # what Blender holds after fc.update()
        err, wf = S.max_error(new_upd, FRAMES, old_vals)
        assert err <= TOL, (c['path'], c['index'], err, wf)
        lo, hi = r['runs'][0]['frames']
        sub = [lo + i / 4 for i in range(int((hi - lo) * 4) + 1)]
        sub_err, _ = S.max_error(new_upd, sub, [S.eval_fcurve(old, f) for f in sub])
        chans.append(dict(path=c['path'], index=c['index'], extrapolation='CONSTANT', keys=new,
                          ref=dict(frames=FRAMES, values=old_vals)))
        rep.append(dict(channel='%s[%d]' % (c['path'], c['index']), keys_before=len(old), keys_after=len(new),
                        breaks=r['runs'][0]['breaks'], degrees=r['runs'][0]['degrees'],
                        dropped_hold_keys=[r['runs'][0]['dropped_hold_key']] + holds, max_err_int_frames=err, worst_frame=wf,
                        frames_checked=len(FRAMES), subframe_dev_vs_old_linear_bake=sub_err))
    # ---- analytic grammar recovered from the keys, and proven equal
    loc = {ch['index']: ch for ch in chans if ch['path'] == 'location'}
    sc = {ch['index']: ch for ch in chans if ch['path'] == 'scale'}
    zk = loc[2]['keys']; xk = loc[0]['keys']
    L = zk[0]['co'][0]; C = [k['co'][0] for k in zk[1:]]; T = C[0] - L
    hops = tuple(int(b - a) for a, b in zip(C[:-1], C[1:]))
    O = [loc[i]['keys'][0]['co'][1] for i in range(3)]; B = [loc[i]['keys'][1]['co'][1] for i in range(3)]
    s0 = (zk[0]['hr'][1] - zk[0]['co'][1]) / (zk[0]['hr'][0] - zk[0]['co'][0])
    g = 2 * (s0 - (B[2] - O[2]) / T) / T
    sv = (zk[1]['hr'][1] - zk[1]['co'][1]) / (zk[1]['hr'][0] - zk[1]['co'][0])
    gb = 2 * sv / hops[0]
    sk = sc[0]['keys']
    apex = next(k['co'][0] for k in sk if abs(k['co'][1] - 1.0) < 1e-6 and k['co'][0] > L)
    dot = next(k['co'][1] for k in sk if k['co'][0] == L)
    ana = {'z': S.arc_keys_1d(L, T, O[2], B[2], round(g, 6), hops, round(gb, 6)),
           'x': S.arc_keys_1d(L, T, O[0], B[0], 0.0), 'y': S.arc_keys_1d(L, T, O[1], B[1], 0.0),
           'scale': S.grow_keys(L, int(apex - L), dot=round(dot, 6))}
    win = list(range(int(L) - 1, int(C[-1]) + 1))
    ana_err = {}
    for ax, i in (('x', 0), ('y', 1), ('z', 2)):
        ana_err[ax] = S.max_error(ana[ax], win, [S.eval_fcurve(loc[i]['keys'], f) for f in win])[0]
    gw = list(range(int(L) - 1, int(apex) + 1))
    ana_err['scale'] = S.max_error(ana['scale'], gw, [S.eval_fcurve(sc[0]['keys'], f) for f in gw])[0]
    assert max(ana_err.values()) <= TOL, ana_err
    motion = dict(launch_frame=L, flight_frames=T, contacts=C, hops=list(hops), launch=O, landing=B,
                  g=round(g, 6), g_bounce=round(gb, 6), apex_frame=apex, dot=round(dot, 6),
                  analytic_vs_decimated_max_err=ana_err)
    spec = dict(job=job, object=name, action=act, source='unit1-final/Atelier-Ravi-FIX1.blend (read-only, via read_keys.py)',
                method='kit/sparse_keys.decimate_baked: one key per polynomial piece (launch, contacts, grow apex), '
                       'Free handles at 1/3 segment with exact slopes; stored non-baked keys kept',
                motion=motion, proof=rep, channels=chans)
    os.makedirs(os.path.join(HERE, 'spec'), exist_ok=True)
    out = os.path.join(HERE, 'spec', job + '.json')
    json.dump(spec, open(out, 'w'), indent=1)
    tot_b = sum(r['keys_before'] for r in rep); tot_a = sum(r['keys_after'] for r in rep)
    worst = max(r['max_err_int_frames'] for r in rep)
    print('%s %s: keys %d -> %d, max err %.2e over %d frames x %d channels; analytic %s; sub-frame dev %.2e; %.2fs -> %s'
          % (job, name, tot_b, tot_a, worst, len(FRAMES), len(rep), {k: '%.1e' % v for k, v in ana_err.items()},
             max(r['subframe_dev_vs_old_linear_bake'] for r in rep), time.time() - t0, os.path.relpath(out, HERE)))
    for r in rep:
        print('   ', r['channel'], r['keys_before'], '->', r['keys_after'], 'breaks', r['breaks'], 'deg', r['degrees'],
              'err %.2e' % r['max_err_int_frames'])
    print('    motion', json.dumps({k: v for k, v in motion.items() if k != 'analytic_vs_decimated_max_err'}))
    return spec


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
