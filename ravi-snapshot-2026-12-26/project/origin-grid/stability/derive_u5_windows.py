#!/usr/bin/env python3
"""A00r (Dec 24 2026): derive the Unit 5 v7 frame constants on the FIXED A00c timemap. Pure Python.

Inputs: camera dump of the fixed base (A00: u5-camera-v7fixed.json), the fixed map (u5-timemap-v7.json +
timewarp.py), the old pre-A00c map (timemap-backup, only to translate frames that were picked on the old
sagged picture into the same CONTENT on the new one), ab/words-u5-v7.json (3236 f voice) and motion-plan.json.

Rules (one per constant, no hand numbers):
  B_ARRIVE   joint reaches O at base t=LOCAL (motion-plan B053.1) -> new frame on the default clock, rounded up
             (A11 rule: pulse peaks when the branch point arrives).
  C1 appear  the camera's big turn before the line (largest rotation run in f1100-1593 of the dump) must be
             over; first frame after it where the distant grid's edge-on angle >= 15 deg (FIX-SPEC).
  C1 exit0   the bend slide start = first frame >= 1593 where the camera position moves (A14: the distant grid
             dissolves WITH the slide); leave = exit0 + 16 thin + 22 retract (A14 timing); must end before the
             dashed lines start fading (DASH_OUT[0]).
  C2         content-equivalent of the J57 C2 window (old 1989-2353 picked on the old base149 picture):
             same base content on the default clock.
  DASH_IN    content-equivalent of the old dash fade-in (tips bunch as the camera slides): camera clock.
  DASH_OUT   content-equivalent of the old dash fade-out (landing, curves cover them): default clock.
  A08        the fleet passage = content-equivalent of old 2177-2630 (base t 66.32-80.24); asserted camera-still
             in the dump (A08 itself re-derives the window from visibility at run time and checks against this).
  slide_src  the two-way slide positions J57b reuses for the look-back (old f1615-1716 on the old camera clock)
             -> same camera content on the new camera clock.
  C3 / landed / look-back hold: content shift reported only (A00c: <= 3.9 f), not changed here.
Writes --out JSON; exit 1 on any failed assert.
"""
import argparse, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GR = os.path.join(ROOT, 'origin-grid', 'grammar')
sys.path.insert(0, GR); sys.path.insert(0, HERE)
from timewarp import build                                  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--cam', default=os.path.join(HERE, 'u5-camera-v7fixed.json'))
ap.add_argument('--out', default=os.path.join(HERE, 'u5-windows-v7fixed.json'))
a = ap.parse_args()

os.environ['CAM_JSON'] = a.cam
import camera_lookback as cl                                 # noqa: E402  (reads CAM_JSON)

M = json.load(open(os.path.join(GR, 'u5-timemap-v7.json')))
MO = json.load(open(os.path.join(GR, 'timemap-backup', 'u5-timemap-v7.pre-A00c.json')))
src = open(os.path.join(GR, 'timemap-backup', 'u5_timemap.pre-A00c.py')).read()
ns = {}; exec(src[src.index('def make_w'):src.index('w = make_w')], ns); make_old = ns['make_w']
N = int(M['new_end']); assert N == 3236
wd, P = build(M); assert list(P) == ['Camera'], list(P); wc = P['Camera']
od = make_old(MO['anchors']); oc = make_old(MO['prefix_anchors']['Camera'])
W7 = json.load(open(os.path.join(GR, 'ab', 'words-u5-v7.json')))
assert max(w['f1'] for w in W7) <= N, 'words file is not the 3236 version'
PLAN = json.load(open(os.path.join(ROOT, 'unit5-ravi-v2/project/motion-plan.json')))['B053.1']
BEGIN, CLOSE, LOCAL = PLAN['in']; RETURN, WIDE = PLAN['out']

def inv(f, old):
    """fractional new frame g with f(g) = old (f monotone)."""
    for g in range(2, N + 1):
        if f(g) >= old - 1e-9:
            d = f(g) - f(g - 1)
            return g - 1 + (old - f(g - 1)) / d if d > 0 else float(g)
    return float(N)
content = lambda old_v7, clock='d': inv(wd, od(old_v7)) if clock == 'd' else inv(wc, oc(old_v7))
basef = lambda t: 30.0 * t + 1

F = cl._existing()                    # the dump at CAM_JSON
assert len(F) == N and min(F) == 1 and max(F) == N, (len(F), min(F), max(F))
fails = []
def chk(ok, msg):
    print(('  ok   ' if ok else '  FAIL ') + msg)
    if not ok: fails.append(msg)

def rot_step(f):
    D = F[f][:3, :3].T @ F[f + 1][:3, :3]
    return math.degrees(math.acos(max(-1., min(1., (np.trace(D) - 1) / 2))))
def pos_step(f): return float(np.linalg.norm(F[f + 1][:3, 3] - F[f][:3, 3]))
def word(txt, near):
    c = [x for x in W7 if txt.lower() in x['w'].lower()]
    return min(c, key=lambda x: abs(x['f0'] - near))

out = {'source_cam': os.path.basename(a.cam), 'map': 'u5-timemap-v7.json (A00c)', 'rules': __doc__.split('Rules')[1].split('Writes')[0].strip()}

# B_ARRIVE
b_exact = inv(wd, basef(LOCAL)); B_ARRIVE = math.ceil(b_exact - 1e-9)
w_local, w_origin = word('local', 1769), word('origin', 1776)
out['B_ARRIVE'] = B_ARRIVE; out['B_ARRIVE_exact'] = round(b_exact, 2)
out['rest_at_O'] = [round(inv(wd, basef(LOCAL)), 1), round(inv(wd, basef(RETURN)), 1)]
chk(1744 < B_ARRIVE < 2019, f'B_ARRIVE {B_ARRIVE} (exact {b_exact:.2f}) inside B 1744-2019')
chk(w_local['f0'] <= B_ARRIVE <= w_origin['f1'] + 2, f'B_ARRIVE on "local origin." ({w_local["f0"]}-{w_origin["f1"]})')

# C1 appear: largest rotation run before the line
steps = {f: rot_step(f) for f in range(1100, 1593)}
runs, cur = [], None
for f in range(1100, 1593):
    if steps[f] > 0.05:
        cur = [f, f + 1, steps[f]] if cur is None else [cur[0], f + 1, cur[2] + steps[f]]
    elif cur is not None:
        runs.append(cur); cur = None
if cur: runs.append(cur)
assert runs, 'no camera turn found f1100-1593'
turn = max(runs, key=lambda r: r[2])
out['turn'] = dict(start=turn[0], end=turn[1], deg=round(turn[2], 1))
c1_open = next(f for f in range(turn[1] + 1, 1593) if cl.metrics(F[f], cl.FAR)['edge'] >= 15)
chk(turn[2] > 60, f'pre-line camera turn f{turn[0]}-{turn[1]} = {turn[2]:.1f} deg')

# C1 exit with the slide
slide0 = next(f for f in range(1593, 1831) if pos_step(f) > 1e-4)
slide1 = max(f for f in range(1593, 1831) if pos_step(f) > 1e-4) + 1
EXIT_THIN, EXIT_RETRACT = 16, 22
c1_exit0 = slide0; c1_leave = c1_exit0 + EXIT_THIN + EXIT_RETRACT
dash_in = [round(content(1640, 'c')), round(content(1700, 'c'))]   # arrows bunch as the CAMERA slides -> camera clock
dash_out = [round(content(1819)), round(content(1869))]
out['camera_slide'] = [slide0, slide1]
out['C1'] = dict(appear=c1_open, exit0=c1_exit0, leave=c1_leave, exit_thin=EXIT_THIN, exit_retract=EXIT_RETRACT)
out['DASH_IN'] = dash_in; out['DASH_OUT'] = dash_out
chk(c1_open + 30 < c1_exit0, f'C1 open f{c1_open} well before exit0 f{c1_exit0}')
chk(c1_leave < dash_out[0], f'C1 gone f{c1_leave} before dash fade f{dash_out[0]}')
edge_c1 = min(cl.metrics(F[f], cl.FAR)['edge'] for f in range(c1_open, c1_leave + 1))
chk(edge_c1 >= 15, f'C1 edge-on min {edge_c1:.1f} deg >= 15 over f{c1_open}-{c1_leave}')

# C2 content-equivalent
c2 = [round(content(1989)), round(content(2353))]
out['C2'] = dict(appear=c2[0], leave=c2[1], words=[word('', c2[0])['w'], word('', c2[1])['w']])
chk(c2[0] > B_ARRIVE and c2[1] > c2[0] + 100, f'C2 f{c2[0]}-{c2[1]}')
edge_c2 = min(cl.metrics(F[f], cl.FAR)['edge'] for f in range(c2[0], c2[1] + 1))
chk(edge_c2 >= 15, f'C2 edge-on min {edge_c2:.1f} deg >= 15')

# A08 fleet passage
# U5-apply fix (Dec 24 16:40): wires7.py START/END (66.32/80.24) are BUILD seconds, authored before the
# v1 (holds 821+6, 1439+4) and s4 (2842+10) retimes; 30t+1 ignored the 10 held frames before the fleet and
# put the window 10 f early (A08 measured visibility f2133-2548 vs derived 2122-2539). buildclock maps
# build seconds -> v6 frame through those holds.
import buildclock as bc                                      # noqa: E402
a08 = [round(inv(wd, bc.v6_of_build_t(66.32))), round(inv(wd, bc.v6_of_build_t(80.24)))]
still = max(float(np.abs(F[f + 1] - F[f]).max()) for f in range(a08[0], a08[1]))   # matrix diff: acos on 6-decimal dumps reads ~0.06 deg noise
out['A08'] = a08
chk(still < 1e-6, f'camera still over A08 f{a08[0]}-{a08[1]} (max step {still:.2e})')

# slide_src for J57b
ss = [round(content(1615, 'c')), round(content(1716, 'c'))]
out['slide_src'] = ss
chk(slide0 - 2 <= ss[0] and ss[1] <= slide1 + 2, f'slide_src f{ss[0]}-{ss[1]} inside camera slide f{slide0}-{slide1}')

# report-only shifts
out['report_only'] = {k: round(content(v), 1) for k, v in
                      dict(C3_appear=2972, C3_leave=3123, landed=3075, lookback_hold=2972, lookback_slide=2984).items()}
for k, v in out['report_only'].items():
    print(f'  info {k}: content now at f{v}')
out['result'] = 'PASS' if not fails else 'FAIL'
print('U5 WINDOWS', json.dumps({k: out[k] for k in ('B_ARRIVE', 'C1', 'C2', 'DASH_IN', 'DASH_OUT', 'A08', 'slide_src', 'turn', 'camera_slide')}))
if os.path.exists(a.out):
    print('note: overwriting', a.out)
json.dump(out, open(a.out, 'w'), indent=1)
print('RESULT', out['result'])
sys.exit(1 if fails else 0)
