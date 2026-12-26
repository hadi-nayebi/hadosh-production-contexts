"""Revision 6: the rooms' reading budget (lines 14-17: story L15, L17; rules R2-11, R2-17) and the 2017
office (line 29's opening, R2-10; line 31's drawing order, story L31).
Run: python3 r6_rooms_c11.py

Rooms. C5's truck is unchanged (r5_c4c6.py). The new timings, each answer still forming only after its
input has left the frame and its beads have fallen the fixed 1.2 s:
  room 2: she speaks 0:44.0-0:44.7, the rings rise and leave the frame by 0:44.9, beads 0:44.9 -> 0:46.1,
          "Running late." forms 0:46.1-0:46.4, whole on "text" (0:46.41), read 0:46.4-0:47.6;
  room 3: the lease's fan of pages lifts on "a long document" (0:47.15), leaves by 0:47.75, beads 0:47.75 ->
          0:48.95, the summary forms 0:48.95-0:49.25, read 0:49.25-0:50.75;
  room 4: the Spanish line lifts off the card 0:49.36 ("Words"; recognition text, sharing the frame with
          room 3's read), shown in the opening 0:49.4-0:50.0, out by 0:50.25; beads 0:50.25 -> 0:51.45 run
          down the thread above his roof ("are read") and gather in his opening from 0:51.15 ("in"), the
          English forms 0:51.45-0:51.75, whole inside "another" (0:51.50-0:51.84), read 0:51.75-0:52.95.
C5's truck runs faster between room 2's read and room 3's (2.4 m/s at 0:48.4, when nothing must be read)
so room 4 is inside title-safe from 0:49.4.
"""
import numpy as np
from common import *
import r5_c4c6 as Q
from text import lora, hand

W = Q.w
# C5's truck, revision 6: the same start and end, faster between room 2's read and room 3's, so room 4 is
# inside title-safe when the Spanish lifts (49.4); every read still drifts under 300 px/s (1.69 m/s)
Q.T5 = np.array([43.4, 44.5, 45.7, 46.6, 47.6, 48.4, 49.25, 50.2, 51.2, 52.5])
Q.X5 = np.array([1.0, 2.0, 3.6, 5.0, 6.6, 8.45, 10.0, 11.0, 11.8, 12.6])
Q.V5 = np.array([0.85, 1.0, 1.5, 1.55, 1.6, 2.5, 1.6, 0.95, 0.8, 0.75])
_A = np.gradient(Q.V5, Q.T5); _A[0], _A[-1] = 0.0, 0.0
Q.segs5 = [herm5(Q.X5[i], Q.V5[i], _A[i], Q.X5[i+1], Q.V5[i+1], _A[i+1], Q.T5[i+1]-Q.T5[i]) for i in range(len(Q.T5)-1)]
def _c5(t, d=0):
    i = min(max(np.searchsorted(Q.T5, t, side='right')-1, 0), len(Q.segs5)-1); return float(Q.segs5[i](t-Q.T5[i], d))
Q.c5 = _c5
READS = [(44.2, 45.7, 0.0, max(W(x) for x in Q.ANSWER1)/2, True, 'room 1 "Quay Diner / 400 m"'),
         (46.4, 47.6, 1*Q.PITCH_R, W('Running late.')/2, True, 'room 2 "Running late."'),
         (49.4, 50.0, 3*Q.PITCH_R, W('Llego el martes.', hand)/2, False, 'room 4 "Llego el martes." (recognition)'),
         (49.25, 50.75, 2*Q.PITCH_R, max(W('12-month lease'), W("60 days' notice"))/2, True, 'room 3 "12-month lease / 60 days\' notice"'),
         (51.15, 51.45, 3*Q.PITCH_R, 1.2, False, 'room 4 beads gathering in the opening'),
         (51.75, 52.95, 3*Q.PITCH_R, max(W('I arrive'), W('on Tuesday.'))/2, True, 'room 4 "I arrive / on Tuesday."')]

if __name__ == '__main__':
    print('== rooms: every item inside title-safe while shown, drift under 300 px/s, one must-read at a time ==')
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
    clash = [(must[i][2], must[i+1][2]) for i in range(len(must)-1) if must[i+1][0] < must[i][1]]
    print(f'  all inside and slow enough: {ok}; must-read items overlapping: {clash or "none"}')
    print('  rule check (an answer only after its input left the frame, beads 1.2 s): room 2 rings out 44.9 -> land 46.1; '
          'room 3 pages out 47.75 -> land 48.95; room 4 card line out 50.25 -> land 51.45')
    print('  on the words: "voice" 45.68 = beads on the thread above room 2 (her rings left 44.9); "text" 46.41 = "Running late." whole; '
          '"a long document" 47.15 = the pages lift; "summary" 48.46 = beads falling, the summary whole 49.25 (0.45 s after the word); '
          '"are read" 50.93-51.26 = beads on his thread; "in" 51.38 = beads in his opening; "another" 51.50-51.84 = the English forming, whole at 51.75')
    ring = 0.30*Q.PXPM5
    print(f'  room 2\'s sound-rings at the window (word law at 22 m: 0.30 m across as they leave her phone) = {ring:.0f} px (>= 20)')

    print('\n== the 2017 office, line 29 (1:31.24-1:37.51): what fills the frame as the camera rises and tilts ==')
    # set (revision 6): open dictionaries on the desk round the paper (0.25-0.9 m from the title), the reading table
    # from 1.2 m to 6.4 m west of the title (top 7.75 m, books along it), the board's frame 7.4 m west, 0.55-2.00 m up
    DESK, FLOOR, WALL, BOARD = 7.75, 7.0, 7.4, (7.55, 9.0)
    import r5_c11 as K
    K.zcam = lambda t: DESK+ease(t, 92.15, 94.65, 0.375, 1.00)
    K.focal = lambda t: log_ease(t, 92.15, 95.05, 150.0, 65.0)
    RK = K.simulate()
    def rise(t): return K.zcam(t)-DESK
    def tilt(t): return float(np.interp(t, RK[:, 0], RK[:, 1])) if t <= RK[-1, 0] else float(RK[-1, 1])
    focal = K.focal
    def glide(t): return ease(t, 93.9, 96.4, 0.0, 2.24)
    print('   t      eye(m)  pitch  f mm   share of the frame on: books/desk   table   board   bare floor/wall')
    worst_bare = (0, 0)
    for t in np.arange(92.15, 97.01, 0.25):
        h = DESK+rise(t); p = tilt(t); f = focal(t); x0 = 0.375+glide(t)       # camera x west of the title
        hv = halfv(f); counts = {'books': 0, 'table': 0, 'board': 0, 'bare': 0}
        for a in np.linspace(p-hv, p+hv, 41):
            if a >= 0:
                zw = h+(WALL-x0)*np.tan(np.radians(a)); counts['board' if BOARD[0] <= zw <= BOARD[1] else 'bare'] += 1; continue
            d = (h-DESK)/np.tan(np.radians(-a))                 # where the ray meets the desk/table height
            xd = x0+d
            if xd <= 0.9: counts['books'] += 1
            elif xd <= 6.4: counts['table'] += 1
            else:
                zw = h-(WALL-x0)*np.tan(np.radians(-a))
                counts['board' if BOARD[0] <= zw <= BOARD[1] else 'bare'] += 1
        n = sum(counts.values()); bare = counts['bare']/n
        if bare > worst_bare[0]: worst_bare = (bare, t)
        print(f'  {t:6.2f}  {h-DESK:5.2f}  {p:6.1f} {f:5.1f}       {counts["books"]/n*100:4.0f} %       {counts["table"]/n*100:4.0f} %  '
              f'{counts["board"]/n*100:4.0f} %    {bare*100:4.0f} %')
    print(f'  most bare floor or wall in any frame: {worst_bare[0]*100:.0f} % at {worst_bare[1]:.2f} (revision 5: the whole frame bare 1:33.3-1:33.9)')
    pv = max(r[2]*r[4]*np.pi/180*540/10.125 for r in RK)
    print(f'  the tilt (revision 5\'s governor, r5_c11.py, with the lens starting at 150 mm): -45 -> {RK[-1,1]:.1f} deg over 92.15-{RK[-1,0]:.2f}, '
          f'image speed at the frame centre <= {pv:.0f} px/s (cap 700); the frame holds the desk\'s dictionaries round the paper to about 1:32.8, '
          f'so the paper leaves inside a frame of books, not over bare desk')

    print('\n== line 31 (1:42.50-1:45.52): the architecture drawn around attention ==')
    marks = [(102.50, 103.40, 'attention motif drawn first, centred where the diagram goes: a fan of arcs from five dots into one (honey #B9772A, 8 px)'),
             (103.40, 103.95, 'a freshly erased patch of board round it (eraser smear), so the new drawing is the darkest marker on the board'),
             (103.95, 104.73, '"a new architecture": the first stack of six boxes drawn outward around the motif, bottom to top, each with its own small fan'),
             (104.20, 104.80, 'the second stack drawn beside it, the dashed link from the first into the second'),
             (104.79, 105.52, '"around attention": every fan glints honey together, the centre one brightest; the stacks stay black')]
    for a, b, s in marks:
        print(f'  1:{a-60:05.2f}-1:{b-60:05.2f}: {s}')
    print('  every stroke is drawn in writing order at about 1.2 m/s on the board (35 px/s at 65 mm and 5.5 m: one stroke per 0.1-0.3 s), '
          'never wiped in; the drift north is 0.30-0.42 m/s (190-263 px/s) and nothing here must be read')
