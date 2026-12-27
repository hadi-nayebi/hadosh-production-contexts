"""U4-C2-ROWS-REDO per-frame check of every NE-4 splice channel (splice_keys entries of spec-c2-fill.json), frames 1..1962.

Pinned baseline: work/u4-spec-merge/spec-before/look.json (pre-merge v3-derived spec) + unit4-build/dump (v3, Blender-
evaluated look| channels). Live spec/ is used only to show the fill's own effect on the live spec (fill-on-live vs live).
Curves are evaluated with the kit evaluator kit/sparse_keys.eval_fcurve (Blender 4.3 fcurve.cc mirror), diffs in numpy.

Per spliced channel:
 (A) C3 side (1299..1962): fill-on-baseline AND fill-on-live equal the pinned baseline (<= 1e-6) on every frame
 (B) both sides (1..680, 1299..1962): fill-on-live equals live (<= 1e-6): the fill moves no C1/C3 frame of the merge target.
     C1 side is judged on live, not spec-before, because C1's end state (the f680 key) is owned by rows-A (merged in live);
     on spec-before, which lacks that key, a C2 splice necessarily reshapes the segment from the last C1 key (named
     dependency, reported as 'C1 dep' per channel, not a failure)
 (C) C3 side: fill-on-live vs v3 dump channel <= 1e-4 (float32 dump); baseline-vs-dump reported beside it
 (D) [judged on fill-on-live] every baseline event inside C2 (run of >= 3 keys 1 frame apart, e.g. the v3 glow pulse f1059-1073) is carried:
     the fill's lerp factor toward the event peak equals v3's on every event frame (<= 1e-5), peak value equal to v3's
 (E) [fill-on-live] inside C2 outside events: the fill sits on the word-timed plan (derived.NE-4.plan + rows-A colours): equal to the
     plan state on frames between two same-state plan keys, between the two state values on ramp frames, and equal to
     the last plan state from the last plan key to f1298 (a stray key or early return fails here)
 (F) the merge is rerunnable: applying the fill twice gives the same keys as once
cwd PROJ: render-slot/cpulock --job U4-C2-ROWS-REDO -- nice -n 15 python3 work/u4-c2-rows-redo/check_splice_frames.py [--fill P]
Exit 0 PASS, 1 any failure (each names channel, part and first frame), 2 refused (missing/malformed input).
"""
import argparse, copy, json, os, sys
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows'))
import c2lib as L
S = L.S
BASE = os.path.join(PROJ, 'work/u4-spec-merge/spec-before/look.json')
NF = 1962
FR = np.arange(1, NF + 1)
LO, HI = L.C2
OUT = (FR < LO) | (FR > HI)
C3 = FR > HI
C1 = FR < LO
_cache = {}


def curve(keys, extend='CONSTANT'):
    k = json.dumps([keys, extend], sort_keys=True, default=float)
    if k not in _cache:
        _cache[k] = np.array([S.eval_fcurve(keys, int(f), extend) for f in FR], float)
    return _cache[k]


def find(params, s):
    h = [c for c in params if c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index']]
    if len(h) != 1:
        raise L.Refused('%d params for %s %s %d' % (len(h), s['owner'], s['path'], s['index']))
    return h[0]


def runs_of_events(keys):
    ks = [k for k in keys if LO <= k['co'][0] <= HI]
    out, cur = [], []
    for k in ks:
        if cur and abs(k['co'][0] - cur[-1]['co'][0] - 1) < 1e-6:
            cur.append(k)
        else:
            if len(cur) >= 3:
                out.append(cur)
            cur = [k]
    if len(cur) >= 3:
        out.append(cur)
    return out


def first(mask):
    i = np.nonzero(mask)[0]
    return int(FR[i[0]]) if len(i) else None


def judge(fill, verbose=True):
    """-> list of failure strings ([] = PASS). Raises L.Refused on unusable input."""
    if not isinstance(fill, dict) or not isinstance(fill.get('entries'), list) or not fill['entries']:
        raise L.Refused('fill entries missing/empty')
    sp = [e for e in fill['entries'] if isinstance(e, dict) and e.get('op') == 'splice_keys']
    if not sp:
        raise L.Refused('fill has no splice_keys entries to judge')
    for e in sp:
        if not isinstance(e.get('select'), dict) or not isinstance(e.get('window'), list) or len(e['window']) != 2 \
                or not isinstance(e.get('value'), list) or not e['value']:
            raise L.Refused('splice entry %s malformed (select/window/value)' % e.get('row'))
    base = L.J(BASE)
    live = L.spec('look.json')
    fb = L.apply(sp, {'look.json': base})['look.json']
    fb2 = L.apply(sp, {'look.json': fb})['look.json']
    fl = L.apply(sp, {'look.json': live})['look.json']
    m, mw, pres, ch = L.dump('v3')
    ra = L.J(os.path.join(L.U4, 'spec-rows-A-fill.json'))['values']
    plan = (fill.get('derived') or {}).get('NE-4', {}).get('plan')
    if not isinstance(plan, dict) or not plan:
        raise L.Refused('fill derived.NE-4.plan missing')
    bad = []
    def F(msg):
        bad.append(msg)
        if verbose:
            print('FAIL', msg, flush=True)
    for e in sp:
        s = e['select']
        tag = '%s %s[%d]' % (s['owner'], s['path'].split('"')[1] if '"' in s['path'] else s['path'], s['index'])
        c0 = find(base['params'], s); cb = find(fb['params'], s); cb2 = find(fb2['params'], s)
        cl0 = find(live['params'], s); cl = find(fl['params'], s)
        a0 = curve(c0['keys'], c0.get('extend', 'CONSTANT')); ab = curve(cb['keys'], cb.get('extend', 'CONSTANT'))
        l0 = curve(cl0['keys'], cl0.get('extend', 'CONSTANT')); al = curve(cl['keys'], cl.get('extend', 'CONSTANT'))
        dA = np.maximum(np.abs(ab - a0), np.abs(al - a0)); dB = np.abs(al - l0); dep = float(np.abs(ab - a0)[C1].max())
        name = 'look|mat|%s|%s|%d' % (s['owner'], s['path'], s['index'])
        if name not in m['channels']:
            raise L.Refused('v3 dump has no channel %r' % name)
        dv = np.asarray(ch[:NF, m['channels'].index(name)], float)
        dC = np.abs(al - dv); d0 = np.abs(a0 - dv)
        okA = dA[C3].max() <= 1e-6; okB = dB[OUT].max() <= 1e-6; okC = dC[C3].max() <= 1e-4
        if not okA:
            F('%s (A) fill changes the pinned baseline on C3 by %.4g, first frame %s' % (tag, dA[C3].max(), first(C3 & (dA > 1e-6))))
        if not okB:
            F('%s (B) fill changes live spec outside C2 by %.4g, first frame %s' % (tag, dB[OUT].max(), first(OUT & (dB > 1e-6))))
        if not okC:
            F('%s (C) fill differs from v3 dump on C3 by %.4g, first frame %s (baseline vs dump %.3g)' % (
              tag, dC[C3].max(), first(C3 & (dC > 1e-4)), d0[C3].max()))
        # (D) baseline events carried
        evspan = np.zeros(NF, bool); nev = 0
        for run in runs_of_events(c0['keys']):
            nev += 1
            f0, f1 = int(run[0]['co'][0]), int(run[-1]['co'][0]); b0 = run[0]['co'][1]
            peak = max((k['co'][1] for k in run), key=lambda v: abs(v - b0))
            msk = (FR >= f0) & (FR <= f1); evspan |= msk
            P = al[f0 - 1]
            t3 = (a0[msk] - b0) / (peak - b0)
            tf = (al[msk] - P) / (peak - P) if abs(peak - P) > 1e-9 else np.full(msk.sum(), np.nan)
            err = np.nanmax(np.abs(tf - t3)) if not np.isnan(tf).all() else np.inf
            pk = np.abs(al[msk] - peak).min()
            if not (err <= 1e-5 and pk <= 1e-5 and abs(al[f1 - 1] - P) <= 1e-6):
                F('%s (D) v3 event f%d-%d not carried: lerp-factor err %.4g, peak miss %.4g (v3 peak %.4g, fill max %.4g)' % (
                  tag, f0, f1, err, pk, peak, al[msk].max()))
        # (E) plan states inside C2 outside events
        boat = s['owner'].split(' | ')[1]; mat = s['owner'].split(' | ')[2]
        on, off = (ra['tablet_cream'], ra['tablet_dim']) if mat == 'tablet' else (ra['focus_rgb_linear'], ra['context_rgb_linear'])
        pl = [(int(f), (on if r == 'F' else off)[s['index']]) for f, r in plan.get(boat, [])]
        if not pl:
            raise L.Refused('no NE-4 plan for boat %r' % boat)
        eE = 0.0; fE = None
        for (fa, va), (fz, vz) in zip(pl, pl[1:]):
            msk = (FR >= fa) & (FR <= fz) & ~evspan
            seg = al[msk]
            if abs(va - vz) < 1e-9:
                d = np.abs(seg - va)
            else:
                lo_, hi_ = min(va, vz), max(va, vz)
                d = np.maximum(lo_ - seg, 0) + np.maximum(seg - hi_, 0)
                d[0] = max(d[0], abs(seg[0] - va)); d[-1] = max(d[-1], abs(seg[-1] - vz))
            if d.max() > eE:
                eE = float(d.max()); fE = int(FR[msk][int(d.argmax())])
        fl_, vl_ = pl[-1]
        f0_, v0_ = pl[0]
        msk0 = (FR >= LO) & (FR <= f0_) & ~evspan
        d0p = np.abs(al[msk0] - v0_)
        if d0p.size and d0p.max() > eE:
            eE = float(d0p.max()); fE = int(FR[msk0][int(d0p.argmax())])
        msk = (FR >= fl_) & (FR <= HI) & ~evspan
        d = np.abs(al[msk] - vl_)
        if d.size and d.max() > eE:
            eE = float(d.max()); fE = int(FR[msk][int(d.argmax())])
        if eE > 1e-5:
            F('%s (E) off the word-timed plan by %.4g at f%s' % (tag, eE, fE))
        if cb2['keys'] != cb['keys']:
            F('%s (F) applying the fill twice changes the keys (%d vs %d): merge not rerunnable (window %s)' % (
              tag, len(cb2['keys']), len(cb['keys']), e['window']))
        if verbose:
            print('  %-46s A C3 %.2g | B out %.2g | C C3 %.2g (base-vs-dump %.2g) | D events %d | E %.2g | in-C2 vs base max %.3g | C1 dep %.3g' % (
                tag, dA[C3].max(), dB[OUT].max(), dC[C3].max(), d0[C3].max(), nev, eE, np.abs(al - a0)[~OUT].max(), dep), flush=True)
    if verbose:
        print('SPLICE CHANNELS', len(sp), 'FRAMES', NF, 'FAILURES', len(bad))
    return bad


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--fill', default=L.FILL); a = ap.parse_args()
    try:
        bad = judge(L.J(a.fill))
    except (L.Refused, KeyError, TypeError) as e:
        print('REFUSED', e); sys.exit(2)
    print('PASS' if not bad else 'FAIL %d' % len(bad)); sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
