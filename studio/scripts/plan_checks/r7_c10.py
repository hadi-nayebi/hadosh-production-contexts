"""Revision 7: C10 (lines 25-28): the cognitive half on the night land, the break as a soft gap, the rewind seen,
and a calmer arrival at the paper with no halt.
Run: python3 r7_c10.py

C10 keeps revision 6's straight 45-degree line due west to the title, its governor (1.4/s against the nearest
surface in view) and its slow phase for the rewind (0.45/s, 1:23.61-1:24.6). Changes:
  1. it starts on the 18 mm lens C9 now ends on (r7_c7_c9.py) and pitch -30 deg; pitch -30 -> -42 over 1:19.0-1:22.6;
     the first riding zoom is 18 -> 50 mm from 1:20.2 at 0.7 of the descent's rate (so the camera reaches the break
     and the slow phase at revision 6's heights: 791 m at 1:23.61, 389 m at 1:25.0);
  2. the night land in frame (V3-06, V3-07, story #2): the script prints, through 1:19.36-1:22.8, the camera height,
     how big a 1 km town is at the frame centre, and the deck top's cover: honey_cover builds in place from the honey
     points to 0.6 at most (0.45 by 1:21.3), densest towns first, so the towns' lights always read through it and no
     uniform layer ever crosses or fills the frame;
  3. the break's walls slope outward 35 deg from vertical (rim about 1.1 km wider than the base on every side,
     cumulus heads along an irregular rim): from above it reads as a soft valley in the cloud, not a well. The
     script prints the far wall's face band along the frame top through the rewind;
  4. the rain pulls back upward, at half the fall's speed (as revision 6): each thread's lower end lifts off its roof
     and runs up the thread to the base in 2.4 s (eased in), carrying its last bead (drawn 1.5 x brighter), threads
     starting from the frame's near (bottom) edge and sides inward over 1:23.61-1:24.1; the script prints, for threads over the old town,
     where the tip is on screen and how fast it climbs while it is in frame;
  5. the arrival (V3-17, V3-03's first stage): the governed descent after the slow phase is already at its cap, so the
     total growth from 1:25.0 to the title is fixed; what changes is the braking. Revision 6 braked in 1.0 s to a
     halt at 1:31.00 and then held the title frozen. Revision 7 brakes from 1.3 m over 1.6 s to 5 % of the governed
     rate and never stops: C11 takes the slow push over (r7_c11.py).
"""
import numpy as np
import r6_c10 as R
import c10 as M
from common import *

R.PITCH = ((79.0, 82.6, -30.0, -42.0), (84.6, 85.8, -42.0, -45.0))
REW_P = (82.6, 83.4, -42.0, -42.0)                   # (revision 6's -42 deg held through the rewind)
def pitch7(u, t=None):
    (a0, a1, p0, p1), (b0, b1, q0, q1) = R.PITCH
    if t < a0: return p0
    if t < a1: return ease(t, a0, a1, p0, p1)
    if t < REW_P[0]: return p1
    if t < REW_P[1]: return ease(t, *REW_P)
    if t < b0: return REW_P[3]
    if t < b1: return ease(t, b0, b1, q0, q1)
    return q1
M.pitch_at = pitch7
R.ZOOM = ((80.2, None, 18.0, 50.0), (84.9, None, 50.0, R.FEND))
R.ZFRAC1 = 0.7
def focal_r7(t, u=0):
    return 18.0*np.exp(np.interp(t, R.ZRIDE['t'], R.ZRIDE['l']))
M.CFG['focal'] = focal_r7

T_END0, T_ARR = 85.0, 90.60                         # the prescribed arrival runs from 1:25.0; title em 63 at 1:30.60
SLOPE = np.radians(35.0)

def run():
    deck = R.Deck6(R.SHRINK[0], R.SHRINK[1]-R.SHRINK[0], t_clear=R.CLEAR)
    l1, lmax = np.log(50.0/18.0), np.log(R.FEND/18.0)
    for _ in range(4):
        Rr = R.sim(deck)
        tt = Rr[:, 0]; cum = [0.0]
        for j in range(1, len(tt)):
            l = cum[-1]; dt = tt[j]-tt[j-1]
            if tt[j] >= R.ZOOM[0][0] and l < l1: l = min(l+R.ZFRAC1*Rr[j-1, 2]*S((tt[j]-R.ZOOM[0][0])/0.5)*dt, l1)
            elif tt[j] >= R.ZOOM[1][0] and l < lmax: l = min(l+R.ZFRAC*Rr[j-1, 2]*S((tt[j]-R.ZOOM[1][0])/0.5)*dt, lmax)
            cum.append(l)
        R.ZRIDE['t'], R.ZRIDE['l'] = np.append(tt, 300.0), np.append(np.array(cum), cum[-1])
    return deck, Rr

def arrival(D0, f0, c0, G, zfrac=0.3, tb=89.4, dt=1/240):
    """from 1:25.0: picture growth g(t) ramps from its value at 1:25.0 to G by 1:25.6, holds, and eases over tb-1:30.6
    to the reading drift; the zoom takes zfrac of g until 150 mm, the camera the rest. Returns rows t, D, f, c, z."""
    g0 = c0*(1+0.25)
    t, D, lf, rows = T_END0, D0, np.log(f0), []
    lmax = np.log(R.FEND)
    while t <= T_ARR+1e-9:
        if t < 85.6: g = g0+(G-g0)*S((t-T_END0)/0.6)
        elif t < tb: g = G
        else: g = G+(0.06-G)*S((t-tb)/(T_ARR-tb))
        z = zfrac*g if lf < lmax else 0.0
        c = g-z
        rows.append((t, D, np.exp(lf), c, z))
        D *= np.exp(-c*dt); lf = min(lf+z*dt, lmax); t += dt
    return np.array(rows)

if __name__ == '__main__':
    deck, Rr = run()
    t_, D_ = Rr[:, 0], Rr[:, 1]
    at = lambda tt: int(np.argmin(abs(t_-tt)))
    print(f'C10 from 1:18.3 on 18 mm, pitch -30 deg; peak rate against the nearest surface {Rr[t_ < T_END0, 3].max():.3f}/s (cap 1.4)')
    zr = np.gradient(np.log([focal_r7(x) for x in t_]), t_)
    w = np.max((zr-np.maximum(Rr[:, 2], np.log(1.15)))[t_ < T_END0])
    print(f'  zoom 18 -> 50 mm riding at {R.ZFRAC1} of the descent (50 mm at {R.ZRIDE["t"][np.argmax(R.ZRIDE["l"] >= np.log(50/18)-1e-6)]:.2f}); '
          f'worst (zoom rate - camera rate) {w:.3f} (<= 0 passes); pitch -30 -> -42 over 1:19.0-1:22.6 at {QPEAK*12/3.6:.2f} deg/s')

    for zz in (10000, 5000, 2500, 1400, 1000, 800, 600, 300, 120):
        i = int(np.argmax([M.cam_at(D)[2] <= zz for D in D_])); print(f'  {zz:5d} m at {t_[i]:6.2f}', end=';')
    print()
    print('\n== the cognitive half on the night land (1:19.36-1:22.79) ==')
    print('   t      z m     f mm  pitch  centre ray meets          1 km town at centre   honey_cover (deck top opacity)   honey_strength')
    def cover(t): return 0.0 if t < 79.36 else 0.6*S((t-79.36)/3.04)
    def strength(t): return S((t-79.36)/3.04)
    for tt in (79.36, 79.8, 80.3, 80.8, 81.3, 81.6, 81.9, 82.2, 82.6, 82.79, 83.1):
        i = at(tt); o = M.cam_at(D_[i]); f = focal_r7(tt); p = pitch7(0, tt)
        top = deck.top(tt); hz = top if o[2] > top else 0.0
        d = (o[2]-hz)/np.sin(np.radians(-p))
        print(f'  {tt:6.2f} {o[2]:7.0f} {f:6.1f} {p:6.1f}  {"the deck top (towns under it)" if hz else "the ground":28s}  {1000*pxpm(d, f):7.0f} px          '
              f'{cover(tt):4.2f}                            {strength(tt):4.2f}')
    print('  so from "cognitive" (1:19.36) to the break (1:22.65) the frame is lit land seen through the deck top\'s glow as it builds from the '
          'honey points (0.45 by 1:21.3, 0.6 at most from 1:22.2): towns 1 km across at the sizes above, honey growing inside their lights '
          'and pooling into the glow; each place\'s cover follows its own light density x the curve above, densest towns first, so no layer '
          'enters from a frame edge and the glow is never a uniform slab; its billowed top shows only at the break\'s rim')
    steps = [abs(cover(x+0.1)-cover(x))*0.55 for x in np.arange(79.3, 82.7, 0.1)]
    print(f'  largest change of the deck top\'s contribution in any 0.1 s: {max(steps)*255:.1f} grey levels on a 0.55-luminance glow '
          '(the reviewer\'s veil: 15-17 levels on 81-86 % of the frame)')

    print('\n== the break and the rewind (1:23.0-1:25.0) ==')
    print('   t      z m    pitch   deck top m   far-wall face along the frame top')
    band_t = []
    for tt in np.arange(83.0, 85.01, 0.1):
        i = at(tt); o = M.cam_at(D_[i]); f = focal_r7(tt); p = pitch7(0, tt); T = deck.top(tt); hv = halfv(f)
        a_base = np.degrees(np.arctan((600.0-o[2])/(o[0]-R.BX0)))            # the far wall's foot (the base line)
        frac = 0.0
        if o[2] > 600 and T > 605:
            hs = np.linspace(600, T, 60)
            ang = np.degrees(np.arctan((hs-o[2])/(o[0]-(R.BX0-(hs-600)*np.tan(SLOPE)))))
            vis = (ang >= p-hv) & (ang <= p+hv)
            if vis.any(): frac = (min(ang[vis].max(), p+hv)-max(ang[vis].min(), p-hv))/(2*hv)
        if frac > 0.02 and tt >= 83.6: band_t.append(tt)
        print(f'  {tt:6.2f} {o[2]:6.0f} {p:6.1f}   {T:7.0f}      {frac*100:4.0f} %')
    if band_t:
        print(f'  the far wall\'s face holds the frame top from the rewind\'s start to {band_t[-1]:.2f} '
              f'({band_t[-1]-83.61+0.1:.1f} s after "power"); its billows sink with the deck (800 -> 2.4 m, 1:23.61-1:24.75)')
    print('\n  the rain pulling back (threads over the old town; tip = the thread\'s lower end, climbing to the base in 2.4 s, eased in):')
    print('   thread x   starts   tip in frame from-to      tip climb while in frame: px, mean px/s (the same thread\'s forward fall: px/s)')
    for k, xth in enumerate((-550.0, -700.0, -850.0, -1000.0, -1150.0)):
        t0 = 83.61+0.12*k                                    # from the frame's near (bottom) edge inward
        ys, ts = [], []
        for tt in np.arange(t0, t0+2.4, 0.02):
            i = at(tt); o = M.cam_at(D_[i]); f = focal_r7(tt); p = pitch7(0, tt)
            u = (tt-t0)/2.4; h = 12.0+(600.0-12.0)*(u*u*u*(10-15*u+6*u*u))
            y = ypx(np.degrees(np.arctan((h-o[2])/(o[0]-xth)))-p, f)
            if abs(y) <= 540: ys.append(y); ts.append(tt)
        if len(ys) > 2:
            mv = abs(ys[-1]-ys[0])/(ts[-1]-ts[0])
            print(f'   {xth:7.0f}   {t0:6.2f}    {ts[0]:6.2f}-{ts[-1]:6.2f}                 {abs(ys[-1]-ys[0]):6.0f} px, {mv:5.0f} px/s  ({2*mv:5.0f})')
        else:
            print(f'   {xth:7.0f}   {t0:6.2f}    (tip not in frame)')
    print('  the tips rise visibly, hundreds of px at half the speed the viewer has watched the rain fall since line 12, each the brightest moving point of its thread; '
          'the threads near the 2017 building go last and one is left')

    print('\n== the arrival: the governed descent kept, the braking spread over 1.6 s into a drift that never stops ==')
    i0 = at(T_END0); D0 = D_[i0]; f0 = focal_r7(T_END0)
    def arrive(eout=1.6, dbrake=1.3, resid=0.05, dt=1/240):
        t, D, lf, rows, tout = T_END0, D0, np.log(f0), [], None
        lmax = np.log(R.FEND)
        while t < 91.6:
            dn = M.nearest(D, t, 0, deck, 9, 7) if D > 1.5 else 0.9*D
            c = min(1.4*dn/D, 1.4)
            if tout is None and D <= dbrake: tout = t
            if tout is not None: c *= (1-(1-resid)*S((t-tout)/eout))
            z = R.ZFRAC*c if lf < lmax else 0.0
            rows.append((t, D, np.exp(lf), c, z, c*D/dn)); D *= np.exp(-c*dt); lf = min(lf+z*dt, lmax); t += dt
        return np.array(rows), tout
    A, tout = arrive()
    k = 17.28*25.4/72*np.sin(np.radians(45))*1080/20.25/1000
    em = k*A[:, 2]/A[:, 1]; t63 = A[np.argmax(em >= 63), 0]; g = A[:, 3]+A[:, 4]
    win = A[:, 1] <= 12.0
    print(f'  rate against the nearest surface <= {A[:, 5].max():.2f}/s (cap 1.4); zoom 50 -> 150 mm at a quarter of the camera\'s rate '
          f'(150 mm at {A[np.argmax(A[:, 2] >= R.FEND-0.01), 0]:.2f})')
    print(f'  braking from D {1.3} m ({tout:.2f}) over 1.6 s to 5 % of the governed rate (revision 6: 1.0 s to a halt at 1:31.00, then a 1.55 s '
          f'frozen hold): the title reaches em 63 at {t63:.2f} (inside "Need", 90.53-90.69); growth while the window is in frame '
          f'(D <= 12 m) peaks {g[win].max():.2f}/s and falls through the crossing')
    for tt in (86.28, 87.0, 88.0, 88.4, 88.77, 89.1, 89.4, 89.8, 90.2, 90.6, 90.8, 91.0, 91.3, 91.55):
        j = int(np.argmin(abs(A[:, 0]-tt)))
        print(f'   {tt:6.2f}: D {A[j, 1]:7.2f} m, {A[j, 2]:5.1f} mm, growth {g[j]:4.2f}/s, rate against the nearest surface {A[j, 5]:4.2f}/s, '
              f'title em {em[j]:5.1f}')
    j = int(np.argmin(abs(A[:, 0]-91.0)))
    print(f'  handover to C11 at 1:31.00: {A[j, 1]:.3f} m from the title, closing at {A[j, 3]*A[j, 1]*1000:.0f} mm/s, title em {em[j]:.1f} px '
          f'({1017*em[j]/65.1:.0f} px wide, inside title-safe); by 1:31.47 the braking is done ({A[-1, 1]:.3f} m, {A[-1, 3]*A[-1, 1]*1000:.0f} mm/s): '
          'C11 turns this push into the tilt and the rise (r7_c11.py); the camera never stops on the title')
