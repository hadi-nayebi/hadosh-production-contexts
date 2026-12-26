"""C11 (re-blocked in revision 3) to C15: rises, glides, zooms against the camera's
own rate, pitch peaks, minimum times. Run: python3 c11_c15.py"""
import numpy as np
from scipy.integrate import quad
from common import *

print('== C11 inside the 2017 office ==')
DESK, FLOOR = 7.75, 7.0
d0, h0 = 0.48, 0.48/np.sqrt(2)               # C10's end: 0.48 m from the title, 45 deg down
east = h0                                     # the camera is 0.34 m east of the title
h1 = 1.00                                     # rise to 1.0 m above the desk (1.75 m above the floor)
d1 = np.hypot(east, h1)
rise_e = np.log(d1/d0); zoom_e = np.log(135/65)
RISE = (93.6, 96.6)
print(f' rise {h0:.2f} -> {h1:.2f} m above the desk over {RISE}: distance to the page {d0} -> {d1:.2f} m, '
      f'{rise_e:.3f} e-folds, peak {QPEAK*rise_e/(RISE[1]-RISE[0]):.3f}/s (height cap 0.7)')
print(f' zoom 135 -> 65 mm over the same window: {zoom_e:.3f} e-folds, peak {QPEAK*zoom_e/(RISE[1]-RISE[0]):.3f}/s; '
      f'zoom/rise ratio {zoom_e/rise_e:.2f} at every moment (same window, same ease: <= 1 passes)')
P0, P1, PT = 93.6, 98.3, 0.5
cruise = (45-4)/(P1-P0-PT)
print(f' pitch -45 -> -4 over {P0}-{P1} with {PT} s quintic ramps: cruise {cruise:.2f} deg/s (cap 10)')
# the glide west toward the board: from 7.7 m to 5.5 m from it, full quintic over 96.4-99.0
G0, G1, gd0, gd1 = 96.0, 98.6, 7.7, 5.5
vpk = QPEAK*(gd0-gd1)/(G1-G0)
print(f' glide {gd0} -> {gd1} m from the board over {G0}-{G1}: peak {vpk:.2f} m/s; '
      f'against the board {vpk/(0.5*(gd0+gd1)):.2f}/s; against the floor in view (1.75 m below, lower edge '
      f'~27 deg down) {vpk/(1.75/np.sin(np.radians(27))):.2f}/s (axial cap 0.7)')
LET = 0.127   # marker line height (m)
def board_px(dist, f=65): return LET*pxpm(dist, f)
print(f' marker letters {LET*100:.1f} cm: {board_px(6.0):.0f} px at 6.0 m, {board_px(5.5):.0f} px at 5.5 m (65 mm)')
# when is the English inside title-safe? text 1.2-1.5 m above the floor, camera 1.75 m
for t in np.arange(97.0, 98.4, 0.1):
    u = (t-P0)
    # pitch with ramps: integrate a trapezoid of rate
    ts = np.linspace(P0, t, 400)
    rate = np.array([cruise*min(1, S((x-P0)/PT), S((P1-x)/PT)) for x in ts])
    p = -45+np.trapezoid(rate, ts)
    dist = gd0-(gd0-gd1)*S((t-G0)/(G1-G0))
    top = np.degrees(np.arctan((1.5-1.75)/dist)); bot = np.degrees(np.arctan((1.2-1.75)/dist))
    inside = top-p <= tsv(65) and p-bot <= tsv(65)
    if inside and board_px(dist) >= 70:
        print(f' the English is inside title-safe and at 70 px or more from {t:.1f} s (pitch {p:.1f} deg, {dist:.2f} m, {board_px(dist):.0f} px)')
        break
print(f' drift north 0.2-0.3 m/s at 5.5 m and 65 mm: {0.2*pxpm(5.5, 65):.0f}-{0.3*pxpm(5.5, 65):.0f} px/s; '
      f'frame at the board {5.5*36/65:.2f} x {5.5*20.25/65:.2f} m')
print(f' settle 5 mm/s at 0.48 m and 135 mm: {5*1080*135/(20.25*480):.0f} px/s')

print('\n== C12-C15 ==')
print(f' C12 pitch -4 -> -8 (114.0-120.0): {QPEAK*4/6:.2f} deg/s; zoom 65 -> 28 over 114.5-119.5: '
      f'peak {peak_log_rate(65, 28, 5.0):.3f}/s (the rise runs at 0.45/s)')
print(f' C13 retreat 2.1 km at 450 m: minimum at 0.7 against the roofs directly below (425 m) '
      f'{2100/(0.7*425):.2f} s; against the nearest roofs in view (lower edge at -8-{halfv(28):.1f} deg) '
      f'{2100/(0.7*425/np.sin(np.radians(8+halfv(28)))):.2f} s; planned 8.0 s')
val, _ = quad(lambda z: 1/(0.7*np.hypot(17, z-24)) if z > 24 else 1/(0.7*17), 22, 450)
print(f' C14 descent 450 -> 22 m with the face 17 m away: {val:.2f} s before eases; planned 6.7 s')
print(f' C14 pitch -8 -> 0 (129.3-136.0): {QPEAK*8/6.7:.2f} deg/s; zoom 28 -> 35 (130.0-133.0): '
      f'{pct(peak_log_rate(28, 35, 3.0)):.2f} %/s; push 17 -> 8 m (138.4-140.6): peak {peak_log_rate(17, 8, 2.2):.2f}/s')
print(f' C15 22 -> 300 m with the word: {np.log(300/22):.2f} e-folds in 3.0 s = {np.log(300/22)/3:.2f}/s average')
print(f' line 39 text at 8 m: {0.45*pxpm(8, 35):.0f} px; at 12 m {0.45*pxpm(12, 35):.0f} px')
print(f' line 38 at 17 m and 35 mm: frame {17*36/35:.2f} m wide, {pxpm(17, 35):.1f} px/m, '
      f'people {1.3*pxpm(17,35):.0f}-{1.7*pxpm(17,35):.0f} px')
