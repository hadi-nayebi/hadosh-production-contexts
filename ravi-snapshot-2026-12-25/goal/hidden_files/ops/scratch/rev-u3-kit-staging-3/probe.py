"""REV-U3-KIT-STAGING-3 probe: what a declared overlap span lets through (kit grammar: stable_overlap_factors
holds ONE factor constant across the episode, smoothstep ramps <=6%/frame, factor = arrow_seat declared overlap)."""
import os, sys, math
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging'))
import world_sizing as W
res = []
def case(n, c): res.append((n, c)); print(('PASS ' if c else 'FAIL ') + n)
def rec(dims, spans): return {'name': 'Head | houseboat', 'sizing': 'world', 'life': (10, 99), 'fcurves': ['scale'], 'dims': dims, 'size_spans': spans}
full = 0.1
ov = [{'kind': 'overlap', 'first': 30, 'last': 79, 'world_overlap': True}]
# kit-grammar episode: ramp 30-49 to 0.612, hold 50-59... simple: ramp down 20f, hold, ramp up 20f
def kit_k(f):
    if f < 30 or f > 79: return 1.0
    if f < 50: t = (f - 30) / 20; s = t * t * (3 - 2 * t); return 1 - (1 - .612) * s
    if f <= 59: return .612
    t = (f - 59) / 20; s = t * t * (3 - 2 * t); return .612 + (1 - .612) * s
good = {f: [full * kit_k(f)] * 3 for f in range(10, 100)}
case('kit-grammar overlap episode passes (control)', W.check_world_sizing(rec(good, ov)) == [])
# known-bad 1: v6 class -- size tracks the camera dolly inside the span (breathing 0.6..1.0 every frame)
bad1 = {f: [full * (kit_k(f) if not 30 <= f <= 79 else 0.8 + 0.2 * math.sin(f / 3))] * 3 for f in range(10, 100)}
r1 = W.check_world_sizing(rec(bad1, ov)); case('camera-tracking size inside declared overlap span fails: %s' % r1[:1], r1 != [])
# known-bad 2: one-frame pop (1.0 -> 0.612 in one frame, no ramp)
bad2 = {f: [full * (0.612 if 30 <= f <= 79 else 1.0)] * 3 for f in range(10, 100)}
r2 = W.check_world_sizing(rec(bad2, ov)); case('pop to 0.612 with no ramp fails: %s' % r2[:1], r2 != [])
# known-bad 3: held factor 0.3 while arrow_seat declares 0.612
bad3 = {f: [full * (1 - (1 - kit_k(f)) / (1 - .612) * .7)] * 3 for f in range(10, 100)}
r3 = W.check_world_sizing(rec(bad3, ov)); case('hold at 0.3 vs declared 0.612 fails: %s' % r3[:1], r3 != [])
# known-bad 4: overlap span declared over whole settled life except 1 frame, size free
ov4 = [{'kind': 'overlap', 'first': 11, 'last': 99, 'world_overlap': True}]
bad4 = {f: [full * (1.0 if f == 10 else 0.7 + 0.3 * abs(math.sin(f / 5)))] * 3 for f in range(10, 100)}
r4 = W.check_world_sizing(rec(bad4, ov4)); case('near-whole-life overlap span with free size fails: %s' % r4[:1], r4 != [])
print('%d/%d PASS' % (sum(c for _, c in res), len(res)))
