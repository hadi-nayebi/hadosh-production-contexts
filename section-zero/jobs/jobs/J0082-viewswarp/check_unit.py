#!/usr/bin/env python3
"""J0082 T2 unit check: views interpolate:"warp" shows ONE still only, at the in-between position.
Scene tests/views-warp-test.json: stills r/g/b at x=100/250/400 (200x200, y=260), H = +150 px x, pose = f/100.
Expected at pose p (i=floor, a=frac): a<0.5 -> still i at x=100+150*i+150*a ; a>=0.5 -> still i+1 at 100+150*(i+1)-150*(1-a)
(both = 100+150*p: continuous). Counts pixels of each colour and the left edge of the coloured square."""
import sys, pathlib, numpy as np
from PIL import Image
d = pathlib.Path(sys.argv[1])
COL = {'r': (220, 40, 40), 'g': (40, 200, 60), 'b': (50, 80, 230)}
ok = True
print('frame pose shown       pixels(r,g,b)          left_x expected_x verdict')
for f in [25, 49, 51, 75, 125, 175]:
    im = np.asarray(Image.open(d / f'{f:05d}.png').convert('RGB')).astype(int)
    cnt = {k: int((np.abs(im - np.array(c)).max(2) <= 12).sum()) for k, c in COL.items()}
    vis = [k for k, n in cnt.items() if n > 50]
    p = f / 100; i = int(p); a = p - i
    exp_k = 'rgb'[i] if a < 0.5 else 'rgb'[i + 1]
    exp_x = 100 + 150 * p
    m = (np.abs(im - np.array(COL[exp_k])).max(2) <= 12) if exp_k in vis else None
    lx = int(np.nonzero(m.any(0))[0].min()) if m is not None and m.any() else -1
    good = vis == [exp_k] and abs(lx - exp_x) <= 1.5
    ok &= good
    print(f'{f:5d} {p:4.2f} {",".join(vis):10s} {cnt["r"]:7d},{cnt["g"]:6d},{cnt["b"]:6d}  {lx:6d} {exp_x:8.1f}   {"PASS" if good else "FAIL"}')
print('ALL PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
