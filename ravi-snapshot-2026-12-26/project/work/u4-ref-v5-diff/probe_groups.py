"""U4-REF-V5-DIFF: per-group measurements on the v3 and v5 evaluated dumps (read-only, memmap)."""
import json, math
import numpy as np
P = '/home/hatch/workspace/projects/section-zero-blender/'
D = {}
for lab, d in (('v3', 'unit4-build/dump'), ('v5', 'unit4-build/dump-v5')):
    h = json.load(open(P + d + '/%s.json' % lab)); k = h['keys']; F = h['shapes']['mw.f32'][0]
    D[lab] = dict(k={n: i for i, n in enumerate(k)}, ch={n: i for i, n in enumerate(h['channels'])},
                  mw=np.memmap(P + d + '/%s.mw.f32' % lab, np.float32, 'r', shape=(F, len(k), 12)),
                  col=np.memmap(P + d + '/%s.col.f32' % lab, np.float32, 'r', shape=(F, len(k), 4)),
                  c=np.memmap(P + d + '/%s.ch.f32' % lab, np.float32, 'r', shape=(F, len(h['channels']))))


def T(lab, n, f):
    m = D[lab]['mw'][f - 1, D[lab]['k'][n]]; return np.array([m[3], m[7], m[11]], float)


def S(lab, n, f):
    m = np.asarray(D[lab]['mw'][f - 1, D[lab]['k'][n]], float).reshape(3, 4)[:, :3]
    return np.linalg.norm(m, axis=0)


def C(lab, n, f):
    return np.asarray(D[lab]['col'][f - 1, D[lab]['k'][n]], float)


out = {}
# A. boats: azimuth/length of head tip about the Vector origin, v3 vs v5 vs spec (Unit 3 GEN values)
spec = {b['boat']: b for b in json.load(open(P + 'unit4-build/spec/boats_map.json'))['boats']}
boats = ['canoe', 'kayak', 'speedboat', 'houseboat', 'hovercraft', 'cutter']
rows = {}
for b in boats:
    r = {}
    for lab in ('v3', 'v5'):
        for f in (300, 1500):
            try:
                o = T(lab, 'Vector | %s' % b, f); hd = T(lab, 'Head | %s' % b, f); pin = T(lab, 'Map pin | %s' % b, f)
            except KeyError:
                continue
            v = pin[:2] - o[:2]
            r['%s_f%d' % (lab, f)] = dict(pin_az=round(math.degrees(math.atan2(v[1], v[0])), 3), pin_len=round(float(np.linalg.norm(v)), 4))
    r['spec'] = dict(angle_deg=round(spec[b]['angle_deg'], 3), length=round(spec[b]['length'], 4)) if b in spec else None
    rows[b] = r
out['boats_pin_about_vector_origin'] = rows
# B. grid fade family
gr = {}
for n in ('B037 | Parallel to size', 'Principal measure'):
    gr[n] = {lab: {f: dict(scale=np.round(S(lab, n, f), 3).tolist(), col=np.round(C(lab, n, f), 3).tolist())
                   for f in (480, 501, 520, 548, 560, 600, 617, 900, 1300, 1700, 1801, 1802)} for lab in ('v3', 'v5')}
out['grid'] = gr
glow = 'look|mat|Speed grid | Grid|nodes["Glow"].inputs[0].default_value|1'
out['grid_glow_ch1'] = {lab: {f: round(float(D[lab]['c'][f - 1, D[lab]['ch'][glow]]), 4)
                              for f in (130, 140, 150, 161, 170, 190, 200, 300, 470, 498, 520, 540, 548, 600, 1000)} for lab in ('v3', 'v5')}
# C. photo
ph = {}
for lab in ('v3', 'v5'):
    ph[lab] = {f: dict(t=np.round(T(lab, 'Photo | Full frame', f), 3).tolist(), scale=np.round(S(lab, 'Photo | Full frame', f), 3).tolist(),
                       cam_dist=round(float(np.linalg.norm(T(lab, 'Photo | Full frame', f) - T(lab, 'Camera | Wide → Tray', f))), 3))
               for f in (1, 697, 708, 719, 749, 791, 792, 1000, 1962)}
out['photo'] = ph
# D. speedboat word steps
ws = {}
for lab in ('v3', 'v5'):
    t = np.array([T(lab, 'Word | speedboat', f) for f in range(1, 600)])
    st = np.linalg.norm(np.diff(t, axis=0), axis=1)
    ws[lab] = dict(steps_f2_45=np.round(st[:44], 4).tolist(), max_step_f2_60=round(float(st[:59].max()), 4),
                   max_step_f2_599=round(float(st.max()), 4), argmax=int(st.argmax()) + 2,
                   pos_f224=np.round(t[223], 3).tolist(), pos_f400=np.round(t[399], 3).tolist())
out['word_speedboat'] = ws
# E. cutter / patrol
pc = {}
for lab in ('v3', 'v5'):
    pc[lab] = {f: dict(fleet_cutter=np.round(T(lab, 'Fleet | Cutter', f), 3).tolist(), function=np.round(T(lab, 'Function | Patrol', f), 3).tolist(),
                       conn_scale=np.round(S(lab, 'Connection | Patrol', f), 3).tolist(),
                       cutter_pin=np.round(T(lab, 'Map pin | cutter', f), 3).tolist(), cutter_head=np.round(T(lab, 'Head | cutter', f), 3).tolist())
               for f in (1, 985, 1021, 1040, 1281, 1301, 1500)}
out['cutter_patrol'] = pc
json.dump(out, open(P + 'work/u4-ref-v5-diff/probe-groups.json', 'w'), indent=1)
print(json.dumps(out['boats_pin_about_vector_origin'], indent=0))
print('PROBE OK')
