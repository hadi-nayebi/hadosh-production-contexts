"""Unit 5 build clock <-> v6 picture frames (U5-apply fix, Dec 24, 2026 16:35).

The Unit 5 scripts author times in BUILD seconds (build frame b = 30 t + 1; direction.py, memory.py,
wires7.py, motion-plan.json). The v6 picture is not the raw build: two retimes inserted held frames
(kit/retime_scene.py order_from_pauses, hold = copies of the frame):
  v1-RETIMED  pauses [[821, 6], [1439, 4]]   3075 -> 3085 frames  (Direction-05-Ravi-v1-RETIMED.retime.json)
  s4          pauses [[2842, 10]]            3085 -> 3095 frames  (s4.retime.json; v6 = 3095 frames)
So after build f821 the v6 picture runs 6 frames later, after f1439 10 frames, after v1 f2842 20 frames.
t = (w - 1) / 30 (the old u5_world / derive_u5_windows rule) ignored this: authored events were placed
up to 20 frames early (measured: the fleet is visible at v7 f2133-2548, 10-11 frames after the 30t+1 rule).
"""
import math

def _order(n, pauses):
    hold = {}
    for p, d in pauses:
        assert d > 0
        hold[p] = hold.get(p, 0) + d
    o = []
    for f in range(1, n + 1):
        o.append(f); o += [f] * hold.get(f, 0)
    return o

_V1 = _order(3075, [[821, 6], [1439, 4]])      # v1 frame (1-based index) -> build frame
_V6 = _order(3085, [[2842, 10]])               # v6 frame -> v1 frame
assert len(_V1) == 3085 and len(_V6) == 3095
BUILD_OF_V6 = [None] + [_V1[v1 - 1] for v1 in _V6]   # 1-based: BUILD_OF_V6[w] = build frame shown at v6 frame w
N6 = 3095

def build_frame(w):
    """Fractional v6 frame -> fractional build frame (holds are flat)."""
    w = max(1.0, min(float(N6), float(w)))
    a = int(math.floor(w)); b = min(a + 1, N6); x = w - a
    return BUILD_OF_V6[a] + (BUILD_OF_V6[b] - BUILD_OF_V6[a]) * x

def build_t(w):
    return (build_frame(w) - 1) / 30.0

def v6_of_build_t(t):
    """Build seconds -> fractional v6 frame where that build moment is first shown (start of any hold)."""
    b = 30.0 * t + 1
    for w in range(1, N6 + 1):
        if BUILD_OF_V6[w] >= b - 1e-9:
            if w == 1: return 1.0
            p = BUILD_OF_V6[w - 1]; q = BUILD_OF_V6[w]
            return (w - 1) + (b - p) / (q - p) if q > p else float(w)
    return float(N6)

if __name__ == '__main__':
    for t in (27.0, 28.0, 33.0, 47.0, 48.5, 56.27, 66.32, 80.24, 95.0):
        print(t, round(v6_of_build_t(t), 2), round(30 * t + 1, 2))
    for w in range(1, N6 + 1):
        assert abs(v6_of_build_t(build_t(w)) - w) < 1e-6 or BUILD_OF_V6[w] == BUILD_OF_V6[w - 1]
    print('buildclock self-check OK')
