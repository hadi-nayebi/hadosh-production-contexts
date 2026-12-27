# Compare light vs Cycles frames: kit/render_preset.look_match metrics + mean abs diff + side-by-side PNG (light | cycles | diff x4).
import sys, os, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', 'kit')))
import render_preset as RP
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out')
res = {}
for fn in sorted(os.listdir(out)):
    if not fn.startswith('light_f'):
        continue
    f = fn[len('light_f'):-4]
    a_p, b_p = os.path.join(out, fn), os.path.join(out, 'cycles_f%s.png' % f)
    if not os.path.exists(b_p):
        continue
    a = np.asarray(Image.open(a_p).convert('RGB'), dtype=np.int16)
    b = np.asarray(Image.open(b_p).convert('RGB'), dtype=np.int16)
    m = RP.look_match(a_p, b_p)
    d = np.abs(a - b)
    m['mean_abs_rgb'] = float(d.mean())
    m['mean_rgb_light'] = [float(x) for x in a.reshape(-1, 3).mean(0)]
    m['mean_rgb_cycles'] = [float(x) for x in b.reshape(-1, 3).mean(0)]
    # background-only region estimate: pixels where light frame is within 2 levels of its blurred neighbourhood is not
    # trivial; instead report diff on the 40-px border band (mostly background)
    band = np.zeros(a.shape[:2], bool); band[:40] = band[-40:] = True; band[:, :40] = band[:, -40:] = True
    m['border_mean_abs'] = float(d[band].mean())
    res[f] = m
    dm = np.clip(d.max(axis=2) * 4, 0, 255).astype(np.uint8)
    side = np.concatenate([a.astype(np.uint8), b.astype(np.uint8), np.stack([dm] * 3, 2)], axis=1)
    Image.fromarray(side).save(os.path.join(HERE, 'side_f%s.png' % f))
json.dump(res, open(os.path.join(HERE, 'look-match.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
