import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from common import *
import c10
variants = [(82.0, 86.0), (82.0, 86.5), (82.5, 86.5), (83.0, 86.6)]
for (p0, p1) in variants:
    c10.pitch_at = lambda u, p0=p0, p1=p1, _t=[None]: None  # placeholder
    # pitch by time: simulate passes u = (t-82)/T; rebuild t from u with T
    def make(T):
        return lambda u: -25-20*S(((82.0+u*T)-p0)/(p1-p0))
    T = 10.57
    for _ in range(3):
        c10.pitch_at = make(T)
        F = c10.FINAL
        c10.CFG['focal'] = lambda t, u: 24*np.exp(np.log(F['fend']/24)*S((t-F['zoom'][0])/(F['zoom'][1]-F['zoom'][0])))
        c10.CFG['dend'] = F['dend']
        deck = c10.Deck(F['thin'], 0.8, t_clear=F['clear'])
        rows = c10.simulate(deck, t0=82.0, govern=True, T_guess=T, dt=1/120)
        T = rows[-1, 0]-82.0
    t = rows[:, 0]; D = rows[:, 1]
    worst = 0; worst_t = None
    for tt in np.arange(82.0, t[-1], 0.05):
        u = min((tt-82)/T, 1); off = 45+c10.pitch_at(u); f = c10.focal_at(u, tt)
        m = off-tsv(f)
        if m > worst: worst, worst_t = m, tt
    def when(Dv): return t[np.argmax(D <= Dv)]
    # title 70 px: 15 px/mm*... title px = 7*sin45 * 1080*f/(20.25*D*1000)
    tp = [(tt, 7*np.sin(np.radians(45))*1080*135/(20.25*Dv*1000)) for tt, Dv in zip(t, D)]
    t70 = next(tt for tt, px in tp if px >= 70)
    pk = QPEAK*20/(p1-p0)
    print(f'pitch over {p0}-{p1} (peak {pk:.2f} deg/s): arrives {t[-1]:.2f}; peak vs nearest {rows[:,3].max():.3f}; title 70 px at {t70:.2f}; '
          f'outer face {when(1.27):.2f}; target worst past title-safe {worst:.2f} deg at {worst_t}')
    for tt in (85.0, 86.0, 86.4, 87.0, 87.6, 88.1, 89.0, 90.5):
        i = np.argmin(abs(t-tt)); u = min((tt-82)/T, 1); f = c10.focal_at(u, tt); z = c10.cam_at(D[i])[2]
        print(f'   t={tt}: z {z:7.1f} D {D[i]:8.2f} f {f:5.1f} pitch {c10.pitch_at(u):6.2f} frame {D[i]*36/f:7.2f} m; target {ypx(45+c10.pitch_at(u), f):5.0f} px below centre')
