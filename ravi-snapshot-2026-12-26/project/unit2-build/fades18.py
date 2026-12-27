"""U2-INV-FADES-18: what each of FIX1's 18 compositor Mix-Fac intervals does to the picture. Plain Python, no Blender.

Sources (all measured, nothing assumed):
  - Fac per frame: the F-curve nodes["Mix"].inputs[0].default_value read straight from Picture-02-FIX1.blend
    (zstd -dc -> unit2-build/scratch/fix1-raw.blend; unit2-build/blendread.py, SDNA reader). Compared with the
    dissolve.py smoothstep rule only as a cross-check.
  - Copy visibility: each 'Clear plate | X' copy's hide_render keys (dump-FIX1.json, CONSTANT 2/4-key curves).
  - Original state in the live layer: evaluated dump fix1.pres.u8 (render presence) + fix1.mw.f32 (world scale).
  - Originals' 'dissolves' events (what the fast renderer, which drew the shipped FINAL, fades by colour alpha):
    IDProperty arrays read from the blend; v1 (scripts/apply_u2v1.py shrink_exit) removed the event from originals
    it turned into shrinks/grows, leaving it only on the copies (background=True).
  - Words: unit2-inventory/pacing/work/u2-words.json (faster-whisper on the shipped Unit 2 mix, FIX1 timeline;
    agrees with the locked Words.csv within ~5 frames per PACING.md).
Why the picture changes: Composite = MixRGB(Fac, ViewLayer, Under the prints) = live + Fac*(under - live).
Both layers share every non-actor object and every actor's mesh/material/parent; materials never read object colour
(no Object Info/Attribute node in the 114 actor materials). So the two layers differ only in actors whose render
visibility differs (live: presence & scale>1e-3; under: copy not hidden & same evaluated scale>1e-3). Pixels differ
from the one-layer picture on frame f iff Fac(f)>0 and that set is non-empty.
Run: python3 unit2-build/fades18.py   (writes unit2-build/spec/fades18.json)
"""
import json, os, sys, subprocess, numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'unit2-build')
from blendread import Blend

REF = P + 'unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend'
REF_SHA = 'c4b010e9f017fc9079c18d8abdc0609f1ec9ce26eaf5ba61e5057a8ea78500ce'
RAW = P + 'unit2-build/scratch/fix1-raw.blend'
D = P + 'unit2-build/dump/'
OUT = P + 'unit2-build/spec/fades18.json'
CP = 'Clear plate | '

def sha(p): return subprocess.check_output(['sha256sum', p]).split()[0].decode()

def main():
    assert sha(REF) == REF_SHA, 'reference changed'
    if not os.path.exists(RAW):
        with open(RAW, 'wb') as fh: subprocess.check_call(['zstd', '-dc', REF], stdout=fh)
    B = Blend(RAW)
    fac = [k for p, i, k in B.fcurves() if p == 'nodes["Mix"].inputs[0].default_value']
    assert len(fac) == 1, 'expected one Mix Fac curve'
    fac = {int(round(f)): v for f, v in fac[0]}
    inv = json.load(open(D + 'dump-FIX1.json'))
    objs = {o['name']: o for o in inv['objects']}
    comp = [c for c in inv['scene']['compositor_nodes']['anim']['fcurves']][0]
    intervals = [tuple(x) for x in comp['intervals']]
    assert len(fac) == comp['nkeys'] == 326, (len(fac), comp['nkeys'])
    assert abs(max(fac.values()) - comp['vmax']) < 1e-6, 'blend reader disagrees with the dump (vmax)'
    e = json.load(open(D + 'fix1.json')); keys = e['keys']; K = len(keys); F = e['n_frames']; kidx = {k: i for i, k in enumerate(keys)}
    pres = np.fromfile(D + 'fix1.pres.u8', np.uint8).reshape(F, K)
    mw = np.fromfile(D + 'fix1.mw.f32', np.float32).reshape(F, K, 12)
    scale = np.linalg.norm(mw.reshape(F, K, 3, 4)[:, :, :, :3], axis=2).min(axis=2)   # min axis world scale
    words = json.load(open(P + 'unit2-inventory/pacing/work/u2-words.json'))
    # originals still carrying a dissolve event (fast renderer fades these by colour alpha)
    orig_ev = {}
    fid = B.field('IDProperty', 'name')
    # map IDProperty arrays to objects is not needed: originals' colour[3] F-curve says it directly (flat = no fade)

    copies = sorted(n for n in objs if n.startswith(CP))
    assert len(copies) == 297
    def hidden_fn(fcs):
        h = [f for f in fcs if f['path'] == 'hide_render'][0]
        v0, tog = h['v_first'] > .5, [b for a, b in h['intervals']]
        return lambda f: v0 ^ (sum(1 for b in tog if f >= b) % 2 == 1), h
    copy_hidden = {}; group_of = {}
    for c in copies:
        fn, h = hidden_fn(objs[c]['anim']['fcurves']); copy_hidden[c[len(CP):]] = fn
        # which interval each hide toggle belongs to (enter: toggle at last-1->last; exit: first->first+1)
        for a, b in h['intervals']:
            hit = [iv for iv in intervals if (a == iv[1] - 1 and b == iv[1]) or (a == iv[0] and b == iv[0] + 1)]
            group_of.setdefault(c[len(CP):], []).append((a, b, hit[0] if hit else None))
    actors = sorted(copy_hidden)
    res = []
    for (a, b) in intervals:
        fr = list(range(a, b + 1))
        vals = [fac[f] for f in fr]
        kind = 'enter' if vals[1] > .5 else 'exit'
        ss = []
        for f in fr:
            t = (f - a) / (b - a); v = t * t * (3 - 2 * t) if a < f < b else 0.
            ss.append((1 - v if (kind == 'enter' and a < f < b) else v))
        members = sorted(n for n in actors if any(h == (a, b) for _, _, h in group_of[n]))
        diff_frames = {}; obj_diff = {}
        for f in fr:
            if fac[f] <= 0: continue
            for n in actors:
                i = kidx[n]; s = float(scale[f - 1, i])
                lv = bool(pres[f - 1, i]) and s > 1e-3
                uv = (not copy_hidden[n](f)) and s > 1e-3
                if lv != uv:
                    diff_frames.setdefault(f, []).append(n)
                    obj_diff.setdefault(n, {'live_only': [], 'under_only': []})['live_only' if lv else 'under_only'].append(f)
        # live-layer motion of the members during the interval
        motion = {}
        for n in members:
            i = kidx[n]; s = [round(float(scale[f - 1, i]), 3) for f in fr]; p = [int(pres[f - 1, i]) for f in fr]
            motion[n] = dict(scale_first=s[0], scale_last=s[-1], scale_min=min(s), scale_max=max(s),
                             present_frames=[fr[j] for j in range(len(fr)) if p[j]][:1] + [fr[j] for j in range(len(fr)) if p[j]][-1:])
        parents = {}
        for n in members: parents[objs[n]['parent']] = parents.get(objs[n]['parent'], 0) + 1
        alpha_fade = sorted(n for n in members if any(fc['path'] == 'color' and fc['intervals'] for fc in (objs[n]['anim'] or {}).get('fcurves', [])))
        wd = [w for w in words if a - 6 <= w['f0'] <= b + 6]
        changes = bool(diff_frames)
        if alpha_fade and len(alpha_fade) == len(members):
            status, gen = 'real_fade', 'kit/fades.key_fade (one control, 2 sparse keys); C2 target = measured original colour[3] alpha (what the shipped fast render drew), not the compositor smoothstep'
        elif changes:
            status, gen = 'stale_leftover_changes_cycles_pixels', 'no fade in GEN: v1 replaced this fade with the grow/shrink already in the live layer (apply_u2v1 shrink_exit / flights); GEN frames compare against the live-layer dump as ordinary frames; the two-layer Cycles picture of FIX1 is not a target'
        else:
            status, gen = 'no_visible_change', 'compare as ordinary frames (layers identical on every Fac>0 frame)'
        res.append(dict(first=a, last=b, frames=len(fr), kind=kind,
                        fac_measured=[[f, round(v, 6)] for f, v in zip(fr, vals)],
                        fac_vs_dissolve_smoothstep_max_abs=round(max(abs(x - y) for x, y in zip(vals, ss)), 7),
                        copy_members=len(members), member_parents=dict(sorted(parents.items(), key=lambda x: -x[1])),
                        originals_with_alpha_fade=len(alpha_fade),
                        pixel_change_in_fix1_cycles=changes, frames_with_layer_difference=sorted(diff_frames),
                        max_fac_on_difference_frames=round(max([fac[f] for f in diff_frames] or [0]), 4),
                        differing_objects=len(obj_diff),
                        differing_objects_outside_members=sorted(n for n in obj_diff if n not in members),
                        live_layer_motion=dict(n_members=len(motion),
                                               scale_first=sorted({m['scale_first'] for m in motion.values()}),
                                               scale_last=sorted({m['scale_last'] for m in motion.values()}),
                                               scale_min=min([m['scale_min'] for m in motion.values()] or [None])),
                        words=[[w['f0'], w['w']] for w in wd],
                        status=status, gen=gen))
    out = dict(schema='u2-fades18/1', job='U2-INV-FADES-18', reference=REF, reference_sha256=REF_SHA,
               method=__doc__.split('\n')[0], sources=dict(fac='blend F-curve via unit2-build/blendread.py (measured)',
               copies='dump-FIX1.json hide_render keys', live='fix1.pres.u8 + fix1.mw.f32', words='pacing/work/u2-words.json (whisper, +-5 f)'),
               composite='Composite = live + Fac*(under - live); pixels differ only where actor visibility differs between layers',
               n_intervals=len(res), n_frames=sum(r['frames'] for r in res),
               summary={s: [[r['first'], r['last']] for r in res if r['status'] == s] for s in ('real_fade', 'stale_leftover_changes_cycles_pixels', 'no_visible_change')},
               intervals=res)
    json.dump(out, open(OUT, 'w'), indent=1)
    for r in res:
        print(r['first'], r['last'], r['kind'], r['copy_members'], 'alpha', r['originals_with_alpha_fade'], 'diff_frames', len(r['frames_with_layer_difference']),
              'maxfac', r['max_fac_on_difference_frames'], 'outside', len(r['differing_objects_outside_members']), 'ssdiff', r['fac_vs_dissolve_smoothstep_max_abs'],
              r['status'], r['live_layer_motion']['scale_first'][:3], r['live_layer_motion']['scale_last'][:3], ' '.join(w for _, w in r['words']))
    assert sha(REF) == REF_SHA
    print('FADES18 OK', json.dumps(out['summary']))

if __name__ == '__main__':
    main()
