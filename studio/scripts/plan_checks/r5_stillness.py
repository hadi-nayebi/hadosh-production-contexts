"""Revision 5: a stillness estimate for every script line (rules faults F01, F02, F25; the
client's gate: no stretch over 2.0 s with no visible change).

The estimate predicts the share of 1080p pixels that change by more than one drawing step
in 0.1 s (the rules reviewer's "p3"), from what the plan puts on screen:
  - each moving element: its coverage c (share of the frame its moving pixels occupy) and
    its on-screen speed v (px/s) against its feature size w (px): changed = c x min(1, v x 0.1 / w);
  - the camera: the textured share of the frame moving at the camera's image speed.
Sources combine as 1 - prod(1 - changed). A frame counts as visibly moving at p3 >= 3 %
(the animatic's measured near-stills were below 2 %). Calibration: revision 4's line 8
(the 8 m/s drift, 9 px/s, and a 6 px tidemark) gives 1.6 % here; the rules review measured
under 2 %. This is a planning estimate: the gate's frame difference on the render decides.
Run: python3 r5_stillness.py
"""
import numpy as np
import v8_times as V

def cam_img(t):
    """the camera's image speed at the frame's outer third (px/s), per segment, from the
    revision 5 camera checks (r5_*.py and the revision 4 scripts for unchanged segments)"""
    K = [(0.0, 2.4, 40), (2.4, 9.0, 260), (9.0, 13.1, 420), (13.1, 35.4, 1), (35.4, 36.0, 60), (36.0, 43.0, 600),
         (43.0, 52.5, 230), (52.5, 53.45, 60), (53.45, 60.6, 380), (60.6, 61.0, 60), (61.0, 67.3, 240), (67.3, 74.0, 420),
         (74.0, 79.4, 300), (79.4, 90.6, 500), (90.6, 92.15, 70), (92.15, 97.0, 700), (97.0, 111.5, 120),
         (111.5, 114.5, 150), (114.5, 126.5, 450), (126.5, 127.3, 40), (127.3, 134.0, 500), (134.0, 136.3, 55),
         (136.3, 138.6, 110), (138.6, 139.7, 40), (139.7, 144.4, 200), (144.4, 145.4, 60)]
    for a, b, v in K:
        if a <= t < b: return v
    return 0

# (t0, t1, label, coverage, speed px/s, feature px): characters and ambient layers
SRC = [
    (0.9, 1.7, 'her line lifts off the screen and floats out', 0.06, 120, 8),
    (1.7, 9.4, 'the hero line rising / resting / splitting (tracked, its glyph edges reflow)', 0.05, 40, 8),
    (2.9, 13.1, 'words rising from every window over the city (texture)', 0.020, 60, 6),
    (6.68, 9.4, 'the split and the crack: capsules separating and hanging', 0.04, 60, 10),
    (12.65, 13.55, 'the wall sinks to the 2024 film (side-on)', 0.45, 900, 40),
    (13.55, 14.21, 'the film\'s glint travelling along it', 0.004, 1500, 20),
    (14.21, 16.71, 'the film swells to the wall', 0.45, 370, 40),
    (13.1, 36.0, 'ambient: words rising from the waterfront under the base (texture)', 0.012, 40, 6),
    (13.1, 36.0, 'ambient: the deck\'s billowed top rolling against the sky', 0.06, 6, 20),
    (17.38, 23.9, 'sheets lifting off the whole coast and gathering at the foot', 0.035, 80, 6),
    (17.4, 24.3, 'the strip filling (its front rising, one eased curve, done as line 7 ends)', 0.10, 14, 6),
    (24.3, 24.8, 'the strip\'s feathered top edge settling', 0.04, 20, 6),
    (24.95, 26.2, 'the glint along the tidemark (crossing centre on "tenth")', 0.006, 1536, 25),
    (25.9, 27.5, 'a band of light climbs the face from the tidemark to the top', 0.22, 500, 60),
    (27.5, 28.11, 'the strip\'s top edge brightens as the copy gathers', 0.05, 30, 6),
    (28.11, 34.9, 'copies climbing the face (full-width rows of text)', 0.08, 150, 6),
    (34.5, 36.0, 'the last copy settling; its tidemark drawing', 0.03, 40, 6),
    (39.87, 43.4, 'the first rain: threads forming, beads falling onto the new town', 0.03, 300, 8),
    (41.0, 54.0, 'rooms warming, beads through skylights, answers forming / inputs lifting', 0.03, 120, 8),
    (43.4, 61.0, 'rain on every roof in view (threads and beads)', 0.025, 200, 6),
    (53.66, 59.0, 'sound-rings rising over the district (line 19), answer-blocks flashing (line 20)', 0.02, 60, 10),
    (61.64, 64.5, 'current pulses along the corridors and feeders; blocks lighting in a wave', 0.05, 400, 10),
    (64.5, 66.6, 'the rain brightening; the same blocks warming in the same order', 0.10, 300, 10),
    (67.6, 74.0, 'the break\'s walls passing; the deck top churning below', 0.20, 60, 30),
    (74.63, 75.83, 'the honey glow over the land fading', 0.50, 200, 80),
    (75.85, 78.35, 'electric lights spreading along coasts and rivers', 0.15, 80, 6),
    (79.36, 83.61, 'honey points growing inside the lights', 0.10, 40, 6),
    (83.61, 85.0, 'the rewind: the deck sinking, beads climbing back up, threads going out', 0.25, 400, 20),
    (85.0, 90.6, 'the trail\'s light running down; the building growing in frame', 0.10, 200, 20),
    (90.6, 92.15, 'the lamp\'s pool and the page\'s curl; the title read (held)', 0.02, 20, 10),
    (98.0, 111.0, 'marker drawing on (bead into "cup", arcs drawing, glints)', 0.02, 120, 6),
    (111.5, 119.0, 'the drawing filling with light; the old town\'s text streaming into the windows', 0.06, 200, 8),
    (116.8, 123.0, 'the model\'s light rising off the roof and gathering into the seed', 0.06, 120, 20),
    (120.4, 125.2, 'the first drop, showers, the film spreading east', 0.08, 300, 20),
    (125.3, 127.6, 'the swell, side-on (line 5\'s curve)', 0.45, 380, 40),
    (127.6, 136.3, 'rain on every roof; rooms warming', 0.03, 200, 6),
    (134.3, 139.7, 'people in the three windows: typing, the reply forming, a dish passing', 0.02, 60, 8),
    (136.7, 139.7, 'her message typed, lifting off, held', 0.05, 80, 8),
    (139.66, 145.4, '"river" lifting; the river\'s water and the rain far off', 0.05, 40, 8),
]
TEXTURED = 0.6          # share of the frame with texture that a camera move visibly shifts (soft painted world: edges ~40 px apart)

def p3(t):
    keep = 1.0
    v = cam_img(t)
    keep *= 1-TEXTURED*min(1.0, v*0.1/40.0)
    for a, b, _, c, sp, w in SRC:
        if a <= t < b:
            keep *= 1-c*min(1.0, sp*0.1/w)
    return 1-keep

if __name__ == '__main__':
    ts = np.arange(0, 145.4, 0.1)
    P = np.array([p3(t) for t in ts])
    lines = V.lines()
    print('line  time             min p3   mean p3  longest run under 3 %')
    worst_all = 0
    for n, s, e, txt in lines:
        m = (ts >= s-0.3) & (ts <= e+0.3)
        run = best = 0
        for x in P[m]:
            run = run+1 if x < 0.03 else 0; best = max(best, run)
        worst_all = max(worst_all, best*0.1)
        print(f'{n:3d}  {V.mmss2(s)}-{V.mmss2(e)}  {P[m].min()*100:6.1f} %  {P[m].mean()*100:6.1f} %   {best*0.1:4.1f} s   {txt[:44]}')
    run = best = 0; start = None; bad = []
    for t, x in zip(ts, P):
        if x < 0.03:
            if run == 0: start = t
            run += 1
        else:
            if run*0.1 > 0.5: bad.append((start, run*0.1))
            run = 0
    print('\nall stretches under 3 % longer than 0.5 s, whole film:', ', '.join(f'{V.mmss(a)} ({d:.1f} s)' for a, d in bad) or 'none')
    print(f'longest: {max((d for _, d in bad), default=0):.1f} s (the gate fails any over 2.0 s)')
    print(f'\ncalibration, revision 4 line 8 (drift 9 px/s, a 6 px tidemark): '
          f'{(1-(1-TEXTURED*min(1, 0.9/40))*(1-0.003*min(1, 100*0.1/6)))*100:.1f} % (measured under 2 %)')
