#!/usr/bin/env python3
"""P001 PLN B021-025 v2.2 row #16 (F9): one shared camera through the B021 tilt (scene 128.0-129.733, local 125.867-127.6).
Root:     tracks.tilt-pose  -> hold 0.4 through the hand-off fade (to local 126.167), then one smoothstep ease of the TRAY's on-screen travel (arc from the measured tray homographies),
          sampled every frame (was ChatGPT's 2-frame linear fit: abrupt start at 2.7 poses/frame, irregular speed).
          tracks.tilt-room-x/-y -> same values per POSE as before (re-sampled through the new pose curve).
Fragment: every tilt-set / vessel `views` entry gains its 6th element H (still i -> still i+1 screen homography): tray-plane
          layers (tray, tray-shadow, size-rail, era, canoe, galleon) use H_i = M_{i+1} M_i^-1 from the direct pose0->pose i tray
          fits (W_two-tray.json), so the cumulative warp equals the measured tray warp exactly; table/room layers (workshop,
          dictionary, cover, guide) use the room's step fits (H_two-workshop.json). The blend then warps both neighbour stills
          to the same in-between geometry (registered, no mis-registered cross-dissolve), as B009's room pass.
          coordinate-tags/tag-galleon: follow {views: two-tray}; its own x/y creep/drift from local 125.2 removed (it rides the
          tray warp: identity at pose 0, the tray's homography after).
          motor-yacht (ceramic views node since 930405f, tray plane) gets the tray H too; its own and its shadow/pin keys inside
          the tilt window are re-timed through pose (same position per still as before).
"""
import json, sys, bisect, numpy as np
W = sys.argv[1]; JD = sys.argv[2]
RP = W + '/system/scenes/section-zero-b001-035.final.json'; FP = W + '/system/scenes/section-zero/b021-025.json'
r = json.load(open(RP)); f = json.load(open(FP))
T0, T1, FPS = 125.866667, 127.6, 30
def samp(k, t):
    if t <= k[0][0]: return k[0][1]
    for i in range(1, len(k)):
        if t <= k[i][0]:
            t0, v0 = k[i-1][0], k[i-1][1]; t1, v1 = k[i][0], k[i][1]; m = k[i][2] if len(k[i]) > 2 else 'smooth'
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            e = {'linear': u, 'hold': 1.0 if u >= 1 else 0.0}.get(m, u*u*(3-2*u)); return v0 + (v1 - v0) * e
    return k[-1][1]
old_pose = r['tracks']['tilt-pose']
assert old_pose[0] == [125.866667, 0.4] and old_pose[-1] == [127.6, 68.0, 'linear'] and len(old_pose) == 28
assert all(old_pose[i][1] < old_pose[i+1][1] for i in range(27))
def old_t_of_pose(p):
    if p <= 0.4: return T0
    for i in range(1, 28):
        if p <= old_pose[i][1]:
            a, b = old_pose[i-1], old_pose[i]; return a[0] + (p - a[1]) / (b[1] - a[1]) * (b[0] - a[0])
    return T1
# tray arc: mean travel of a grid on the tray at pose 0 through the direct mats
M = [np.array(m).reshape(3, 3) for m in json.load(open(JD + '/W_two-tray.json'))['mats']]
assert len(M) == 69
gx, gy = np.meshgrid(np.linspace(300, 1100, 9), np.linspace(80, 640, 7)); G = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)].T
def proj(m): q = m @ G; return (q[:2] / q[2]).T
P = [proj(m) for m in M]; step = [float(np.mean(np.linalg.norm(P[i+1] - P[i], axis=1))) for i in range(68)]
arc = np.concatenate([[0], np.cumsum(step)]); arc /= arc[-1]
def pose_of_arc(a):
    if a >= 1: return 68.0
    i = max(0, min(67, int(np.searchsorted(arc, a, side='right')) - 1)); return i + (a - arc[i]) / (arc[i+1] - arc[i])
# the camera holds at pose 0.4 while the 1D hand-off shell fades off (root teaching-handoff opacity 1->0, local
# 125.867-126.167), so that dissolve is between registered plates of one still camera; then one smoothstep ease.
TH = 126.166667
n = round((T1 - TH) * FPS); new_pose = [[T0, 0.4]]
for k in range(n + 1):
    t = TH + k / FPS if k < n else T1; u = (t - TH) / (T1 - TH); s = u*u*(3-2*u)
    new_pose.append([round(t, 6), round(0.4 + (pose_of_arc(s) - pose_of_arc(0)) * (68 - 0.4) / (68 - pose_of_arc(0)) if k else 0.4, 4), 'linear'])
r['tracks']['tilt-pose'] = new_pose
for nm in ('tilt-room-x', 'tilt-room-y'):
    old = r['tracks'][nm]; assert len(old) == 28 and abs(old[0][0] - T0) < 1e-6 and abs(old[-1][0] - T1) < 1e-6
    vals = np.array([samp(old, old_t_of_pose(p)) for t, p, *_ in new_pose])
    # ChatGPT's per-pose room offsets wobble by ~0.05 px; one cubic in pose carries them without back-steps
    ps = np.array([p for t, p, *_ in new_pose]); cf = np.polyfit(ps, vals, 3); sm = np.polyval(cf, ps)
    sm += (vals[0] - sm[0]) + (vals[-1] - vals[0] - (sm[-1] - sm[0])) * (ps - ps[0]) / (ps[-1] - ps[0]) - 0  # pin both ends
    print(nm, 'max |smoothed - per-pose| px', round(float(np.max(np.abs(sm - vals))), 2))
    r['tracks'][nm] = [[t, round(float(v), 4)] + ([old[0][2]] if i == 0 else ['linear']) for i, ((t, *_), v) in enumerate(zip(new_pose, sm))]
# H on views
HT = [M[i+1] @ np.linalg.inv(M[i]) for i in range(68)]; HT = [h / h[2, 2] for h in HT]
HR = [np.array(h).reshape(3, 3) for h in json.load(open(JD + '/H_two-workshop.json'))['H']]
rnd = lambda h: [round(float(x), 9) for x in h.ravel()]
groups = {'two-workshop': HR, 'two-dictionary': HR, 'two-cover': HR, 'two-guide': HR,
          'two-tray-shadow': HT, 'two-tray': HT, 'two-size-rail': HT, 'two-era': HT, 'two-canoe': HT, 'two-galleon': HT, 'motor-yacht': HT}
idx = {}
def walk(nd):
    idx[nd['id']] = nd
    for c in nd.get('children', []) or []: walk(c)
for v in f['nodes'].values():
    for s in v: walk(s)
for nid, Hs in groups.items():
    vs = idx[nid]['views']; assert len(vs) == 69 and all(len(v) == 5 for v in vs), nid
    assert idx[nid]['interpolate'] == 'blend' and idx[nid]['tracks']['pose'] == {'use': 'tilt-pose'}
    for i in range(68): vs[i].append(rnd(Hs[i]))
# tag rides the tray warp
tg = idx['tag-galleon']; assert 'follow' not in tg
tg['follow'] = {'views': 'two-tray'}
for ch in ('x', 'y'):
    k = tg['tracks'][ch]; keep = [p for p in k if p[0] <= 125.2 + 1e-6]; assert keep[-1][0] > 125.1
    tg['tracks'][ch] = keep
tg['why'] += ' It lies on the tray: through the tilt it rides the tray warp (follow two-tray), not its own keys.'
# yacht keys in the tilt window re-timed through pose
def remap(t):
    if t < T0 or t > T1: return t
    p = samp(old_pose, t); 
    if p <= 0: return T0
    # invert new pose
    for i in range(1, len(new_pose)):
        if p <= new_pose[i][1]:
            a, b = new_pose[i-1], new_pose[i]; return a[0] + (p - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) if b[1] > a[1] else b[0]
    return T1
for nid in ('motor-yacht', 'motor-yacht-shadow', 'motor-yacht-pin'):
    for ch, k in idx[nid]['tracks'].items():
        if not isinstance(k, list): continue
        nk = [[round(remap(p[0]), 6)] + p[1:] for p in k]
        nk2 = []
        for p in nk:
            if nk2 and p[0] <= nk2[-1][0] + 1e-6: p[0] = round(nk2[-1][0] + 1e-4, 6)
            nk2.append(p)
        idx[nid]['tracks'][ch] = nk2
open(RP, 'w').write(json.dumps(r, ensure_ascii=False, indent=1) + '\n')
open(FP, 'w').write(json.dumps(f, ensure_ascii=False, indent=1) + '\n')
def Mp(p):
    i = min(67, int(p)); a = p - i; m = (np.eye(3) + (HT[i] - np.eye(3)) * a) @ M[i]; return m / m[2, 2]
sp = [float(np.max(np.linalg.norm(proj(Mp(new_pose[i+1][1])) - proj(Mp(new_pose[i][1])), axis=1))) for i in range(len(new_pose) - 1)]
spo = [float(np.max(np.linalg.norm(proj(Mp(samp(old_pose, t + 1/30))) - proj(Mp(samp(old_pose, t))), axis=1))) for t in [T0 + k/30 for k in range(52)]]
print('tray arc mean px', round(float(sum(step)), 1))
print('NEW max tray-point px/frame', [round(x, 1) for x in sp])
print('OLD max tray-point px/frame', [round(x, 1) for x in spo])
spm = [float(np.mean(np.linalg.norm(proj(Mp(new_pose[i+1][1])) - proj(Mp(new_pose[i][1])), axis=1))) for i in range(len(new_pose) - 1)]
print('NEW mean px/frame', [round(x, 1) for x in spm])
c = [proj(Mp(p[1])).mean(0) for p in new_pose]; print('NEW centroid dx,dy per frame', [tuple(np.round(c[i+1]-c[i],1)) for i in range(18,32)])
sc=[np.linalg.norm(proj(Mp(p[1]))[0]-proj(Mp(p[1]))[8]) for p in new_pose]; print('top-row width per frame delta',[round(sc[i+1]-sc[i],1) for i in range(18,32)])
print('steps', [round(x,1) for x in step][30:50])
print('pose per frame', [round(new_pose[i+1][1]-new_pose[i][1],2) for i in range(25,40)], [round(new_pose[i][1],2) for i in range(25,40)])
