"""Revision 7: lines 15-18 (story L15, L16 and the regression on "a summary"; V3-11, V3-13).
Run: python3 r7_rooms.py

Two timing rules change, for the reasons the story review gives, and one stray object goes:
  - room 2 (line 15): speech is transcribed as it is spoken. She lifts her phone at 0:44.25 and speaks 0:44.45-0:45.7;
    a sound-ring leaves her phone every 0.25 s and rises out of the opening (3.5 m/s) toward the roof edge and her
    thread, so rings are leaving the window on "voice" (0:45.68-0:45.92). Her beads leave the base when her first
    ring has left the opening (0:44.85) and fall the fixed 1.2 s; they gather in the opening only after her last
    ring has left it (0:46.10), and "Running late." is whole on "text" (0:46.41), as in v3.
  - room 3 (line 16): the lease's pages begin to lift 0.55 s before the line (0:46.60; the rule allows 0.8 s), so the
    tall fan is seen rising above the window through "a long document" (0:47.15-0:47.6) and leaves the frame top
    by 0:47.61. An answer's beads leave the base once its input has cleared the window opening (not the frame:
    the input rises over the street lane, the beads come down the roof's thread, so they never meet): the fan
    clears the opening at 0:47.24, beads land 0:48.44, the summary is whole at 0:48.74, before "summary" ends
    (0:48.80). Read 0:48.75-0:50.25.
  - line 18: nothing lifts out of room 3 after its summary (v3's white card at 0:52.4 is removed). "The jobs begin
    again" is carried by new threads landing on the roof and by windows on the floor below taking their answers.
C5's keys are re-solved so every item is in title-safe while read and drifts under 300 px/s, and the pages are in
frame while they rise.
"""
import numpy as np
from common import *
import r5_c4c6 as Q
from text import lora, hand

W = Q.w
Q.T5 = np.array([43.4, 44.5, 45.7, 46.6, 47.6, 48.2, 48.75, 49.4, 50.2, 51.2, 52.5])
Q.X5 = np.array([1.0, 2.0, 3.6, 5.05, 6.65, 7.95, 9.0, 10.0, 10.9, 11.7, 12.6])
Q.V5 = np.array([0.85, 1.0, 1.45, 1.6, 1.6, 2.4, 1.65, 1.45, 1.0, 0.8, 0.75])
_A = np.gradient(Q.V5, Q.T5); _A[0], _A[-1] = 0.0, 0.0
Q.segs5 = [herm5(Q.X5[i], Q.V5[i], _A[i], Q.X5[i+1], Q.V5[i+1], _A[i+1], Q.T5[i+1]-Q.T5[i]) for i in range(len(Q.T5)-1)]
def _c5(t, d=0):
    i = min(max(np.searchsorted(Q.T5, t, side='right')-1, 0), len(Q.segs5)-1); return float(Q.segs5[i](t-Q.T5[i], d))
Q.c5 = _c5

OPEN_TOP, FRAME_TOP = 22.0+1.4, 22.0+0.5*13.5*20.25/45    # window head 23.4 m; frame top at 13.5 m out, 45 mm: 25.04 m
RING_V, PAGE_V = 3.5, 4.5                                  # m/s up the facade (ring 0.30 m, the fan 1.2 m tall)
RINGS = np.arange(44.45, 45.70+1e-6, 0.25)
FALL, FORM = 1.2, 0.3
READS = [(44.2, 45.7, 0.0, max(W(x) for x in Q.ANSWER1)/2, True, 'room 1 "Quay Diner / 400 m"'),
         (46.41, 47.61, 1*Q.PITCH_R, W('Running late.')/2, True, 'room 2 "Running late."'),
         (48.75, 50.25, 2*Q.PITCH_R, max(W('12-month lease'), W("60 days' notice"))/2, True, 'room 3 "12-month lease / 60 days\' notice"'),
         (49.4, 50.0, 3*Q.PITCH_R, W('Llego el martes.', hand)/2, False, 'room 4 "Llego el martes." (recognition)'),
         (51.15, 51.45, 3*Q.PITCH_R, 1.2, False, 'room 4 beads gathering in the opening'),
         (51.75, 52.95, 3*Q.PITCH_R, max(W('I arrive'), W('on Tuesday.'))/2, True, 'room 4 "I arrive / on Tuesday."')]

if __name__ == '__main__':
    print('== room 2 (line 15): rings on "voice", the answer on "text" ==')
    first_out = RINGS[0]+(OPEN_TOP-22.0)/RING_V; last_out = RINGS[-1]+(OPEN_TOP-22.0)/RING_V
    land = first_out+FALL; whole = max(land, last_out)+FORM
    on_voice = [r for r in RINGS if r+(OPEN_TOP-22.0)/RING_V <= 45.92 and r+(FRAME_TOP+0.15-22.0)/RING_V >= 45.68]
    print(f'  rings leave her phone every 0.25 s, 0:44.45-0:45.70, {0.30*Q.PXPM5:.0f} px across (>= 25), rising {RING_V} m/s '
          f'({RING_V*Q.PXPM5:.0f} px/s); first out of the opening {first_out:.2f}, last {last_out:.2f}')
    print(f'  rings in view above the opening during "voice" (0:45.68-0:45.92): {len(on_voice)} '
          f'(released {", ".join(f"{r:.2f}" for r in on_voice)})')
    print(f'  beads leave the base {first_out:.2f}, land through the skylight {land:.2f}, gather in the opening from {max(land, last_out):.2f} '
          f'(after the last ring has left it), "Running late." whole {whole:.2f} ("text" 46.41): {"pass" if whole <= 46.42 else "FAIL"}')
    print('\n== room 3 (line 16): the long document on its words, the summary by "summary" ==')
    LIFT = 46.60; clear = LIFT+(OPEN_TOP+1.2-22.0+0.3)/PAGE_V; gone = LIFT+(FRAME_TOP+1.2-22.0+0.3)/PAGE_V
    s_whole = clear+FALL+FORM
    print(f'  the fan (a dozen pages, 1.2 m tall) lifts {LIFT:.2f} (0.55 s before "a long document"; the rule allows 0.8 s), '
          f'clears the opening {clear:.2f}, leaves the frame top {gone:.2f}: in view rising through "a long document" (47.15-47.99)')
    print(f'  beads leave the base {clear:.2f}, land {clear+FALL:.2f}, the summary forms {clear+FALL:.2f}-{s_whole:.2f}: '
          f'whole before the end of "summary" (48.80): {"pass" if s_whole <= 48.80 else "FAIL"} (v3: 49.4)')
    print('\n== every read inside title-safe, drift under 300 px/s, one must-read item at a time ==')
    ok = True
    for a, b, yc, hw, must, name in READS:
        sp, edge = 0, 0
        for t in np.arange(a, b, 0.01):
            c = Q.c5(t) if t <= 52.5 else Q.y6(t)
            v = abs(Q.c5(t, 1)) if t <= 52.5 else 0.0
            sp = max(sp, v*Q.PXPM5); edge = max(edge, (abs(yc-c)+hw)*Q.PXPM5)
        res = sp <= 300 and edge <= 864
        ok &= res
        print(f'  {name:46s} {a:5.2f}-{b:5.2f}: drift <= {sp:3.0f} px/s, worst edge {edge:4.0f} px (864) {"pass" if res else "FAIL"}')
    must = sorted((a, b, n) for a, b, _, _, m, n in READS if m)
    clash = [(must[i][2], must[i+1][2]) for i in range(len(must)-1) if must[i+1][0] < must[i][1]-1e-6]
    print(f'  all inside and slow enough: {ok}; must-read items overlapping: {clash or "none"}')
    pe = max((abs(2*Q.PITCH_R-Q.c5(t))+1.4)*Q.PXPM5 for t in np.arange(LIFT, gone, 0.01))
    print(f'  the rising pages (texture) inside the frame: worst outer edge of room 3\'s opening {pe:.0f} px (frame 960)')
    v = [abs(Q.c5(t, 1)) for t in np.arange(43.4, 52.5, 0.01)]
    print(f'  C5 speed {min(v):.2f}-{max(v):.2f} m/s (lateral cap 6.75), never zero; ends at {Q.c5(52.5):.2f} m, {Q.c5(52.5, 1):.2f} m/s into C6 '
          '(C6 carries the truck to rest at y +13.2 m by 0:54.0, as before)')
    print('\n== line 18 (0:52.34-0:53.32) ==')
    print('  nothing lifts out of room 3 (v3\'s white card at 0:52.4-0:53.2 is gone); new threads land on the block\'s roof at the top edge '
          'and two windows on the floor below take answers (beads gathering, texture), while the camera lifts away under 1.45 m/s')

    print('\n== line 20 (0:56.37-0:58.72): the sweep at frame scale (story L20: v3\'s honey-to-cream shift could only be seen by comparing stills) ==')
    win_lum0, win_lum1, facade = 0.10, 0.65, 0.10
    print(f'  on "answered" (0:57.64) a front of light crosses the visible city from the near new town to the old town in 1.0 s; each answer window '
          f'(a third of the lit ones) jumps from luminance {win_lum0:.2f} to {win_lum1:.2f} (x{win_lum1/win_lum0:.1f}; v3 x2.2 honey to cream) with a soft '
          f'halo 3 x its size, never under 6 px across, held 1.2 s, then settles to 0.35')
    print(f'  a window against its facade at the peak: {(win_lum1+0.05)/(facade+0.05):.1f}:1, so a 2 px window (2.5 km) with its 6 px halo is a '
          'bright point, and the front reads as a wave of points crossing the frame')
    for d, px in ((300, 16), (900, 5), (2500, 2)):
        print(f'   {d:5d} m: window {px:2d} px, with halo {max(3*px, 6):2d} px')
    share = 0.40*0.20*(1/3)*0.45/0.45*4.0
    print(f'  estimate: answer windows with halos cover about {share*100:.1f} % of the city\'s area; the city\'s mean luminance rises about '
          f'{share*(win_lum1-win_lum0)/0.12*100:.0f} % within the 1.0 s front, a visible brightening, not a texture change')
