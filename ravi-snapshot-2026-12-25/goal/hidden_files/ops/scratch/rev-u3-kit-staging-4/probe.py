"""REV-U3-KIT-STAGING-4 probe: round-3 shapes (via probe_rev4) + new shapes."""
import os, sys, math
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging'))
import world_sizing as W, arrow_seat as A
res = []
def case(n, c, r=None): res.append((n, c)); print(('PASS ' if c else 'HOLE ') + n + ('' if r is None else '  -> %s' % (r[:1],)))
full = 0.1
OV = {'factor': 0.612, 'mode': 'shrink', 'source': 'world_overlap'}
def rec(dims, spans, ov=OV, life=(10, 99)):
    return {'name': 'Head | houseboat', 'sizing': 'world', 'life': life, 'fcurves': ['scale'], 'dims': dims,
            'size_spans': spans, 'overlap': ov, 'scale_keys': {f: [v[i] / full for i in range(3)] for f, v in dims.items()}}
def sm(t): return t * t * (3 - 2 * t)
def kit_k(f, a=30, b=79, c=.612, rp=20):
    if f < a or f > b: return 1.0
    if f < a + rp: return 1 - (1 - c) * sm((f - a) / rp)
    if f <= b - rp: return c
    return c + (1 - c) * sm((f - (b - rp)) / rp)
ov = [{'kind': 'overlap', 'first': 30, 'last': 79, 'world_overlap': True}]
good = {f: [full * kit_k(f)] * 3 for f in range(10, 100)}
r = W.check_world_sizing(rec(good, ov)); case('control: kit-grammar episode passes', r == [], r)
# A. double shrink across modules: arrow_seat says rest head = standard x 0.612 (static, kit separate_tray_heads
#    Units 3/4); world_sizing then licenses a further episode to 0.612 of that settled size -> 0.375 of standard.
std_hl, std_hb = A.standard_head(0.014)
seat = {'id': 'houseboat', 'shaft_d': 0.014, 'head_len': std_hl * .612, 'head_base_d': std_hb * .612,
        'surface_z': 0.086, 'axis_z': 0.086 + std_hb * .612 / 2, 'overlap': OV}
ra = A.check_arrow(seat)
settled = std_hb * .612
dd = {f: [settled * kit_k(f)] * 3 for f in range(10, 100)}
rw = W.check_world_sizing(dict(rec(dd, ov), scale_keys={f: [kit_k(f)] * 3 for f in dd}))
case('A: same declared factor applied twice (static rest x0.612 + episode x0.612 = x0.375) refused by the pair',
     not (ra == [] and rw == []), (ra + rw) or ['both pass: min head %.3f of standard' % (.612 * .612)])
# B. entrance length unbounded: grow-from-dot over 80 frames tracking a camera dolly
ent = [{'kind': 'entrance', 'first': 10, 'last': 89}]
dB = {f: [full * (0.03 + 0.97 * ((f - 10) / 79) ** 2 if f <= 89 else 1.0)] * 3 for f in range(10, 100)}
rB = W.check_world_sizing(dict(rec(dB, ent, ov=None), overlap=None)); case('B: 80-frame camera-paced entrance refused (kit draw_on 6 f / standards ~16 f)', rB != [], rB)
# C. exit length unbounded: slow shrink over last 60 frames (camera receding)
ex = [{'kind': 'exit', 'first': 40, 'last': 99}]
dC = {f: [full * (1.0 if f < 40 else 1.0 - 0.5 * (f - 39) / 60)] * 3 for f in range(10, 100)}
rC = W.check_world_sizing(dict(rec(dC, ex, ov=None), overlap=None)); case('C: 60-frame half-size camera-paced exit refused', rC != [], rC)
# D. thinner keeping a BASE axis at settled (cone squashed elliptic + shortened) instead of length
OT = dict(OV, mode='thinner')
dD = {f: [full, full * kit_k(f), full * kit_k(f)] for f in range(10, 100)}   # x kept; if length is z this is wrong
rD = W.check_world_sizing(rec(dD, ov, ov=OT)); case('D: thinner keeps x while the head length axis is z (no axis evidence)', rD != [], rD)
print('%d/%d' % (sum(c for _, c in res), len(res)))
