import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from common import *
import c10
def run(p0, p1, thin, clear, z0, z1, verbose=False):
    def make(T): return lambda u: -25-20*S(((82.0+u*T)-p0)/(p1-p0))
    T = 10.8
    c10.CFG['focal'] = lambda t, u: 24*np.exp(np.log(135/24)*S((t-z0)/(z1-z0)))
    c10.CFG['dend'] = 0.48
    deck = c10.Deck(thin, 0.8, t_clear=clear)
    for _ in range(3):
        c10.pitch_at = make(T)
        rows = c10.simulate(deck, t0=82.0, govern=True, T_guess=T, dt=1/120)
        T = rows[-1, 0]-82.0
    t, D = rows[:, 0], rows[:, 1]
    t70 = t[np.argmax(7*np.sin(np.radians(45))*1080*135/(20.25*D*1000) >= 70)]
    # zoom rate vs camera rate
    zr = lambda tt: np.log(135/24)*dS((tt-z0)/(z1-z0))/(z1-z0)
    marg = max(zr(tt)-np.interp(tt, t, rows[:, 2]) for tt in np.arange(z0, z1, 0.01))
    worst = max(45+c10.pitch_at(min((tt-82)/T, 1))-tsv(c10.focal_at(min((tt-82)/T, 1), tt)) for tt in np.arange(82, t[-1], 0.02))
    print(f'pitch {p0}-{p1} thin {thin} clear {clear} zoom {z0}-{z1}: arrives {t[-1]:.2f}; title 70 px {t70:.2f}; peak {rows[:,3].max():.3f}; zoom-camera {marg:+.3f}; target past title-safe {worst:+.2f} deg')
    return rows, T
if __name__ == '__main__':
    for args in [(82.5, 86.5, 84.4, 85.0, 85.0, 88.0), (82.5, 86.5, 84.4, 85.0, 84.6, 87.6), (82.5, 86.5, 84.4, 85.0, 85.5, 88.5),
                 (82.5, 86.5, 84.0, 84.6, 85.0, 88.0), (82.0, 86.0, 84.4, 85.0, 84.6, 87.6)]:
        run(*args)
