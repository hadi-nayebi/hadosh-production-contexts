"""U4-C1-ROWS-B proof: per row, a check that FAILS v3 as-is and PASSES the fill.

Two evaluation routes for the same rule:
  * dump route  (Blender-evaluated): --dump DIR --label L  (v3 = unit4-build/dump v3; later the GEN dump)
  * fill route  (spec + fill overlaid, evaluated by kit/spec_eval = sparse_keys fcurve.cc mirror). The spec route
    is first validated against the v3 dump on the same objects/frames (model_agreement), so the plain-Python
    evaluation is proven equal to Blender on the v3 inputs before it judges the fill.
Exit 0 all expected verdicts, 1 otherwise, 2 input error (refused by name).
Run from PROJ: render-slot/cpulock --job U4-C1-ROWS-B -- nice -n 15 python3 work/u4-c1-rows-b/check_rows_b.py
"""
import copy, json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'work/u4-c1-rows-b'))
import spec_eval as E
import arrows as KA

U4 = os.path.join(ROOT, 'unit4-build')
REFV5_LIMIT = 0.02          # U4-REF-V5-DIFF-2 rule: max |p[f+1]-2p[f]+p[f-1]| f13-60 (u/frame^2)
ANISO_MAX = 0.01            # head world scale X/Y/Z equal within 1% (not squashed)
HEAD_RATIO = 8.5            # kit HEAD_LEN_PER_SHAFT_D
HUB_TOL = 1e-4
ZF0, ZF1 = 58, 87           # Z draw-on window (v3 root keys)


class InputError(Exception):
    pass


def J(p):
    if not os.path.isfile(p):
        raise InputError('missing input %s' % p)
    try:
        with open(p) as fh:
            return json.load(fh)
    except ValueError as e:
        raise InputError('malformed JSON %s: %s' % (p, e))


# ---------------------------------------------------------------- evaluation routes
def spec_world(layout, anim, names, frames):
    out = {n: [] for n in names}
    for f in frames:
        W = E.world_matrices(layout, anim, f, names)
        for n in names:
            out[n].append(W[n])
    return {n: np.array(v) for n, v in out.items()}


def dump_world(ddir, label, names, frames):
    from dumpio import load
    meta, idx, mw, pres, col, ch = load(ddir, label)
    out = {}
    for n in names:
        if n not in idx:
            raise InputError('dump %s has no object %r' % (label, n))
        M = np.zeros((len(frames), 4, 4)); M[:, 3, 3] = 1
        M[:, :3, :] = np.array(mw[[f - 1 for f in frames], idx[n]]).reshape(-1, 3, 4)
        out[n] = M
    return out


def second_diff(P, frames, lo, hi):
    """max |p[f+1]-2p[f]+p[f-1]| over f in (lo, hi) -- same rule as work/u4-ref-v5-diff-2/refv5_2_check.py."""
    best = (0.0, None)
    for i in range(1, len(frames) - 1):
        if lo < frames[i] < hi:
            v = float(np.linalg.norm(P[i + 1] - 2 * P[i] + P[i - 1]))
            if v > best[0]:
                best = (v, frames[i])
    return best


def second_diff_spec(layout, anim, owner, lo, hi):
    fr = list(range(lo, hi + 1))
    W = spec_world(layout, anim, [owner], fr)[owner]
    return second_diff(W[:, :3, 3], fr, lo, hi)


# ---------------------------------------------------------------- row checks (input: name -> (F,4,4) on frames)
def check_mg3(W, frames, hub_z):
    """Z draws up from the hub: spindle bottom on the hub every drawn frame, head never squashed (uniform world
    scale), head base never above the spindle top (rides the tip), head starts at the ~3% dot."""
    sp, hd = W['Spindle | inlay'], W['Arrowhead']
    bad = []
    for i, f in enumerate(frames):
        if not (ZF0 <= f <= ZF1):
            continue
        szz = np.linalg.norm(sp[i, :3, 2]); hs = np.linalg.norm(hd[i, :3, :3], axis=0)
        bottom = sp[i, 2, 3] - 1.19 * szz
        if abs(bottom - hub_z) > HUB_TOL:
            bad.append('f%d spindle bottom %.5f != hub %.5f' % (f, bottom, hub_z))
        if hs.max() > 1e-6 and (hs.max() - hs.min()) / hs.max() > ANISO_MAX:
            bad.append('f%d head squashed scale %s' % (f, np.round(hs, 4).tolist()))
        hbase = hd[i, 2, 3] - 0.108 * hs[2]
        top = sp[i, 2, 3] + 1.19 * szz
        if hbase > top + 1e-6:
            bad.append('f%d head base %.4f above spindle top %.4f' % (f, hbase, top))
    i0 = frames.index(ZF0)
    hs0 = np.linalg.norm(hd[i0, :3, :3], axis=0).max(); hsr = np.linalg.norm(hd[frames.index(ZF1), :3, :3], axis=0).max()
    if not hs0 <= 0.05 * hsr:
        bad.append('f%d head %.4f of rest (not grown from the dot)' % (ZF0, hs0 / max(hsr, 1e-9)))
    return bad


def check_ar4(W, frames, f_rest=100):
    sp, hd = W['Spindle | inlay'], W['Arrowhead']
    i = frames.index(f_rest)
    shaft_d = 0.018 * np.linalg.norm(sp[i, :3, 0])
    hl = 0.216 * np.linalg.norm(hd[i, :3, 2])
    r = hl / shaft_d
    tip = hd[i, 2, 3] + 0.108 * np.linalg.norm(hd[i, :3, 2])
    bad = []
    if abs(r - HEAD_RATIO) > 0.02 * HEAD_RATIO:
        bad.append('head/shaft %.3f != kit %.1f' % (r, HEAD_RATIO))
    return bad, r, tip


def check_refv5(W, frames, owner='Word | speedboat'):
    v = second_diff(W[owner][:, :3, 3], frames, 13, 60)
    return ([] if v[0] <= REFV5_LIMIT else ['second diff %.4f @f%s > %.2f' % (v[0], v[1], REFV5_LIMIT)]), v


def check_rdj28(anim, owner='Word | speedboat', per_bump=3):
    """sparse: every delta_location channel has <= per_bump keys per bump (no per-frame bump keys)."""
    bad = []
    chans = [c for c in anim['channels'] if c['owner'] == owner and c['path'] == 'delta_location']
    if not chans:
        return ['no delta_location channels on %s' % owner]
    for c in chans:
        ks = sorted(c['keys'], key=lambda k: k['co'][0])
        bumps = 0; prev0 = True
        for k in ks:
            z = abs(k['co'][1]) <= 1e-4
            if prev0 and not z:
                bumps += 1
            prev0 = z
        if bumps == 0 or len(ks) > per_bump * bumps:
            bad.append('delta_location[%d] %d keys for %d bump(s)' % (c['index'], len(ks), bumps))
    return bad


def overlay(anim, fill):
    ents = fill.get('entries')
    if not isinstance(ents, list) or not ents:
        raise InputError('fill entries missing/empty/not a list')
    a = copy.deepcopy(anim)
    for e in ents:
        if not isinstance(e, dict) or e.get('op') not in ('replace_channel', 'replace_hide_runs', 'requires_kit'):
            raise InputError('fill entry malformed: %r' % (e if not isinstance(e, dict) else e.get('op')))
        if e['op'] != 'replace_channel':
            continue
        s = e.get('select')
        if not isinstance(s, dict) or not all(isinstance(s.get(k), t) for k, t in (('owner', str), ('path', str), ('index', int))):
            raise InputError('fill entry select malformed: %r' % (s,))
        v = e.get('value')
        if not isinstance(v, dict) or v.get('owner') != s['owner'] or v.get('path') != s['path'] or v.get('index') != s['index']:
            raise InputError('fill entry value identity != select: %r' % (s,))
        a['channels'] = [c for c in a['channels'] if not (c['owner'] == s['owner'] and c['path'] == s['path']
                                                          and c['index'] == s['index'])]
        a['channels'].append(v)
    return a


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--fill', default=os.path.join(U4, 'spec-rows-B-fill.json'))
    ap.add_argument('--dump', default=os.path.join(U4, 'dump'))
    ap.add_argument('--label', default='v3')
    a = ap.parse_args(argv)
    try:
        layout = J(os.path.join(U4, 'spec/layout.json')); anim = J(os.path.join(U4, 'spec/anim.json'))
        fill = J(a.fill)
        if not isinstance(fill, dict):
            raise InputError('fill is not an object')
        names = ['Spindle | inlay', 'Arrowhead', 'Word | speedboat', 'B036 | Speed axis']
        frames = list(range(1, 121))
        Wd = dump_world(a.dump, a.label, names, frames)
        Ws = spec_world(layout, anim, names, frames)
        agree = max(float(np.abs(Wd[n][:, :3, :] - Ws[n][:, :3, :]).max()) for n in names)
        print('model_agreement spec-vs-%s max|dM| f1-120 %.2e' % (a.label, agree))
        if agree > 1e-4:
            raise InputError('spec model disagrees with the dump (%.2e): the fill route cannot be judged' % agree)
        hub_z = float(Wd['B036 | Speed axis'][frames.index(ZF1), 2, 3])
        Wf = spec_world(layout, overlay(anim, fill), names, frames)
    except InputError as e:
        print('INPUT ERROR:', e); return 2
    ok = True
    for tag, W, want in (('v3-dump', Wd, False), ('fill', Wf, True)):
        res = {}
        res['MG-3'] = check_mg3(W, frames, hub_z)
        b, r, tip = check_ar4(W, frames); res['AR-4'] = b
        b2, v = check_refv5(W, frames); res['CC-1/REFV5-2'] = b2
        for row, bad in res.items():
            verdict = 'PASS' if not bad else 'FAIL'
            print('%s %s %s %s' % (tag, row, verdict, ('; '.join(bad[:3]) + (' (+%d)' % (len(bad) - 3) if len(bad) > 3 else '')) if bad else ''))
            if (not bad) != want:
                ok = False
        print('%s AR-4 head/shaft %.3f tip_z %.5f; REFV5-2 worst %.4f @f%s' % (tag, r, tip, v[0], v[1]))
        if tag == 'fill':
            tip_fill = tip
        else:
            tip_v3 = tip
    if abs(tip_fill - tip_v3) > 1e-5:
        print('AR-4 tip moved %.6f (kit: tip never moves) FAIL' % (tip_fill - tip_v3)); ok = False
    else:
        print('AR-4 tip fixed |d| %.1e PASS' % abs(tip_fill - tip_v3))
    for tag, an, want in (('v3-spec', anim, False), ('fill', overlay(anim, fill), True)):
        bad = check_rdj28(an)
        print('%s RD-J28 %s %s' % (tag, 'PASS' if not bad else 'FAIL', '; '.join(bad)))
        if (not bad) != want:
            ok = False
    # SO-5 (spec level; builds only after the named kit change): every leaders.json item gets an exit ending <= f17
    lead = J(os.path.join(U4, 'spec/leaders.json'))
    ex = {e['select']['id']: e['value']['exit'] for e in fill['entries']
          if e.get('row') == 'SO-5' and e.get('op') == 'requires_kit'}
    for tag, getx, want in (('v3-spec', lambda it: it.get('exit'), False), ('fill', lambda it: ex.get(it['id']), True)):
        bad = []
        for it in lead['items']:
            x = getx(it)
            if not x:
                bad.append('%s no exit (drawn to the end)' % it['id'])
            elif x.get('mode') != 'fade' or x['frame'] + x['frames'] > 17:
                bad.append('%s exit %r ends after f17' % (it['id'], x))
        print('%s SO-5 %s %s' % (tag, 'PASS' if not bad else 'FAIL', '; '.join(bad)))
        if (not bad) != want:
            ok = False
    print('ALL EXPECTED' if ok else 'UNEXPECTED VERDICT')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
