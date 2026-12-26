"""C10 with the pitch re-timed (-25 -> -45 over 1:22.5-1:26.5) so the window stays in title-safe; otherwise c10.py final."""
import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from common import *
import c10
from c10 import *
P0, P1 = 82.5, 86.5
STATE = {'T': 10.9}
c10.pitch_at = lambda u: -25-20*S(((82.0+u*STATE['T'])-P0)/(P1-P0))
def final_rows_new():
    F = FINAL
    c10.CFG['focal'] = lambda t, u: 24*np.exp(np.log(F['fend']/24)*S((t-F['zoom'][0])/(F['zoom'][1]-F['zoom'][0])))
    c10.CFG['dend'] = F['dend']
    deck = Deck(F['thin'], 0.8, t_clear=F['clear'])
    for _ in range(4):
        rows = c10.simulate(deck, t0=F['t0'], govern=True, T_guess=STATE['T'], dt=1/120)
        STATE['T'] = rows[-1, 0]-F['t0']
    return rows, deck, STATE['T']
rows, deck, T = final_rows_new()
F = FINAL; t0 = F['t0']; tE = rows[-1, 0]
print(f'C10 {t0:.2f}-{tE:.2f} ({T:.2f} s); peak rate vs nearest {rows[:,3].max():.3f}/s')
def when(Dv): return rows[np.argmax(rows[:, 1] <= Dv), 0]
for zv in (5000, 2000, 1400, 1000, 600):
    tt = when((zv-ZT)*np.sqrt(2)); D = (zv-ZT)*np.sqrt(2); x = cam_at(D)[0]
    print(f' camera at {zv:5d} m at {tt:6.2f} (x {x/1000:+.2f} km; in the break: {BX[0] <= x <= BX[1]})')
i = np.argmax([cam_at(D)[0] <= FOOT_X[1] for D in rows[:, 1]]); tc, Dc = rows[i, 0], rows[i, 1]
print(f' crosses the cliff line at {tc:.2f} s, {cam_at(Dc)[2]:.0f} m up; deck top {deck.top(tc):.1f} m; film cleared within {deck.radius(tc):.0f} m')
i = np.argmax([cam_at(D)[2] <= 1400 for D in rows[:, 1]])
print(f' at 1,400 m ({rows[i,0]:.2f} s) film cleared within {deck.radius(rows[i,0]):.0f} m')
print(f' window outer face {when(1.27):.2f}, inner face {when(0.85):.2f}')
k = 7*np.sin(np.radians(45))*1080*F['fend']/20.25/1000
t70 = rows[np.argmax(k/rows[:, 1] >= 70), 0]
print(f' title 70 px from {t70:.2f}')
zr = lambda t: np.log(F['fend']/24)*dS((t-F['zoom'][0])/(F['zoom'][1]-F['zoom'][0]))/(F['zoom'][1]-F['zoom'][0])
worst = max(zr(t)-max(np.interp(t, rows[:, 0], rows[:, 2]), np.log(1.15)) for t in np.arange(F['zoom'][0], F['zoom'][1], 0.005))
print(f' zoom margin (zoom - camera rate) {worst:.3f}')
print(f' pitch peak {QPEAK*20/(P1-P0):.2f} deg/s over {P0}-{P1}')
worstT = max((45+c10.pitch_at(min((tt-82)/T, 1))-tsv(c10.focal_at(min((tt-82)/T, 1), tt)), tt) for tt in np.arange(82, tE, 0.02))
print(' target vs title-safe worst', worstT)
cen = next(tt for tt in np.arange(82, tE, 0.02) if ypx(45+c10.pitch_at(min((tt-82)/T, 1)), c10.focal_at(min((tt-82)/T, 1), tt)) < 5)
print(' target within 5 px of centre from', round(cen, 2))
print(' rate against the title:')
for tt in list(np.arange(82.0, tE+0.01, 0.5)) + [86.4, 87.6, 88.1]:
    i = np.argmin(abs(rows[:, 0]-tt)); t, D, r, rn = rows[i]; u = min((t-82)/T, 1); f = c10.focal_at(u, t)
    print(f'   t={t:6.2f} z={cam_at(D)[2]:9.1f} D={D:10.2f} f={f:5.1f} pitch {c10.pitch_at(u):6.2f} frame {D*36/f:9.2f} m rate {r:4.2f} vs nearest {rn:4.2f} target {ypx(45+c10.pitch_at(u), f):4.0f} px')
# how fast does the title move on screen at 92.47 (settling)? title px/s from rate: approach only (centred)
np.save('/tmp/q4chk/c10new_rows.npy', rows)
