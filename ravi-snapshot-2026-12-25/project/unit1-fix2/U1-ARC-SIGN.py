"""U1-ARC-SIGN (request H120/H121): LANGUAGE MODELS sign drop + bounce, per-frame bake -> minimal exact Bezier keys,
merged with U1-SIGN-KEEP (no shrink at f1123-1136; scale 1 to the end of Unit 1 and into Unit 2).

Object: 'B007 | On the back bench' (root empty of the whole sign; only animated object of the sign subtree).
Pure Python, no Blender. Input: keys-FIX1.json (real stored keys, read-only from Atelier-Ravi-FIX1.blend),
spec/u1-sign-keys.json (U1-SIGN-KEEP target), spec/u1-dead-channels.json (constant channels).

  python3 U1-ARC-SIGN.py   -> spec/U1-ARC-SIGN.json + proof/u1-arc-sign-proof.json, prints PASS

Channels in the spec (WHOLE curves, Free handles, constant extrapolation):
  location[2]  32 per-frame keys f985-1016 -> one key per polynomial piece (launch, contacts), exact slopes.
               Reference = FIX1 every frame 1..1356 (no picture change).
  scale[0..2]  FIX1: 985 (1e-4) -> 999 (1.0) grow, holds, 1123 -> 1136 shrink to 1e-4 (rule break).
               New: 985 -> 999 grow only, the stored FIX1 handle positions frozen as Free (so the grow curve is
               bit-identical), constant extrapolation holds 1.0 to the end. 1006/1123 hold keys and the 1136 shrink key
               are gone. Reference = FIX1 for f<=1123, 1.0 for f>=1123 (== U1-SIGN-KEEP spec evaluated).
  location[0], location[1]: constant 0.0 / 4.22 over all 32 keys -> NOT keyed; owned by spec/u1-dead-channels.json
               (omit F-curve, set static value). Listed here under `static` for completeness; asserted to match.

Method sources: kit/sparse_keys.py docstring (KIT-ARC-KEYS): Blender 4.3 manual Graph Editor F-Curve properties
(Bezier, Free handles, Constant extrapolation), Decimate (Allowed Change); fcurve.cc evaluation emulated.
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import sparse_keys as S

NAME = 'B007 | On the back bench'
FRAMES = list(range(1, 1357))
TOL = 1e-5
SHRINK_START = 1123


def main():
    t0 = time.time()
    d = json.load(open(os.path.join(HERE, 'keys-FIX1.json')))
    act = d['object_action'][NAME]
    assert [o for o, a in d['object_action'].items() if a == act] == [NAME], 'action shared'
    chans = {(c['path'], c['index']): c for c in d['actions'][act]}
    assert set(chans) == {('location', 0), ('location', 1), ('location', 2), ('scale', 0), ('scale', 1), ('scale', 2)}, chans.keys()
    for c in chans.values():
        assert c['extend'] == 0, 'expected constant extrapolation'

    keep = json.load(open(os.path.join(HERE, 'spec', 'u1-sign-keys.json')))
    dead = json.load(open(os.path.join(HERE, 'spec', 'u1-dead-channels.json')))
    dead_rows = dead if isinstance(dead, list) else next(v for v in dead.values() if isinstance(v, list))
    dead_b007 = {(r['path'], r['index']): r['value'] for r in dead_rows if r.get('owner') == NAME}

    out, proof = [], []

    # ---- location z: decimate the bake (drop + bounce)
    old = chans[('location', 2)]['keys']
    ref = [S.eval_fcurve(old, f) for f in FRAMES]
    new, r = S.decimate_baked(old, FRAMES, tol=TOL)
    new, holds = S.drop_redundant_holds(new, FRAMES, ref, tol=TOL)
    upd = S.recalc_handles(new)
    err, wf = S.max_error(upd, FRAMES, ref)
    assert err <= TOL, ('location[2]', err, wf)
    lo, hi = old[0]['co'][0], old[-1]['co'][0]
    sub = [lo + i / 4 for i in range(int((hi - lo) * 4) + 1)]
    sub_err, _ = S.max_error(upd, sub, [S.eval_fcurve(old, f) for f in sub])
    out.append(dict(path='location', index=2, extrapolation='CONSTANT', keys=new, ref=dict(frames=FRAMES, values=ref)))
    proof.append(dict(channel='location[2]', keys_before=len(old), keys_after=len(new), key_frames=[k['co'][0] for k in new],
                      breaks=r['runs'][0]['breaks'], degrees=r['runs'][0]['degrees'], max_err_int_frames=err, worst_frame=wf,
                      subframe_dev_vs_old_linear_bake=sub_err, reference='FIX1, unchanged picture'))

    # ---- scale: grow kept bit-identical, shrink removed, hold 1.0 by constant extrapolation
    for i in range(3):
        old = chans[('scale', i)]['keys']
        assert [k['co'][0] for k in old] == [985.0, 999.0, 1006.0, 1123.0, 1136.0], [k['co'][0] for k in old]
        assert abs(old[1]['co'][1] - 1.0) < 1e-6 and old[4]['co'][1] < 1e-3
        oldu = S.recalc_handles(old)                       # what Blender holds (auto-clamped)
        grow = [dict(k, hl=list(k['hl']), hr=list(k['hr']), h1='FREE', h2='FREE') for k in oldu[:2]]
        grow[1]['hr'] = [S.f32(grow[1]['co'][0] + 1.0 / 3), grow[1]['co'][1]]   # outgoing side unused (last key, constant)
        fix1 = [S.eval_fcurve(oldu, f) for f in FRAMES]
        target = [v if f <= SHRINK_START else 1.0 for f, v in zip(FRAMES, fix1)]
        err, wf = S.max_error(grow, FRAMES, target)
        assert err <= TOL, ('scale', i, err, wf)
        # independent check against the U1-SIGN-KEEP spec evaluated as Blender would (auto-clamped handles)
        kc = next(c for c in keep['channels'] if c['path'] == 'scale' and c['index'] == i)
        kk = S.recalc_handles([S.key(k['frame'], k['value'], k['ipo'], h1='AUTO_CLAMPED', h2='AUTO_CLAMPED') for k in kc['keys']])
        kerr, kwf = S.max_error(grow, FRAMES, [S.eval_fcurve(kk, f) for f in FRAMES])
        assert kerr <= TOL, ('vs sign-keep spec', i, kerr, kwf)
        grow_err = max(abs(S.eval_fcurve(grow, f) - S.eval_fcurve(oldu, f)) for f in [985 + j / 8 for j in range(0, 14 * 8 + 1)])
        assert grow_err == 0.0 or grow_err < 1e-7, grow_err
        last = min(S.eval_fcurve(grow, f) for f in range(999, 1357))
        assert last >= 1.0 - 1e-6, last
        out.append(dict(path='scale', index=i, extrapolation='CONSTANT', keys=grow, ref=dict(frames=FRAMES, values=target)))
        proof.append(dict(channel='scale[%d]' % i, keys_before=len(old), keys_after=len(grow), key_frames=[985.0, 999.0],
                          max_err_int_frames=err, worst_frame=wf, vs_sign_keep_spec=kerr, grow_subframe_dev=grow_err,
                          min_scale_f999_1356=last, reference='FIX1 to f1123, then 1.0 (sign never disappears)'))

    # ---- location x/y: constant, owned by dead-channels spec
    static = []
    for i in (0, 1):
        ks = chans[('location', i)]['keys']
        vals = {round(k['co'][1], 6) for k in ks}
        assert len(vals) == 1, vals
        assert ('location', i) in dead_b007 and abs(dead_b007[('location', i)] - ks[0]['co'][1]) < 1e-5, dead_b007
        static.append(dict(path='location', index=i, value=ks[0]['co'][1], owner_spec='spec/u1-dead-channels.json'))

    tot_b = sum(len(c['keys']) for c in chans.values()); tot_a = sum(len(c['keys']) for c in out)
    changed = [f for f in FRAMES if f > SHRINK_START]
    spec = dict(job='U1-ARC-SIGN', object=NAME, action=act,
                source='unit1-final/Atelier-Ravi-FIX1.blend (read-only, via read_keys.py) + spec/u1-sign-keys.json (U1-SIGN-KEEP)',
                method='kit/sparse_keys.decimate_baked on location[2] (one key per polynomial piece, Free handles, exact slopes); '
                       'scale = FIX1 grow keys 985/999 frozen as Free handles, shrink 1123-1136 and hold keys removed, '
                       'constant extrapolation holds 1.0 (Blender 4.3 manual F-Curve Extrapolation: Constant)',
                supersedes_for_object=['spec/u1-sign-keys.json'],
                builder_call='kit.sparse_keys.apply_spec_channels(obj, spec)  # asserts fcurve.evaluate() == ref every frame',
                channels=out, static=static,
                picture_change=dict(frames=[changed[0], changed[-1]], what='sign stays at full size instead of shrinking away; sign box only'),
                proof=proof)
    json.dump(spec, open(os.path.join(HERE, 'spec', 'U1-ARC-SIGN.json'), 'w'), indent=1)
    res = dict(job='U1-ARC-SIGN', result='PASS', keys_before=tot_b, keys_after=tot_a, frames_checked=len(FRAMES),
               worst_err=max(p['max_err_int_frames'] for p in proof), channels=proof, static=static, seconds=round(time.time() - t0, 2))
    os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'proof', 'u1-arc-sign-proof.json'), 'w'), indent=1)
    print('U1-ARC-SIGN PASS: keys %d -> %d keyed (+2 static channels), worst %.2e over %d frames' % (tot_b, tot_a, res['worst_err'], len(FRAMES)))
    for p in proof:
        print('  ', p['channel'], p['keys_before'], '->', p['keys_after'], p['key_frames'], 'err %.2e' % p['max_err_int_frames'])
    return res


if __name__ == '__main__':
    main()
