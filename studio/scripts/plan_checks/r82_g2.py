"""Shot plan revision 8.2 (R82-10, V6-03): the plan-camera condition of G2's narrowed exemption.

Run: python3.13 r82_g2.py   (writes out_rev82/r82_g2.txt)

G2's exemption (a step over 60 % of pixels, up to 65 %, in a 10 fps animatic) holds only in C4's push into the strip stack
(0:35.0-0:37.4) and C14's descent (2:10.6-2:12.5), and only if the plan camera keeps §2.5's speed caps there. For every
drawing (0.1 s) of each stretch: the camera's velocity (campath.cam_at, central difference over 1/30 s) split into
axial (along the view), lateral (across it) and height; the nearest surface in view, by ray-casting a 64 x 36 grid of
screen samples into the scene (every building within 4 km as its box, the ground, the deck's underside, the deck's face
at x 1,850 m between its base and its top); each component divided by that distance. Pass: §2.5's caps for the move at
every drawing: C4's push axial and height 0.7/s, lateral 0.5/s; C14's descent, which tracks her block, 1.4/s.
"""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'boards')]
import campath as CP
import world as Wd
import timeline as TL
from gpdraw import Cam

# (name, start, end, caps: axial, lateral, height). C14's descent tracks her block, a centred subject (§2.5: 1.4/s; §3 C14:
# 'peak 1.399/s, cap 1.4'); C4's push is a plain move (axial and height 0.7/s, lateral 0.5/s)
STRETCHES = (('C4 push into the strip stack', 35.0, 37.4, (0.7, 0.5, 0.7)),
             ('C14 descent over the rain and roofs (tracking her block)', 130.6, 132.5, (1.4, 1.4, 1.4)))


def boxes_near(p, R=4000.0):
    B = [(b.x0, b.y0, 0.0, b.x1, b.y1, float(b.h)) for b in Wd.CITY if math.hypot(float(b.c[0])-p[0], float(b.c[1])-p[1]) < R]
    return np.array(B, float).reshape(-1, 6)


def nearest(cam, t, nx=64, ny=36):
    xs = (np.arange(nx)+0.5)/nx*1920; ys = (np.arange(ny)+0.5)/ny*1080
    X, Y = np.meshgrid(xs, ys)
    d = (cam.right[None, :]*((X.ravel()-960)/cam.fpx)[:, None]+cam.up[None, :]*((540-Y.ravel())/cam.fpx)[:, None]
         + cam.fwd[None, :])
    d /= np.linalg.norm(d, axis=1)[:, None]
    o = cam.pos
    top = TL.deck_top(t)
    with np.errstate(divide='ignore', invalid='ignore'):
        tg = np.where(d[:, 2] < -1e-9, -o[2]/d[:, 2], np.inf)
        best = tg
        if o[2] < Wd.BASE:
            tu = np.where(d[:, 2] > 1e-9, (Wd.BASE-o[2])/d[:, 2], np.inf)
            tu = np.where(o[0]+tu*d[:, 0] < Wd.FACE, tu, np.inf)
            best = np.minimum(best, tu)
        if o[0] > Wd.FACE:
            tf = np.where(d[:, 0] < -1e-9, (Wd.FACE-o[0])/d[:, 0], np.inf)
            zf = o[2]+tf*d[:, 2]
            tf = np.where((zf >= Wd.BASE) & (zf <= top), tf, np.inf)
            best = np.minimum(best, tf)
        bx = boxes_near(o)
        inv = 1.0/np.where(np.abs(d) < 1e-12, 1e-12, d)
        for k in range(0, len(bx), 400):
            b_ = bx[k:k+400]
            t1 = (b_[None, :, :3]-o[None, None, :])*inv[:, None, :]
            t2 = (b_[None, :, 3:]-o[None, None, :])*inv[:, None, :]
            tn = np.minimum(t1, t2).max(axis=2); tf_ = np.maximum(t1, t2).min(axis=2)
            hit = (tf_ >= tn) & (tf_ > 0.05)
            best = np.minimum(best, np.where(hit, np.maximum(tn, 0.05), np.inf).min(axis=1))
    return float(np.min(best))


def main():
    L = ['§2.5 speed over the world on the plan camera (campath.cam_at) in the two stretches of G2\'s narrowed exemption',
         'speed / distance to the nearest surface in view, against the caps of §2.5 for each move']
    ok_all = True
    for name, a, b, cap in STRETCHES:
        L.append(f'\n{name} ({a:.1f}-{b:.1f} s):')
        L.append('      t   nearest(m)  axial  lateral  height')
        worst = [0.0, 0.0, 0.0]
        for t in np.round(np.arange(a, b+1e-6, 0.1), 2):
            p, pi, ya, f = CP.cam_at(t)
            cam = Cam(p, pi, ya, f)
            h = 1/60.0
            v = (CP.cam_at(t+h)[0]-CP.cam_at(t-h)[0])/(2*h)
            dn = nearest(cam, t)
            ax, la, hz = abs(float(v @ cam.fwd))/dn, abs(float(v @ cam.right))/dn, abs(float(v[2]))/dn
            worst = [max(worst[0], ax), max(worst[1], la), max(worst[2], hz)]
            L.append(f'  {t:6.1f} {dn:10.1f}  {ax:5.2f}  {la:6.2f}  {hz:6.2f}')
        ok = worst[0] <= cap[0] and worst[1] <= cap[1] and worst[2] <= cap[2]
        ok_all &= ok
        L.append(f'  worst: axial {worst[0]:.2f}/s, lateral {worst[1]:.2f}/s, height {worst[2]:.2f}/s (caps {cap[0]}, {cap[1]}, {cap[2]}): {"PASS" if ok else "FAIL"}')
    L.append(f'\nr82_g2: {"PASS" if ok_all else "FAIL"}')
    txt = '\n'.join(L)
    print(txt)
    os.makedirs(os.path.join(HERE, 'out_rev82'), exist_ok=True)
    open(os.path.join(HERE, 'out_rev82', 'r82_g2.txt'), 'w').write(txt+'\n')


if __name__ == '__main__':
    main()
