#!/usr/bin/env python3
"""P122 (J0180): B022 galleon loop big enough to see on a phone (Hadi 03:41 "make that more obvious"; J0173 phone check:
J0119 loop was 44x22 px @720p in 1.0 s ~ 14x7 phone px, and the ring sat on the rest spot so the boat swung out of it).
Usage: patch_p122.py <live b021-025.json> <out>
All node times = film - 2.133333 (root film clock, CND-4). x/y are ABSOLUTE box top-left positions.
- galleon: one easeInOutSine orbit, 1.72 s (film 134.42-136.14), 100x40 px @720p (RX 50 / RY 20; ~32x13 phone px),
  entirely LEFT of its rest x so the hull never nears "Size"; leftmost (far) point 20 ms before "LAR-ger" (film 135.30).
- ring: concentric with the orbit (centre = rest base point 988.5,489 minus RX), radii 112x46, drawn clockwise from its
  rightmost point in step with the boat (draw = arc-length fraction at the boat's angle), so the boat travels round
  INSIDE it; right edge 1050.5 (+4.5 stroke) = 18.7 px clear of "Size" (1073.75). Same colours as J0119 (>=4.5:1).
- size trace to the galleon moves 0.22 s earlier (starts on "we", lands on "place") so it finishes before the orbit.
- ring holds 0.12 s, fades 0.30 s, ends node 134.45 < size column 134.5003: one event at a time.
"""
import json, math, sys

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
CLK = 2.133333
LAR_FILM = 135.30                       # "LAR-ger" vowel onset (waveform, J0104/J0119)
FAR = round(LAR_FILM - 0.02 - CLK, 6)   # 133.146667 node
HALF = 0.86
T0, T1 = round(FAR - HALF, 6), round(FAR + HALF, 6)   # 132.286667 .. 134.006667 node
RX, RY = 50.0, 20.0
X0, Y0 = 912.98, 319.98                 # rest box top-left
BX, BY = 988.5, 489.0                   # rest base point (size-column pin)
CX, CY = BX - RX, BY                    # orbit / ring centre
ERX, ERY = 112.0, 46.0
FR = 1 / 30


def find(n, nid, path=()):
    if isinstance(n, dict):
        if n.get('id') == nid and 'type' in n:
            return n, path
        for v in n.values():
            r = find(v, nid, path + (n,))
            if r: return r
    elif isinstance(n, list):
        for v in n:
            r = find(v, nid, path)
            if r: return r
    return None


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * u)


# 1. galleon orbit: replace J0119's 1.0 s loop (node 132.646667-133.646667)
g, _ = find(d['nodes'], 'galleon')
n = int(round((T1 - T0) / FR))
kx, ky, ths = [], [], []
for i in range(n + 1):
    t = round(T0 + (T1 - T0) * i / n, 6)
    th = 2 * math.pi * ease(i / n)
    ths.append((t, th))
    kx.append([t, round(X0 - RX * (1 - math.cos(th)), 3), 'linear'])
    ky.append([t, round(Y0 + RY * math.sin(th), 3), 'linear'])
for k, new in (('x', kx), ('y', ky)):
    tr = g['tracks'][k]
    old = [p for p in tr if isinstance(p[0], (int, float)) and 132.2 <= p[0] <= 134.1]
    assert len(old) == 31 and abs(old[0][0] - 132.646667) < 1e-4 and abs(old[-1][0] - 133.646667) < 1e-4, (k, len(old))
    head = [p for p in tr if p[0] < 132.2]
    tail = [p for p in tr if p[0] > 134.1]
    assert head[-1][0] < T0 and tail[0][0] > T1
    g['tracks'][k] = head + new + tail
g['why'] = ("the galleon circles its place once on the tray over \"among the larger boats\" (B022, Hadi 03:41: bring the "
            "circle back, more obvious; P122: 100x40 px orbit in 1.72 s so it reads on a phone, far point 20 ms before "
            "\"LAR-ger\"), then keeps its size coordinate but rises into the longer-history half (B022-B023)")

# 2. ring: concentric with the orbit, drawn with the boat
ring, _ = find(d['nodes'], 'galleon-circle')
assert ring['time'] == [132.646667, 134.346667], ring['time']
ring['path']['d'] = (f"M {CX+ERX:.2f} {CY:.2f} a {ERX:.2f} {ERY:.2f} 0 1 1 {-2*ERX:.2f} 0 "
                     f"a {ERX:.2f} {ERY:.2f} 0 1 1 {2*ERX:.2f} 0")
# arc-length fraction of the ring at angle th (clockwise on screen from the rightmost point, y down)
M = 4000
cum = [0.0]
for j in range(1, M + 1):
    a0, a1 = 2 * math.pi * (j - 1) / M, 2 * math.pi * j / M
    cum.append(cum[-1] + math.hypot(ERX * (math.cos(a1) - math.cos(a0)), ERY * (math.sin(a1) - math.sin(a0))))
L = cum[-1]
def frac(th):
    j = min(M, max(0, int(round(th / (2 * math.pi) * M))))
    return cum[j] / L
draw = [[t, round(frac(th), 5)] + ([] if i == 0 else ['linear']) for i, (t, th) in enumerate(ths)]
draw[-1][1] = 1
HOLD, FADE = 0.12, 0.30
ring['time'] = [T0, round(T1 + HOLD + FADE + 0.02, 6)]
ring['tracks'] = {
    'draw': draw,
    'opacity': [[T0, 1.0], [round(T1 + HOLD, 6), 1.0], [round(T1 + HOLD + FADE, 6), 0.0, 'smooth']]}
ring['why'] = ("the galleon's place among the larger boats is circled as it orbits inside the ring (B022, Hadi 03:41; P122 "
               "ring concentric with the 100x40 orbit, drawn in step with the boat); amber like the other highlights, dark "
               "edge for contrast on the tray; it clears before the size column answers \"where could we move it\"")
col, _ = find(d['nodes'], 'size-column-ring')
assert ring['time'][1] < col['time'][0], (ring['time'], col['time'])

# 3. size trace: start on "we" (film 133.92), land on "place", finished before the orbit
sa, _ = find(d['nodes'], 'size-axis-galleon')
assert sa['tracks']['draw'] == [[131.956667, 0], [132.556667, 1, 'smooth']], sa['tracks']['draw']
D0, D1 = 131.736667, 132.186667          # film 133.87-134.32, 0.45 s; lands 0.10 s before the orbit
assert D1 <= T0 - 0.08
sa['time'][0] = round(D0 - 0.017, 6)
sa['tracks']['draw'] = [[D0, 0], [D1, 1, 'smooth']]
sa['why'] = sa.get('why', '') + ' P122: draws from "we" to "place" (0.45 s), landing before the bigger orbit starts.'

# 4. beat note
for b in d['beats']:
    if b['id'] == 'B022':
        for L_ in b['visual']['layers']:
            if 'galleon-circle' in json.dumps(L_):
                L_['why'] = ("the galleon circles its place among the larger boats inside an amber ring drawn with it "
                             "(Hadi 03:41; P122 100x40 px orbit, 1.72 s, readable on a phone)")
json.dump(d, open(out, 'w'), indent=1, ensure_ascii=False)
print('T0', T0, 'FAR', FAR, 'T1', T1, 'film', round(T0 + CLK, 3), round(T1 + CLK, 3), 'ring end', ring['time'][1])
