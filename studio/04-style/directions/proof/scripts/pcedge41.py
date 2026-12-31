"""v4.1 (review-proof-v4 item 2): the cloud's edge width on inner and outer lobe edges, same scan lines on v4 and
v4.1 (same camera, so the lobes sit on the same pixels). Each line runs from outside an edge (the sky, or the lobe
behind) into the lobe; 10-90 % ramp of luma between the two plateaus (pedge.ramp). Lines in 1080p pixels.
Also the light check: median luma of the lit lobes (upper crowns) against the floor (underside band), and the warm
lower rim (R/B of the lower outline's band against the body). usage: pcedge41.py img [img_v4]"""
import sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from pedge import ramp

O = (300, 50)
LINES = {
    'outer_top': ((370, 22), (370, 88)),
    'outer_left': ((36, 372), (104, 372)),
    'outer_right': ((694, 330), (630, 330)),
    'outer_upper_left': ((150, 140), (196, 176)),
    'inner_ball_left': ((146, 212), (206, 212)),
    'inner_front_lobe_left': ((332, 300), (396, 300)),
    'inner_front_lobe_top': ((452, 166), (452, 232)),
    'inner_upper_lobe': ((300, 118), (300, 168)),
}
LIT = (230, 60, 460, 110)            # crowns of the upper lobes
FLOOR = (180, 440, 560, 470)         # the underside band
RIM = (60, 380, 160, 440)            # lower-left outline band
BODY = (300, 300, 500, 380)


def run(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(float)
    if a.shape[1] != 1920:          # a test crop at (300, 50)
        full = np.zeros((1080, 1920, 3)); full[O[1]:O[1] + a.shape[0], O[0]:O[0] + a.shape[1]] = a; a = full
    L = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    out = {}
    for k, (p0, p1) in LINES.items():
        q0 = (p0[0] + O[0], p0[1] + O[1]); q1 = (p1[0] + O[0], p1[1] + O[1])
        out[k] = ramp(L, q0, q1)

    def med(b):
        x0, y0, x1, y1 = b
        return np.median(a[y0 + O[1]:y1 + O[1], x0 + O[0]:x1 + O[0]].reshape(-1, 3), 0)
    lit, fl, rim, body = med(LIT), med(FLOOR), med(RIM), med(BODY)
    lum = lambda c: float(c @ np.array([0.2126, 0.7152, 0.0722]))
    out['light'] = dict(lit_luma=round(lum(lit), 1), floor_luma=round(lum(fl), 1), floor_darker_pct=round((1 - lum(fl) / lum(lit)) * 100, 1),
                        lit_rgb=[round(float(v)) for v in lit], floor_rgb=[round(float(v)) for v in fl],
                        rim_R_over_B=round(float(rim[0] / rim[2]), 3), body_R_over_B=round(float(body[0] / body[2]), 3),
                        top_B_over_R=round(float(lit[2] / lit[0]), 3))
    return out


if __name__ == '__main__':
    r = {p: run(p) for p in sys.argv[1:]}
    print(json.dumps(r, indent=1))
