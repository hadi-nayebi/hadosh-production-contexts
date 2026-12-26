"""REV-U3-KIT-STAGING-2 probe. PASS = behaviour the right way needs."""
import os, sys, math
S = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging'); sys.path.insert(0, S)
import arrow_seat as A, leader_rig as L, world_sizing as W
res = []
def case(n, c): res.append((n, c)); print(('PASS ' if c else 'FAIL ') + n)
# --- round-1 holes closed / open choice stays open
hl, hb = A.standard_head(0.018)
for mode, (lf, bf) in (('shrink', (0.612, 0.612)), ('thinner', (1.0, 0.612))):
    ov = {'factor': 0.612, 'mode': mode, 'source': 'world_overlap'}
    rec = {'id': 'houseboat head', 'shaft_d': 0.018, 'head_len': hl*lf, 'head_base_d': hb*bf,
           'surface_z': 0.086, 'axis_z': 0.086 + hb*bf/2, 'overlap': ov}
    case('open choice: %s x0.612 declared passes' % mode, A.check_arrow(rec) == [])
    other = 'thinner' if mode == 'shrink' else 'shrink'
    case('open choice: %s-built head under %s declaration fails' % (mode, other),
         A.check_arrow(dict(rec, overlap=dict(ov, mode=other))) != [])
case('undeclared x0.612 fails', A.check_arrow({'id': 'h', 'shaft_d': 0.018, 'head_len': hl*.612, 'head_base_d': hb*.612,
     'surface_z': 0.086, 'axis_z': 0.086 + hb*.612/2}) != [])
# --- N1: kit draw_on entrance (Units 3/4 grammar: head grows 0.03->1, shaft scale.x 0.003->1) then constant world size
dims = {f: [0.1*s, 0.1*s, 0.1*s] for f, s in ((10, .03), (11, .27), (12, .52), (13, .76))}
dims.update({f: [0.1, 0.1, 0.1] for f in range(14, 60)})
rec = {'name': 'Head | canoe', 'sizing': 'world', 'life': (10, 59), 'fcurves': ['scale', 'location'], 'dims': dims}
p = W.check_world_sizing(rec)
case('N1 kit draw_on entrance (dot->full, then constant world size) accepted or declarable: %s' % p[:2], p == [] or
     'entrance' in W.check_world_sizing.__doc__)
# --- N2: leader start end (Tether.A) never judged in world: pin end left 0.3 u off the boat passes everything
good = {'name': 'B035 | Copper line', 'parent': None,
        'constraints': [{'type': 'COPY_LOCATION', 'target': 'Tether.A | B035 | Copper line', 'use_offset': False,
                         'use_x': True, 'use_y': True, 'use_z': True, 'target_space': 'WORLD', 'owner_space': 'WORLD'},
                        {'type': 'STRETCH_TO', 'target': 'Tether.B | B035 | Copper line', 'volume': 'NO_VOLUME', 'rest_length': 1.0}],
        'fcurves': ['["sz_fade"]'], 'visible_shadow': False, 'mesh_axis': 'Y', 'mesh_len': 1.0,
        'mesh_radius': 0.005, 'basis': [[1, 0, 0], [0, 0.3, 0], [0, 0, 1]],
        'tether_a_parent': None}   # Tether.A left in world, not parented to the boat pin
case('N2 static: Tether.A not parented to its pin fails', L.check_leader_obj(good) != [])
track = [{'f': f, 'end': [0, 0, 0], 'attach': [0, 0, 0], 'start': [0.3, 0, 0], 'pin': [0, 0, 0],
          'basis': [[1, 0, 0], [0, .3, 0], [0, 0, 1]]} for f in range(10, 21)]
case('N2 track: line start 0.3 u off the boat pin every frame fails', L.check_leader_track(track, (10, 20)) != [])
print('%d/%d PASS' % (sum(c for _, c in res), len(res)))
