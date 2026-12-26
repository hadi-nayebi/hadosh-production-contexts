"""Revision 5: C10 with time running back only after "power" ends (1:23.61).

The deck over this coast stays at today's thickness until 1:23.61; then Act 2 plays
backward (the rewind, 1:23.61-1:25.0): the deck's top sinks back to the 2024 film by
1:24.61 (line 5's swell in reverse, 1.0 s), the rain's beads climb back up their threads
and the threads go out from the edges of the view inward, and from 1:24.61 the film clears
outward from the descent's ground track except its last light, which runs down the one
thread left: the thread to the 2017 window. The descent line is revision 4's (45 deg,
due west, to 0.48 m from the title); it starts 0.7 s sooner (1:19.2) to give back the
time the intact deck costs, and its pitch schedule moves with it. The zoom 24 -> 135 mm
now rides the descent: from 1:22.2 its log-rate is 0.97 of the camera's own rate against
the title (eased in over 0.5 s), so it is never faster than the move it rides (the focal
rule), whatever the governor does over the intact deck.
The title's must-read measure is its font size: 17.28 pt = 6.096 mm em, seen 45 deg down,
so its effective em on screen is 6.096 mm x sin 45 x px per mm; >= 63 px.
Run: python3 r5_c10.py
"""
import numpy as np
import c10 as M
from common import *

M.FOOT_YN = 1e12          # the deck has no visible end (revision 5): no north edge
F = dict(t0=79.2, thin=83.61, dur=1.0, clear=84.61, zstart=82.2, zfrac=0.97, fend=135.0, dend=0.48, pitch=(79.7, 83.7))
NEED, NEED_END, POWER_END = 90.530, 90.690, 83.610
EM_MM = 17.28*25.4/72

ZOOM = {}
def run(F, iters=4):
    M.CFG['pitch'] = F['pitch']; M.CFG['dend'] = F['dend']
    deck = M.Deck(F['thin'], F['dur'], t_clear=F['clear'])
    tz, lz = np.array([F['t0'], 300.0]), np.zeros(2)
    lmax = np.log(F['fend']/24)
    for _ in range(iters+1):
        M.CFG['focal'] = (lambda a, b: (lambda t, u: 24*np.exp(np.interp(t, a, b))))(tz, lz)
        rows = M.simulate(deck, t0=F['t0'], govern=True, T_guess=11.5, dt=1/120)
        ts, r = rows[:, 0], rows[:, 2]
        ramp = S((ts-F['zstart'])/0.5)
        rate = F['zfrac']*np.maximum(r, np.log(1.15))*ramp
        cum = np.minimum(np.concatenate([[0], np.cumsum(rate[:-1]*np.diff(ts))]), lmax)
        tz, lz = np.append(ts, 300.0), np.append(cum, cum[-1])
    ZOOM['t'], ZOOM['l'] = tz, lz
    return rows, deck

if __name__ == '__main__':
    rows, deck = run(F)
    tE = rows[-1, 0]
    print(f'C10 {F["t0"]:.2f}-{tE:.2f}; peak rate vs nearest {rows[:,3].max():.3f}/s (cap 1.4)')
    print(f'the deck intact to {F["thin"]} ("power" ends {POWER_END}): rewind starts {F["thin"]-POWER_END:+.2f} s after it')
    def when(Dv): return rows[np.argmax(rows[:, 1] <= Dv), 0]
    for zv in (5000, 2000, 1400, 1000, 600, 300, 120):
        D = (zv-M.ZT)*np.sqrt(2); x = M.cam_at(D)[0]
        print(f'  camera at {zv:5d} m at {when(D):6.2f} (x {x/1000:+.2f} km; inside the break: {M.BX[0] <= x <= M.BX[1]})')
    # clearance above the intact deck top while over its footprint, outside the break
    mind, tm = 1e9, 0
    for t, D, r, rn in rows:
        o = M.cam_at(D)
        if o[0] <= 1850 and not (M.BX[0] <= o[0] <= M.BX[1]) and o[2] > 600:
            if o[2]-deck.top(t) < mind: mind, tm = o[2]-deck.top(t), t
    print(f'  least height over the deck top outside the break {mind:.0f} m at {tm:.2f} (the camera never enters the deck)')
    k = EM_MM*np.sin(np.radians(45))*1080*F['fend']/20.25/1000
    t63 = rows[np.argmax(k/rows[:, 1] >= 63), 0]
    print(f'  title em {k/F["dend"]:.1f} px at {F["dend"]} m; em >= 63 px from {t63:.2f} ("Need" {NEED:.2f}-{NEED_END:.2f}); '
          f'width {67.4*1080*F["fend"]/(20.25*F["dend"]*1000):.0f} px')
    print(f'  window outer face {when(1.27):.2f}, inner face {when(0.85):.2f}; the south window fills the frame from '
          f'{when(1.0*F["fend"]/36+1.27):.2f}')
    print(f'  pitch -25 -> -45 over {F["pitch"]}: peak {QPEAK*20/(F["pitch"][1]-F["pitch"][0]):.2f} deg/s')
    lz = np.interp(rows[:, 0], ZOOM['t'], ZOOM['l']); zr = np.gradient(lz, rows[:, 0])
    worst = np.max(zr-np.maximum(rows[:, 2], np.log(1.15)))
    t135 = ZOOM['t'][np.argmax(ZOOM['l'] >= np.log(F['fend']/24)-1e-6)]
    print(f'  zoom 24 -> 135 mm riding the descent from {F["zstart"]} (0.97 of its rate): reaches 135 mm at {t135:.2f}; '
          f'peak {zr.max():.3f}/s; worst (zoom - camera rate) {worst:.3f} (<= 0 passes)')
    cen = next(tt for tt in np.arange(F['t0'], tE, 0.02) if ypx(45+M.pitch_at(0, tt), M.focal_at(0, tt)) < 5)
    print(f'  the window within 5 px of centre from {cen:.2f}')
    print('  what the camera sees during the rewind and lines 26-27 (looking 45 deg down, west):')
    for tt in (83.61, 83.9, 84.2, 84.47, 84.8, 85.0, 85.4, 85.68, 86.28, 87.0, 88.0, 88.77):
        i = np.argmin(abs(rows[:, 0]-tt)); D = rows[i, 1]; o = M.cam_at(D); f = M.focal_at(0, tt)
        print(f'   t={tt:6.2f}: z {o[2]:7.1f} m, x {o[0]/1000:+.3f} km, f {f:5.1f} mm, frame at the window {D*36/f:7.1f} m wide; '
              f'deck top {deck.top(tt):6.1f} m')
