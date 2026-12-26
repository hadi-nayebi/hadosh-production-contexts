"""Score look_sweep.py output: python3 look_sweep_score.py sweep.json plate.png cycles.png"""
import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import render_preset as RP
res = json.load(open(sys.argv[1])); P = np.asarray(Image.open(sys.argv[2]).convert('RGB'), np.float32); C = np.asarray(Image.open(sys.argv[3]).convert('RGB'), np.float32)
for r in res:
    A = np.asarray(Image.open(r['png']).convert('RGB'), np.float32); D = np.abs(A - C).mean(2)
    actor = (np.abs(A - P).mean(2) > 25) & (np.abs(C - P).mean(2) > 25)
    sa, sb = (P.mean(2) - A.mean(2)) > 6, (P.mean(2) - C.mean(2)) > 6; sh = (sa | sb) & ~actor
    r.update(mean=round(float(D.mean()), 3), shadow_mean=round(float(D[sh].mean()), 2), shadow_px_fast=int((sa & ~actor).sum()),
             shadow_px_cycles=int((sb & ~actor).sum()), kit=RP.look_match(r['png'], sys.argv[3]))
    lp = P.mean(2)
    def shade(I):
        q = I / np.maximum(P, 1); m = q.mean(2)
        return (m > .3) & (m < .97) & ((q.max(2) - q.min(2)) < .06) & ((lp - I.mean(2)) > 6)
    g = lambda I: (np.abs(np.diff(I.mean(2), axis=1, prepend=I.mean(2)[:, :1])) + np.abs(np.diff(I.mean(2), axis=0, prepend=I.mean(2)[:1]))) > 40
    E = g(A) | g(C); E = E | np.roll(E, 1, 0) | np.roll(E, -1, 0) | np.roll(E, 1, 1) | np.roll(E, -1, 1)
    sa, sc = shade(A) & ~E, shade(C) & ~E
    r.update(sh_both=int((sa & sc).sum()), sh_fast_only=int((sa & ~sc).sum()), sh_cyc_only=int((sc & ~sa).sum()), sh_any_mean=round(float(D[sa | sc].mean()), 2))
    k = r['kit']; print(r['op'], r['mul'], r['cap'], r['rings'], '| mean', r['mean'], 'shadow', r['shadow_mean'], 'px', r['shadow_px_fast'], r['shadow_px_cycles'], '| sh both/fast/cyc', r['sh_both'], r['sh_fast_only'], r['sh_cyc_only'], 'mean', r['sh_any_mean'], '| p99', k['p99'], 'big%', round(k['big_pct'], 2), k['ok'])
json.dump(res, open(sys.argv[1], 'w'), indent=1)
