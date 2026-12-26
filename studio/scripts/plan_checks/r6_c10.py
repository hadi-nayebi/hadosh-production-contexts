"""Revision 6: line 25's second half and the rewind (line 26), the fixes for R2-04 (rank 4), R2-09 (rank 3)
and story problems 1 and 2.
Run: python3 r6_c10.py

C9 now hands over at 1:18.3 at 25 km (r6_c7_c9.py), so C10's descent starts 0.9 s sooner and lower than
in revision 5. It keeps revision 4's straight 45-degree line due west to the title and its governor
(1.4/s against the nearest surface in view, c10.py), with three changes:
  - pitch: -25 deg (from C9) eases to -42 deg over 1:19.0-1:22.6, so on "cognitive power" the frame looks
    down past the break's far wall at the old town under the base (its lights and the rain); held to
    1:24.6, then -42 -> -45 over 1:24.6-1:25.8 for the window;
  - the slow phase: from "power" (1:23.61) to 1:24.6 the camera's rate is held to 0.45/s (eased in and
    out over 0.5 s and 0.6 s), so the rewind plays at a pace a viewer can read before the descent speeds
    up; the zoom holds at 50 mm through it (no zoom adds to the picture's growth);
  - the zoom: 24 -> 50 mm riding the descent at 0.6 of its rate before the slow phase, held through it, then 50 -> 150 mm
    riding the descent at a quarter of its rate, so the picture grows at most 1.25 x the camera's own rate
    (revision 5's zoom rode at 0.97, which doubled the picture's growth: the "plunge" of R2-04);
  - the end: 150 mm at 0.53 m (revision 5: 135 mm at 0.48 m), the same title em (65.1 px), reached
    0.05 m sooner.
The rewind: the deck's thickness 800 -> 2.4 m over 1:23.61-1:24.75 (the same quintic as line 5, in
reverse), the film clears outward from 1:24.75; the rain under the base plays backward over 1:23.61-
1:25.0 at half speed (beads lift off the roofs and climb their threads); one thread is left.
The script prints the frame's make-up through lines 25-27: the far wall's face band, the screen
position of its sinking top edge, the bead size near the base, the picture's growth rate (camera plus
zoom), and the title's em at "Need".
"""
import numpy as np
import c10 as M
from common import *

M.FOOT_YN = 1e12
T0, Z0 = 78.3, 25000.0
POWER_END, NEED, NEED_END = 83.610, 90.529, 90.689
SLOW = (83.61, 84.6, 0.45)
SHRINK, CLEAR = (83.61, 84.75), 84.75
FEND, DEND = 150.0, 0.53
PITCH = ((79.0, 82.6, -25.0, -42.0), (84.6, 85.8, -42.0, -45.0))
ZOOM = ((80.6, None, 24.0, 50.0), (84.9, None, 50.0, FEND))     # both ride the descent: at ZFRAC1, then at ZFRAC of its rate
ZFRAC1, ZFRAC = 0.6, 0.25
ZRIDE = {'t': np.array([0.0, 300.0]), 'l': np.zeros(2)}
BX0 = M.BX[0]                       # the break's far (west) wall, x -200 m

def pitch_r6(u, t=None):
    (a0, a1, p0, p1), (b0, b1, q0, q1) = PITCH
    if t < a0: return p0
    if t < b0: return ease(t, a0, a1, p0, p1) if t < a1 else p1
    return ease(t, b0, b1, q0, q1)
def focal_r6(t, u=0):
    (a0, a1, f0, f1), (b0, b1, g0, g1) = ZOOM
    return f0*np.exp(np.interp(t, ZRIDE['t'], ZRIDE['l']))
M.pitch_at = pitch_r6
M.CFG['focal'] = focal_r6
M.CFG['dend'] = DEND

class Deck6(M.Deck):
    def top(self, t): return 600+2.4+797.6*(1-S((t-SHRINK[0])/(SHRINK[1]-SHRINK[0])))

def sim(deck, dt=1/60, cap=1.4, ein=1.2, eout=1.0):
    lnD, t, rows = np.log((Z0-M.ZT)*np.sqrt(2)), T0, []
    lnOut = np.log(DEND)+0.5*cap*eout; tout = None
    while True:
        D = np.exp(lnD); dn = M.nearest(D, t, 0, deck, 17, 13)
        nominal = cap*S((t-T0)/ein) if t < T0+ein else cap
        ta, tb, c = SLOW
        w = S((t-(ta-0.5))/0.5)*(1-S((t-tb)/0.6))
        nominal = nominal*(1-w)+min(nominal, c)*w
        if tout is None and lnD <= lnOut: tout = t
        if tout is not None:
            nominal = min(nominal, cap*(1-S((t-tout)/eout)))
            if t >= tout+eout: rows.append((t, D, 0.0, 0.0)); break
        r = min(nominal, cap*dn/D)
        rows.append((t, D, r, r*D/dn)); lnD -= r*dt; t += dt
        if t > T0+30: break
    return np.array(rows)

if __name__ == '__main__':
    deck = Deck6(SHRINK[0], SHRINK[1]-SHRINK[0], t_clear=CLEAR)
    l1, lmax = np.log(50.0/24.0), np.log(FEND/24.0)
    for _ in range(4):              # the riding zoom depends on the governed rate, which depends on the zoom
        R = sim(deck)
        tt = R[:, 0]; cum = [0.0]
        for j in range(1, len(tt)):
            l = cum[-1]; dt = tt[j]-tt[j-1]
            if tt[j] >= ZOOM[0][0] and l < l1: l = min(l+ZFRAC1*R[j-1, 2]*S((tt[j]-ZOOM[0][0])/0.5)*dt, l1)
            elif tt[j] >= ZOOM[1][0] and l < lmax: l = min(l+ZFRAC*R[j-1, 2]*S((tt[j]-ZOOM[1][0])/0.5)*dt, lmax)
            cum.append(l)
        cum = np.array(cum)
        ZRIDE['t'], ZRIDE['l'] = np.append(tt, 300.0), np.append(cum, cum[-1])
    t_, D_ = R[:, 0], R[:, 1]
    def at(tt): return np.argmin(abs(t_-tt))
    def cam(tt): return M.cam_at(D_[at(tt)])
    print(f'C10 {T0:.2f}-{t_[-1]:.2f} from {Z0/1000:.0f} km; peak rate against the nearest surface {R[:,3].max():.3f}/s (cap 1.4)')
    k = 17.28*25.4/72*np.sin(np.radians(45))*1080*FEND/20.25/1000
    t63 = t_[np.argmax(k/D_ >= 63)]
    print(f'the title: em {k/DEND:.1f} px at {DEND} m and {FEND:.0f} mm; em >= 63 px from {t63:.2f} ("Need" {NEED:.2f}-{NEED_END:.2f}: '
          f'{"inside the word" if t63 <= NEED_END else "after the word"})')
    for zz in (10000, 5000, 2500, 1400, 1000, 800, 600, 300, 120):
        i = np.argmax([M.cam_at(D)[2] <= zz for D in D_])
        o = M.cam_at(D_[i])
        print(f'  {zz:5d} m at {t_[i]:6.2f} (x {o[0]/1000:+.3f} km; in the break: {M.BX[0] <= o[0] <= M.BX[1]})')
    mind = min((M.cam_at(D)[2]-deck.top(t) for t, D in zip(t_, D_)
                if M.cam_at(D)[0] <= 1850 and not (M.BX[0] <= M.cam_at(D)[0] <= M.BX[1]) and M.cam_at(D)[2] > 600), default=1e9)
    print(f'  least height over the deck top outside the break {mind:.0f} m (the camera never enters the deck)')
    i0, i1 = at(SLOW[0]), at(SLOW[1])
    print(f'the slow phase {SLOW[0]}-{SLOW[1]}: rate {R[i0:i1,2].min():.2f}-{R[i0:i1,2].max():.2f}/s (governor cap 1.4); '
          f'camera {cam(SLOW[0])[2]:.0f} -> {cam(SLOW[1])[2]:.0f} m')
    lz = np.log([focal_r6(tt)/24 for tt in t_]); zr = np.gradient(lz, t_)
    worst = np.max(zr-np.maximum(R[:, 2], np.log(1.15))); tw = t_[np.argmax(zr-np.maximum(R[:, 2], np.log(1.15)))]
    grow = R[:, 2]+zr
    t150 = ZRIDE['t'][np.argmax(ZRIDE['l'] >= lmax-1e-6)]; t50 = ZRIDE['t'][np.argmax(ZRIDE['l'] >= l1-1e-6)]
    print(f'zoom: 24 -> 50 mm riding the descent from {ZOOM[0][0]} at {ZFRAC1} of its rate (50 mm at {t50:.2f}), held through the slow phase, '
          f'50 -> {FEND:.0f} mm riding it from {ZOOM[1][0]} at {ZFRAC} of its rate ({FEND:.0f} mm at {t150:.2f}); '
          f'worst (zoom rate - camera rate) {worst:.3f} at {tw:.2f} (<= 0 passes)')
    for a, b in ((83.61, 84.6), (84.6, 86.3), (86.3, 88.8)):
        m = (t_ >= a) & (t_ < b)
        print(f'  picture growth (camera + zoom) {a}-{b}: peak {grow[m].max():.2f}/s, mean {grow[m].mean():.2f}/s')
    print(f'pitch -25 -> -42 over {PITCH[0][:2]} ({QPEAK*17/(PITCH[0][1]-PITCH[0][0]):.2f} deg/s), -42 -> -45 over {PITCH[1][:2]} '
          f'({QPEAK*3/(PITCH[1][1]-PITCH[1][0]):.2f} deg/s)')
    print('\nthe frame through lines 25-27 (looking west, pitch as above):')
    print('   t      z m   x m    f mm  pitch  far-wall face band (share of frame)   sinking top edge y px   bead near the base px')
    for tt in (79.36, 80.5, 81.6, 82.25, 82.79, 83.05, 83.31, 83.61, 83.8, 84.0, 84.2, 84.4, 84.6, 84.75, 85.0, 85.4, 85.68, 86.28, 87.0, 88.0, 88.77):
        o = cam(tt); f = focal_r6(tt); p = pitch_r6(0, tt); hv = halfv(f)
        d = o[0]-BX0
        band, ytop, bead = '-', '-', '-'
        if d > 0 and o[2] > 600:
            base = -np.degrees(np.arctan((o[2]-600)/d))
            topr, botr = p+hv, p-hv
            if topr > base:
                frac = (min(topr, 90)-max(base, botr))/(2*hv)
                band = f'{100*max(frac, 0):3.0f} %'
                yt = ypx(np.degrees(np.arctan((deck.top(tt)-o[2])/d))-p, f)
                ytop = f'{yt:6.0f}' + (' (in frame)' if -540 <= yt <= 540 else ' (above frame)' if yt > 540 else '')
            else: band = '  0 %'
        # a bead near the base just beyond the far wall (2.75 m cap), on the frame's centre ray where it passes under the base
        if o[2] > 600:
            dist = (o[2]-600)/np.sin(np.radians(max(-p, 5)))
            bead = f'{2.75*pxpm(dist, f):5.1f}'
        else:
            dist = (600-o[2]+200)/np.sin(np.radians(max(-p, 5)))
            bead = f'{2.75*pxpm(max(dist, 50), f):5.1f} (base above)'
        print(f'  {tt:6.2f} {o[2]:7.0f} {o[0]:6.0f} {f:6.1f} {p:6.1f}   {band:>10s}                      {ytop:>18s}       {bead}')
    print('\nwindow: centred (within 5 px) from', next((round(tt, 2) for tt in np.arange(84.6, 90, 0.02)
          if abs(ypx(45+pitch_r6(0, tt), focal_r6(tt))) < 5), None))
    for tt in (86.28, 87.0, 88.0, 88.77):
        o = cam(tt); f = focal_r6(tt)
        print(f'   {tt:6.2f}: frame at the window {np.linalg.norm(o-np.array([M.XT, M.YL, M.ZT]))*36/f:6.1f} m wide (f {f:5.1f} mm)')
    print(f'\nthe end: camera {DEND} m from the title along 45 deg = {DEND*np.cos(np.radians(45)):.3f} m in front of it and above the desk; '
          f'x {M.XT+DEND/np.sqrt(2)-M.XF:+.3f} m from the outer face (inner face at -0.30): inside the room; '
          f'C11 rises {DEND*np.sin(np.radians(45)):.3f} -> 1.00 m with the zoom {FEND:.0f} -> 65 mm: zoom log {np.log(FEND/65):.2f} '
          f'<= camera log {np.log(1.0/(DEND*np.sin(np.radians(45)))):.2f}')
