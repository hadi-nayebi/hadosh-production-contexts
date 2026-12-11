#!/usr/bin/env python3
"""J0027 (EXE-D, 8bf5a96a): P001 B021-025 plan v2.2 rows #20 (Longer history part) and #21.
Run from the worktree root. Asserts old values first. Writes only the two fragment files.
  #21 b026-030: kayak-set / canoe-set rest 26 px lower (rise distance scaled by progress, same keys/ease),
       arrows re-aimed at the moved pins (angle + length), pulse rings + pair ellipse moved with the boats.
  #20 b031-035: wordmap-label-longer-history takes the new 425.5x87.75 box, starts at the plane box
       [241.5, 246] and glides straight up to y 201 (visible plaque 250-661 x 207-283).
Optional --mr-option-a also applies the PLAN proposal for More recent designs (NOT part of the commit
unless PLAN approves): new box, start at [402, 552], glide + scale 1 -> 0.75 (cap 27 px) to rest.
"""
import json, math, sys, re

MR_A = '--mr-option-a' in sys.argv
DY = 26.0  # canoe hull top 310 -> 336 = Longer history plaque bottom 328 + 8
ORIGIN = (687.95, 489.2)

def load(p):
    return json.load(open(p))

def save(p, d):
    with open(p, 'w') as f:
        json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')

def find(n, i):
    if isinstance(n, dict):
        if n.get('id') == i: return n
        for v in n.values():
            r = find(v, i)
            if r is not None: return r
    elif isinstance(n, list):
        for x in n:
            r = find(x, i)
            if r is not None: return r

def interp(track, t):
    if t <= track[0][0]: return track[0][1]
    for a, b in zip(track, track[1:]):
        if a[0] <= t <= b[0]:
            if b[0] == a[0]: return b[1]
            return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0])
    return track[-1][1]

def shift_d(d, dy):
    # absolute "M x y" path with relative arcs: only the M y moves
    m = re.match(r'M ([\d.\-]+) ([\d.\-]+)(.*)', d)
    return 'M %s %.2f%s' % (m.group(1), float(m.group(2)) + dy, m.group(3))

# ---------------- #21 ----------------
P26 = 'system/scenes/section-zero/b026-030.json'
f26 = load(P26)
pins_old = {}
for st, hull in (('kayak-set', 'kayak'), ('canoe-set', 'canoe')):
    s = find(f26['nodes'], st)
    h = find(s, hull)
    hy = h['tracks']['y']
    y0, y1 = hy[0][1], hy[-1][1]
    assert {'kayak': (414.91, 295.94), 'canoe': (422.46, 308.38)}[hull] == (y0, y1), (hull, y0, y1)
    for c in s['children']:
        yt = c['tracks']['y']
        for k in yt:
            p = (y0 - interp(hy, k[0])) / (y0 - y1)
            k[1] = round(k[1] + DY * p, 4)
        c['why'] = (c.get('why', '') + ' J0027 (P001 #21): rest 26 px lower (rise scaled by progress, same keys and ease) so the hull clears the enlarged Longer history plaque (bottom y 328) by 8 px; still in the long-history half.').strip()
# pins at rest (old): kayak pin centre = pin x/y + (45.0, 30.8); canoe = + (-45.0, 39.8)
kp = find(f26['nodes'], 'kayak-pin'); cp = find(f26['nodes'], 'canoe-pin')
pin = {'kayak': (kp['tracks']['x'][-1][1] + 45.0, kp['tracks']['y'][-1][1] + 30.8),
       'canoe': (cp['tracks']['x'][-1][1] - 45.0, cp['tracks']['y'][-1][1] + 39.8)}
pin_before = {k: (v[0], v[1] - DY) for k, v in pin.items()}
for b, ang_old, len_old in (('kayak', -157.7, 293.0), ('canoe', -153.05, 233.0)):
    g = find(f26['nodes'], 'arrow-' + b)
    assert g['tracks']['angle'] == ang_old
    ox, oy = ORIGIN
    d_old = math.hypot(pin_before[b][0] - ox, pin_before[b][1] - oy)
    nx, ny = pin[b]
    ang = math.degrees(math.atan2(ny - oy, nx - ox)); d_new = math.hypot(nx - ox, ny - oy)
    L = round(len_old - (d_old - d_new), 2)  # same gap between arrow tip and pin as before
    g['tracks']['angle'] = round(ang, 2)
    g['why'] = (g.get('why', '') + ' J0027 (P001 #21): re-aimed at the moved pin (angle %.2f -> %.2f, shaft %.0f -> %.2f, same tip-to-pin gap).' % (ang_old, ang, len_old, L)).strip()
    for part in ('shaft', 'stripe'):
        n = find(g, 'arrow-%s-%s' % (b, part))
        assert n['box'][2] == len_old
        n['box'][2] = L
        n['path']['d'] = n['path']['d'].replace('L %.2f 10' % len_old, 'L %.2f 10' % L)
        assert ('L %.2f 10' % L) in n['path']['d']
    hd = find(g, 'arrow-%s-head' % b)
    fac = L / len_old
    for k in hd['tracks']['x']:
        if k[1] > 0: k[1] = round(k[1] * fac, 4)
    print(b, 'angle', ang_old, '->', round(ang, 2), 'len', len_old, '->', L, 'pin', pin_before[b], '->', pin[b])
for i in ('pulse-kayak', 'pulse-canoe', 'pair-ellipse'):
    n = find(f26['nodes'], i)
    n['path']['d'] = shift_d(n['path']['d'], DY)
    n['why'] = (n.get('why', '') + ' J0027 (P001 #21): moved 26 px down with the kayak/canoe.').strip()
save(P26, f26)

# ---------------- #20 ----------------
P31 = 'system/scenes/section-zero/b031-035.json'
f31 = load(P31)
lh = find(f31['nodes'], 'wordmap-label-longer-history')
assert lh['box'] == [282, 250, 254, 76]
lh['box'] = [241.5, 201.0, 425.5, 87.75]
lh['tracks'] = {'opacity': 1, 'x': 241.5, 'y': [[193.733333, 246.0], [194.633333, 201.0, 'smooth']]}
lh['why'] = ('The "Longer history" name on the word map. J0027 (P001 #20): uses the J0013 plaque box (425.5x87.75, '
             'same as the plane label), starts exactly at the plane box [241.5, 246] on the hand-off frame '
             '(no jump, no squash) and glides straight up 45 px in one eased move to its word-map place: visible plaque '
             '250-661 x 207-283, 8 px above the longship chip and 28 px above coracle. Takes over at full strength '
             '(no cross-fade; Hadi 2026-12-10 21:31). A copy, so the plane node stays unchanged before 193.742 s.')
if MR_A:
    mr = find(f31['nodes'], 'wordmap-label-more-recent')
    assert mr['box'] == [278, 536, 333, 77]
    S = 0.75
    # rest: visible plaque (8.5..561.75, 6..82) * 0.75 -> 415 x 57; top-left visible at (262, 579)
    x_rest = 262 - 8.5 * S; y_rest = 579 - 6 * S
    mr['box'] = [402.0, 552.0, 567.25, 87.75]
    mr['origin'] = [0, 0]
    mr['tracks'] = {'opacity': 1,
                    'x': [[193.733333, 402.0], [194.633333, round(x_rest, 2), 'smooth']],
                    'y': [[193.733333, 552.0], [194.633333, round(y_rest, 2), 'smooth']],
                    'scale': [[193.733333, 1.0], [194.633333, S, 'smooth']]}
    mr['why'] = 'PLAN option A proposal (J0027), not approved.'
save(P31, f31)
print('done; MR option A applied' if MR_A else 'done (MR untouched)')
