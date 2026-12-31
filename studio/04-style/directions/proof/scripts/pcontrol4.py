"""proof v4: the KF20 wave measured on the held-camera control pass (frames/kf20_control: key camera, film time
running, f010-f060 = film 75.70-77.37). Measures, at 1920x1080 (control frames upscaled):
  lines   warm line pixels (R - B > 40, luma > 0.22, under the horizon): count per frame and its 10-90 % rise; and the
          front: each warm pixel's first-on frame, the 10-90 % spread of those first-on frames (the visible travel)
  near    the band y 700-1080 (the bottom road towns): small-point light energy per frame, its 10-90 % rise in frames
          and the largest single-frame step (share of the final energy)
  far     the band 1-81 px under the horizon, x < 1300: the same, against "power," (77.50-77.84)
usage: python3 pcontrol4.py [dir]"""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

PROOF = '/home/claude/q4/wt/studio/04-style/directions/proof'
CD = sys.argv[1] if len(sys.argv) > 1 else f'{PROOF}/frames/kf20_control'
HZ = 300
ft = lambda f: round(76.4 + (f - 31) / 30.0, 3)  # noqa: E731

def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

cf = sorted(f for f in os.listdir(CD) if f.endswith('.png'))
fr = [int(f[1:4]) for f in cf]
yy = np.mgrid[0:1080, 0:1920][0]
first = np.full((1080, 1920), -1, int)
warm, near, far = [], [], []
for f, nm in zip(fr, cf):
    a = np.asarray(Image.open(f'{CD}/{nm}').convert('RGB').resize((1920, 1080), Image.LANCZOS)).astype(np.float32)
    L = lum(a)
    w = (a[..., 0] - a[..., 2] > 40) & (L / 255 > 0.22) & (yy > HZ + 6)
    warm.append(int(w.sum()))
    first[(first < 0) & w] = f
    hp = np.clip(L - ndi.uniform_filter(L, 7) - 12.0, 0, None)
    near.append(float(hp[700:, :].sum()))
    c = L[HZ + 1:HZ + 81, 0:1300]
    far.append(float(np.clip(c - ndi.uniform_filter(c, 5) - 3.0, 0, None).sum()))

def rise(e):
    e = np.asarray(e, float); lo, hi = e[:3].mean(), e.max()
    f10 = fr[int(np.argmax(e >= lo + 0.1 * (hi - lo)))]; f90 = fr[int(np.argmax(e >= lo + 0.9 * (hi - lo)))]
    stp = np.diff(e) / max(hi - lo, 1e-9)
    rel = np.diff(e) / np.maximum(e[:-1], 1.0)          # as panalyze3 and the reviewer: the step over the previous frame's energy
    return dict(rise_10_90_frames=[f10, f90], film_s=[ft(f10), ft(f90)], frames=f90 - f10, max_step_share=round(float(stp.max()), 3),
                max_step_rel_prev=round(float(rel.max()), 3), still_rising_at_end=bool(e[-1] >= e.max() * 0.999 and e[-1] > e[-2] * 1.005))

fo = first[first > 0]
fo = fo[fo > fr[0]]            # pixels already warm on the first frame (the faint pre-wave lines) are not the front
out = dict(dir=CD, frames=[fr[0], fr[-1]], film_s=[ft(fr[0]), ft(fr[-1])], word_multiplied=[75.85, 76.37], word_power=[77.50, 77.84],
           lines_warm_count=rise(warm),
           lines_front_first_on=dict(p10_frame=int(np.percentile(fo, 10)), p90_frame=int(np.percentile(fo, 90)),
                                     travel_10_90_frames=int(np.percentile(fo, 90) - np.percentile(fo, 10)),
                                     p10_film_s=ft(np.percentile(fo, 10)), p90_film_s=ft(np.percentile(fo, 90)), n_px=int(len(fo))),
           near_band=rise(near), far_band=rise(far))
print(json.dumps(out, indent=1))
json.dump(out, open(f'{PROOF}/renders/control_kf20_v4.json', 'w'), indent=1)
