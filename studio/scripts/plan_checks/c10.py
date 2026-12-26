"""C10: the straight 45-degree descent due west to the 2017 title, checked against
the nearest surface in view (R4, A6, A11).
Run: python3 c10.py final     (revision 4, the plan's C10 on the v8 take)
     python3 c10.py final31   (revision 3.1, for the record)
     python3 c10.py trials    (revision 4 with one thing changed at a time)

Revision 4 fixes the board notes' problem 13: the pitch is keyed by time, not by
the segment fraction, so 'final' now runs the pitch the plan states (revision 3.1
eased it -25 -> -45 over 1:22.5-1:26.5 but this script still eased it over the
whole segment). The title is the NIPS 2017 style's: 17.28 pt Times Bold, line
spacing 1.15 em = 7.0 mm, 11.06 em = 67.4 mm wide (board notes, problem 5)."""
import sys
import numpy as np
from common import *

# ---- geometry (shot plan §3) ----
YL = 80.0                       # the descent's ground track (2017 building at y +0.08 km)
XF = -700.0                     # the 2017 building's east facade (outer face)
REVEAL, SILL, HEAD, WHALF = 0.3, 7.9, 9.2, 0.5
DESK = 7.75
XT = XF-REVEAL-0.6              # the title: 0.6 m in from the window's inner face
ZT = DESK
DEND = 0.30
BX, BY = (-200.0, 800.0), (-500.0, 500.0)     # the natural break
FOOT_X, FOOT_YN = (-3000.0, 1850.0), 450.0      # Google's deck footprint (south: open)
OLD_ROOF = 12.0                 # old-town roofs (x -1.2 to -0.3 km)
OPEN = 60.0                     # open lane/square in front of the east face (m)

def cam_at(D):
    """camera on the 45-degree line, D metres from the title"""
    return np.array([XT+D/np.sqrt(2), YL, ZT+D/np.sqrt(2)])
D0 = 45000*np.sqrt(2)           # start at 45 km up -> x = XT + 45 km

class Deck:
    def __init__(self, t_thin, thin_dur=0.8, t_clear=None, clear_speed=6000.0):
        self.t_thin, self.dur = t_thin, thin_dur
        self.t_clear = t_thin+0.6 if t_clear is None else t_clear
        self.cs = clear_speed
    def top(self, t): return 600+2.4+797.6*(1-S((t-self.t_thin)/self.dur))
    def radius(self, t): return 0.0 if t < self.t_clear else self.cs*(t-self.t_clear)
    def covers(self, x, y, t, cam_x):
        if not (FOOT_X[0] <= x <= FOOT_X[1] and y <= FOOT_YN): return False
        if BX[0] <= x <= BX[1] and BY[0] <= y <= BY[1]: return False
        # the film clears outward from the descent's ground track (A11)
        r = self.radius(t)
        if r > 0 and abs(y-YL) < r: return False
        return True

def hit(o, d, t, deck):
    """distance to the first surface along the ray, or None"""
    best = []
    # ground / sea / roofs
    if d[2] < 0:
        s = (o[2]-0.0)/(-d[2]); best.append(s)
        s = (o[2]-OLD_ROOF)/(-d[2]) if o[2] > OLD_ROOF else None
        if s:
            p = o+s*d
            # roofs: the old town west of the facade (the 2017 building's own roof
            # included) and east of the open lane and square in front of it (60 m)
            if (-1200 <= p[0] <= XF) or (XF+OPEN <= p[0] <= -300):
                best.append(s)
    # deck top (and the film) from above
    top = deck.top(t)
    if d[2] < 0 and o[2] > top:
        s = (o[2]-top)/(-d[2]); p = o+s*d
        if deck.covers(p[0], p[1], t, o[0]): best.append(s)
    # the far decks over the bay towns (same thickness schedule), from above
    if d[2] < 0 and o[2] > top:
        s = (o[2]-top)/(-d[2]); p = o+s*d
        if -6000 <= p[0] <= -1000 and 2500 <= p[1] <= 8000 and deck.radius(t) == 0:
            best.append(s)
    # cliff face x = 1850 and north end y = 450, seen from outside, between 600 and top
    if o[0] > FOOT_X[1] and d[0] < 0:
        s = (FOOT_X[1]-o[0])/d[0]; p = o+s*d
        if 600 <= p[2] <= top and p[1] <= FOOT_YN: best.append(s)
    # break walls seen from inside the break, between 600 and top
    if BX[0] <= o[0] <= BX[1] and BY[0] <= o[1] <= BY[1] and 600 <= o[2] <= top+1:
        for xp in BX:
            if d[0] != 0:
                s = (xp-o[0])/d[0]
                if s > 0:
                    p = o+s*d
                    if 600 <= p[2] <= top and BY[0] <= p[1] <= BY[1]: best.append(s)
    # the 2017 facade (x = XF, 0-12 m, 15 m wide) with its window, reveal and the desk
    if d[0] < 0 and o[0] > XF:
        s = (XF-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= 12 and abs(p[1]-YL) <= 7.5:
            in_win = SILL <= p[2] <= HEAD and abs(p[1]-YL) <= WHALF
            if not in_win: best.append(s)
            else:
                # through the opening: reveal surfaces (head, sill, jambs) over 0.3 m
                for (ax, val) in [(2, SILL), (2, HEAD), (1, YL-WHALF), (1, YL+WHALF)]:
                    if d[ax] != 0:
                        s2 = (val-o[ax])/d[ax]; q = o+s2*d
                        if s2 > 0 and XF-REVEAL <= q[0] <= XF:
                            ok = (abs(q[1]-YL) <= WHALF) if ax == 2 else (SILL <= q[2] <= HEAD)
                            if ok: best.append(s2)
                # the desk top inside (z = 7.75, from the inner face 0.8 m deep)
                if d[2] < 0:
                    s2 = (o[2]-DESK)/(-d[2]); q = o+s2*d
                    if XF-REVEAL-1.1 <= q[0] <= XF-REVEAL: best.append(s2)
    # inside the room (camera past the inner face): desk plane
    if o[0] <= XF-REVEAL and d[2] < 0:
        s = (o[2]-DESK)/(-d[2]); best.append(s)
    best = [b for b in best if b > 1e-6]
    return min(best) if best else None

CFG = {'focal': lambda t, u: 24*np.exp(np.log(85/24)*S(u)), 'dend': DEND, 'pitch': None}
TITLE_LH_MM, TITLE_W_MM = 7.0, 67.4     # line spacing and width of the title line (NIPS 2017 style)
def pitch_at(u, t=None):
    """-25 -> -45 deg: by time when CFG['pitch'] = (t0, t1), else over the segment fraction (revision 3)"""
    if CFG['pitch'] is not None and t is not None:
        return -25-20*S((t-CFG['pitch'][0])/(CFG['pitch'][1]-CFG['pitch'][0]))
    return -25-20*S(u)
def focal_at(u, t=None): return CFG['focal'](t, u)

def nearest(D, t, u, deck, nv=21, nh=15):
    o = cam_at(D); th, f = pitch_at(u, t), focal_at(u, t); best = 1e18
    for d in frame_rays(th, 0, f, nv, nh):
        s = hit(o, d, t, deck)
        if s is not None: best = min(best, s)
    return best

def simulate(deck, t0=82.0, ein=1.2, eout=1.0, cap=1.4, govern=True, T_guess=9.85, dt=1/60):
    """returns per-step rows: t, D, rate vs target, rate vs nearest surface"""
    lnD, t, rows = np.log(D0), t0, []
    lnEnd = np.log(CFG['dend'])
    # ease-out covers 0.5*cap*eout e-folds
    lnOut = lnEnd+0.5*cap*eout
    T = T_guess; tout = None
    while True:
        D = np.exp(lnD); u = min((t-t0)/T, 1.0)
        dn = nearest(D, t, u, deck)
        nominal = cap*S((t-t0)/ein) if t < t0+ein else cap
        if tout is None and lnD <= lnOut: tout = t
        if tout is not None:
            nominal = cap*(1-S((t-tout)/eout))
            if t >= tout+eout: rows.append((t, D, 0.0, 0.0)); break
        r = min(nominal, cap*dn/D) if govern else nominal
        rows.append((t, D, r, r*D/dn))
        lnD -= r*dt; t += dt
        if t > t0+30: break
    return np.array(rows)

def report(rows, label):
    t_end = rows[-1, 0]
    pk = rows[:, 3].max(); tpk = rows[rows[:, 3].argmax(), 0]
    print(f'{label}: arrives {t_end:.2f} s ({t_end-82:.2f} s); peak rate vs nearest surface {pk:.2f}/s at {tpk:.2f}')
    def when(Dv): return rows[np.argmax(rows[:, 1] <= Dv), 0]
    for Dv, name in [(5000*np.sqrt(2), 'z 5 km'), (2000*np.sqrt(2), 'z 2 km'), (1400*np.sqrt(2), 'z 1.4 km'),
                     (600*np.sqrt(2), 'z 0.6 km'), (1.27, 'outer face'), (0.85, 'inner face')]:
        print(f'   {name:10s} at {when(Dv):6.2f}')
    return t_end

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'
    if mode == 'plan':
        deck = Deck(84.8, 0.8, t_clear=85.4)
        rows = simulate(deck, govern=False)
        report(rows, 'plan as written (1.4/s against the title)')
        for tt in [83.0, 84.0, 84.6, 84.8, 85.0, 85.2, 85.4, 86.0, 88.0, 89.5, 90.0, 90.3, 90.6]:
            i = np.argmin(abs(rows[:, 0]-tt)); t, D, r, rn = rows[i]
            print(f'   t={t:6.2f} z={cam_at(D)[2]:8.1f} D={D:9.2f} rate vs nearest {rn:5.2f}/s')

if __name__ == '__main__' and mode == 'explore':
    for (tt, tc, cs) in [(84.8, 85.4, 6000), (84.0, 84.6, 6000), (83.6, 84.2, 6000), (83.2, 83.8, 6000)]:
        deck = Deck(tt, 0.8, t_clear=tc, clear_speed=cs)
        rows = simulate(deck, govern=True, T_guess=11.0)
        report(rows, f'governed, thinning {tt}-{tt+0.8}, film clears from {tc}')

if __name__ == '__main__' and mode == 'explore2':
    def fz(t0, t1, fa, fb):
        return lambda t, u: fa*np.exp(np.log(fb/fa)*S((t-t0)/(t1-t0)))
    base = Deck(84.8, 0.8, t_clear=85.4)
    early = Deck(83.2, 0.8, t_clear=83.8)
    for label, deck, focal, dend in [
        ('plan focal, end 0.30 m, plan deck', base, CFG['focal'], 0.30),
        ('24->135 mm over 85.0-88.0, end 0.48 m, plan deck', base, fz(85.0, 88.0, 24, 135), 0.48),
        ('24->135 mm over 85.0-88.0, end 0.48 m, early deck', early, fz(85.0, 88.0, 24, 135), 0.48),
        ('24->135 mm over 84.5-87.0, end 0.48 m, early deck', early, fz(84.5, 87.0, 24, 135), 0.48)]:
        CFG['focal'], CFG['dend'] = focal, dend
        rows = simulate(deck, govern=True, T_guess=10.5)
        report(rows, label)

if __name__ == '__main__' and mode == 'diag':
    def fz(t0, t1, fa, fb):
        return lambda t, u: fa*np.exp(np.log(fb/fa)*S((t-t0)/(t1-t0)))
    CFG['focal'], CFG['dend'] = fz(84.5, 87.0, 24, 135), 0.48
    deck = Deck(83.2, 0.8, t_clear=83.8)
    rows = simulate(deck, govern=True, T_guess=10.25)
    ung = simulate(deck, govern=False, T_guess=10.25)
    for tt in np.arange(82.0, 92.3, 0.5):
        i = np.argmin(abs(rows[:, 0]-tt)); t, D, r, rn = rows[i]
        j = np.argmin(abs(ung[:, 1]-D))
        print(f't={t:6.2f} z={cam_at(D)[2]:9.1f} D={D:10.2f} governed rate vs title {r:4.2f} (lag vs ungoverned {t-ung[j,0]:+.2f} s)')

if __name__ == '__main__' and mode == 'explore3':
    def fz(t0, t1, fa, fb):
        return lambda t, u: fa*np.exp(np.log(fb/fa)*S((t-t0)/(t1-t0)))
    deck = Deck(84.8, 0.8, t_clear=85.4)
    for t0 in (82.0, 81.6, 81.4):
        for fend, dend in ((85, 0.30), (135, 0.48)):
            CFG['focal'], CFG['dend'] = fz(84.5, 87.0, 24, fend), dend
            rows = simulate(deck, t0=t0, govern=True, T_guess=10.5)
            print(f'start {t0}, end {fend} mm at {dend} m:', end=' ')
            te = rows[-1, 0]
            # title >= 70 px
            k = 7*np.sin(np.radians(45))*1080*fend/20.25/1000
            t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
            print(f'arrives {te:.2f}; title 70 px at {t70:.2f}; peak vs nearest {rows[:,3].max():.2f}')

if __name__ == '__main__' and mode == 'explore4':
    def fz(t0, t1, fa, fb):
        return lambda t, u: fa*np.exp(np.log(fb/fa)*S((t-t0)/(t1-t0)))
    for tth in (84.8, 84.6, 84.4):
        deck = Deck(tth, 0.8, t_clear=tth+0.6)
        CFG['focal'], CFG['dend'] = fz(84.5, 87.0, 24, 135), 0.48
        rows = simulate(deck, t0=81.4, govern=True, T_guess=10.8)
        k = 7*np.sin(np.radians(45))*1080*135/20.25/1000
        t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
        print(f'thin from {tth}: arrives {rows[-1,0]:.2f}; title 70 px at {t70:.2f}')

if __name__ == '__main__' and mode == 'explore5':
    import c10 as M
    def fz(t0, t1, fa, fb):
        return lambda t, u: fa*np.exp(np.log(fb/fa)*S((t-t0)/(t1-t0)))
    for op in (60.0, 120.0, 200.0):
        M.OPEN = op
        deck = Deck(84.8, 0.8, t_clear=85.4)
        M.CFG['focal'], M.CFG['dend'] = fz(84.5, 87.0, 24, 135), 0.48
        rows = M.simulate(deck, t0=81.4, govern=True, T_guess=10.8)
        k = 7*np.sin(np.radians(45))*1080*135/20.25/1000
        t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
        print(f'open ground {op} m: arrives {rows[-1,0]:.2f}; title 70 px at {t70:.2f}')

if __name__ == '__main__' and mode == 'explore6':
    def fz(t0, t1, fa, fb):
        return lambda t, u: fa*np.exp(np.log(fb/fa)*S((t-t0)/(t1-t0)))
    for tth in (84.8, 84.4):
        for zw in ((84.5, 87.0), (84.0, 86.5)):
            deck = Deck(tth, 0.8, t_clear=tth+0.6)
            CFG['focal'], CFG['dend'] = fz(zw[0], zw[1], 24, 135), 0.48
            rows = simulate(deck, t0=82.0, govern=True, T_guess=10.6)
            k = 7*np.sin(np.radians(45))*1080*135/20.25/1000
            t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
            print(f'thin {tth}, zoom {zw}: arrives {rows[-1,0]:.2f}; title 70 px at {t70:.2f}')

# ---------------- revision 3 as corrected (the plan's C10) ----------------
FINAL31 = dict(t0=82.0, thin=84.4, clear=85.0, zoom=(85.0, 88.0), fend=135.0, dend=0.48, pitch=(82.5, 86.5), lh=7.0, w=110.0)
FINAL = dict(t0=79.9, thin=82.3, clear=82.9, zoom=(82.7, 85.7), fend=135.0, dend=0.48, pitch=(80.4, 84.4), lh=TITLE_LH_MM, w=TITLE_W_MM)
NEED = 90.530                   # onset of "Need" on the film clock (v8 take, offset 1.6 s)
def final_rows():
    F = FINAL
    CFG['pitch'] = F['pitch']
    CFG['focal'] = lambda t, u: 24*np.exp(np.log(F['fend']/24)*S((t-F['zoom'][0])/(F['zoom'][1]-F['zoom'][0])))
    CFG['dend'] = F['dend']
    deck = Deck(F['thin'], 0.8, t_clear=F['clear'])
    # iterate T so the pitch schedule spans the actual segment
    T = 10.5
    for _ in range(3):
        rows = simulate(deck, t0=F['t0'], govern=True, T_guess=T, dt=1/120)
        T = rows[-1, 0]-F['t0']
    return rows, deck, T

if __name__ == '__main__' and mode in ('final', 'final31'):
    if mode == 'final31': FINAL.clear(); FINAL.update(FINAL31)
    rows, deck, T = final_rows()
    F = FINAL; t0 = F['t0']; tE = rows[-1, 0]
    print(f'C10 {t0:.2f}-{tE:.2f} ({T:.2f} s); e-folds ln({D0:.0f}/{F["dend"]}) = {np.log(D0/F["dend"]):.2f}')
    print(f'peak rate against the nearest surface in view {rows[:,3].max():.3f}/s (cap 1.4)')
    def when(Dv): return rows[np.argmax(rows[:, 1] <= Dv), 0]
    for zv in (5000, 2000, 1400, 1000, 600):
        tt = when((zv-ZT)*np.sqrt(2)); D = (zv-ZT)*np.sqrt(2); x = cam_at(D)[0]
        print(f' camera at {zv:5d} m at {tt:6.2f} (x {x/1000:+.2f} km; in the break: {BX[0] <= x <= BX[1]})')
    # clearance over the sinking deck top while the camera is over the footprint outside the cleared radius
    mind = 1e9
    for t, D, r, rn in rows:
        o = cam_at(D)
        if FOOT_X[0] <= o[0] <= FOOT_X[1] and not (BX[0] <= o[0] <= BX[1]) and deck.radius(t) == 0:
            mind = min(mind, o[2]-deck.top(t))
    i = np.argmax([cam_at(D)[0] <= FOOT_X[1] for D in rows[:, 1]]); tc, Dc = rows[i, 0], rows[i, 1]
    print(f' the camera crosses the cliff line (x 1.85 km) at {tc:.2f} s, {cam_at(Dc)[2]:.0f} m up; deck top then '
          f'{deck.top(tc):.1f} m (thinning {deck.t_thin}-{deck.t_thin+deck.dur}); film cleared within {deck.radius(tc):.0f} m of the track')
    i = np.argmax([cam_at(D)[2] <= 1400 for D in rows[:, 1]])
    print(f' at 1,400 m ({rows[i,0]:.2f} s) the film is cleared within {deck.radius(rows[i,0]):.0f} m of the track')
    inbreak_cross = [(t, cam_at(D)[0]) for t, D, r, rn in rows if 600 <= cam_at(D)[2] <= deck.top(t)]
    if False:
        xs = [x for _, x in inbreak_cross]
        print(f' inside the deck\'s height band {inbreak_cross[0][0]:.2f}-{inbreak_cross[-1][0]:.2f} s at x {min(xs):.0f} to {max(xs):.0f} m '
              f'(break {BX}); film radius then {deck.radius(inbreak_cross[-1][0]):.0f} m')
    print(f' window outer face {when(1.27):.2f}, inner face {when(0.85):.2f}; clear gap at 45 deg '
          f'{(HEAD-SILL-REVEAL)*np.cos(np.radians(45)):.2f} m')
    k = F['lh']*np.sin(np.radians(45))*1080*F['fend']/20.25/1000
    t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
    print(f' title {k/F["dend"]:.1f} px at {F["dend"]} m and {F["fend"]:.0f} mm; 70 px from {t70:.2f} ("Need" at {NEED:.2f}: '
          f'{"before" if t70 <= NEED else "after"} by {abs(NEED-t70):.2f} s); '
          f'width {F["w"]*1080*F["fend"]/(20.25*F["dend"]*1000):.0f} px; frame on the page '
          f'{F["dend"]*1000*36/F["fend"]:.0f} x {F["dend"]*1000*20.25/F["fend"]:.0f} mm')
    # the title's edge speed on screen at 70 px (it grows as the camera closes in)
    i70 = np.argmax(k/rows[:, 1] >= 70); rr = rows[i70, 2]
    halfw = F['w']*1080*F['fend']/(20.25*rows[i70, 1]*1000)/2
    print(f' at 70 px the camera closes at {rr:.2f}/s, so the title\'s ends move {rr*halfw:.0f} px/s (under 300 passes)')
    print(f' old town at the start: {ypx(20, 24):.0f} px below centre')
    print(f' pitch -25 -> -45 over {F["pitch"]}: peak {QPEAK*20/(F["pitch"][1]-F["pitch"][0]):.2f} deg/s')
    worstT = max((45+pitch_at(0, tt)-tsv(focal_at(0, tt)), tt) for tt in np.arange(t0, tE, 0.02))
    cen = next(tt for tt in np.arange(t0, tE, 0.02) if ypx(45+pitch_at(0, tt), focal_at(0, tt)) < 5)
    print(f' the window: worst past title-safe {worstT[0]:.2f} deg at {worstT[1]:.2f} (<= 0 passes); within 5 px of centre from {cen:.2f}')
    Dw = 1.0*F['fend']/36+1.27       # the 1.0 m window fills the frame at its own distance
    print(f' the south window fills the frame from {rows[np.argmax(rows[:, 1] <= Dw), 0]:.2f} s')
    for tt in (84.47, 85.68, 86.28, 87.0, 88.0, 88.77):
        i = np.argmin(abs(rows[:, 0]-tt)); D = rows[i, 1]; f = focal_at(0, tt)
        print(f'   t={tt:6.2f}: z {cam_at(D)[2]:8.1f} m, frame at the title {D*36/f:8.2f} m wide (f {f:5.1f} mm)')
    # zoom against the camera's own rate
    zr = lambda t: np.log(F['fend']/24)*dS((t-F['zoom'][0])/(F['zoom'][1]-F['zoom'][0]))/(F['zoom'][1]-F['zoom'][0])
    worst = max(zr(t)-max(np.interp(t, rows[:, 0], rows[:, 2]), np.log(1.15)) for t in np.arange(F['zoom'][0], F['zoom'][1], 0.005))
    print(f' zoom 24 -> {F["fend"]:.0f} mm over {F["zoom"]}: peak {QPEAK*np.log(F["fend"]/24)/(F["zoom"][1]-F["zoom"][0]):.3f}/s; '
          f'worst (zoom - camera rate) {worst:.3f} (<= 0 passes)')
    print(' rate against the title over time:')
    for tt in np.arange(t0, tE+0.01, 0.5):
        i = np.argmin(abs(rows[:, 0]-tt)); t, D, r, rn = rows[i]
        print(f'   t={t:6.2f} z={cam_at(D)[2]:9.1f} D={D:10.2f} f={CFG["focal"](t,0):5.1f} rate {r:4.2f} vs nearest {rn:4.2f}')

if __name__ == '__main__' and mode == 'trials':
    # the final set-up with one thing changed at a time (A11 "Trials")
    base_rows, _, _ = final_rows(); t_base = base_rows[-1, 0]
    for label, change in (('thinning 0.4 s later', dict(thin=FINAL['thin']+0.4, clear=FINAL['clear']+0.4)),
                          ('zoom 0.2 s later', dict(zoom=(FINAL['zoom'][0]+0.2, FINAL['zoom'][1]+0.2))),
                          ('85 mm end at 0.30 m', dict(fend=85.0, dend=0.30))):
        keep = dict(FINAL); FINAL.update(change)
        rows, _, _ = final_rows(); F = FINAL
        k = F['lh']*np.sin(np.radians(45))*1080*F['fend']/20.25/1000
        t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
        print(f'{label}: arrives {rows[-1,0]:.2f} ({rows[-1,0]-t_base:+.2f} s against the plan); title 70 px at {t70:.2f}')
        FINAL.clear(); FINAL.update(keep)
