#!/usr/bin/env python3
"""P091 (J0104): B022 galleon circle back (Hadi 03:41 EST 2026-12-11).
Usage: patch.py <b021-025.json in>  <out>
- galleon: one eased loop on the tray, 134.78-135.78 s, its far point on "LAR-ger" (onset 135.30, far point 135.28)
- new path node plane-marks/galleon-circle: thick amber ring drawn around the galleon in sync with the loop, holds, fades
- size column unchanged (already on "move"); all node times = film - 2.1333 (root film clock)
Every number below is a decision; nothing else in the fragment changes."""
import json, math, sys

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))

VOICE0 = 131.48                    # voice-022 clip start (fragment)
LAR = VOICE0 + 3.82                # "LAR-ger" vowel onset from waveform (3.82 s into the line) = 135.30
CLK = 2.133333                     # root "film" clock: node time = film - 2.1333 after 33.466 s (J0119; J0104 put film times on node tracks)
FAR = LAR - 0.02 - CLK                   # loop far point 20 ms before the stressed onset (pulse rule)
T0, T1 = FAR - 0.50, FAR + 0.50    # one loop, 1.0 s, over "among the larger boats"
RX, RY = 22.0, 11.0                  # loop size on the tilted tray (px at 720p); v19 nudge was ~13 px
X0, Y0 = 912.98, 319.98            # galleon rest position (box top-left track)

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

def ease(u):  # easeInOutSine
    return 0.5 - 0.5 * math.cos(math.pi * u)

# 1. galleon loop (swings LEFT and toward the viewer, so the hull never reaches the Size label on its right) ---------------------------------------------------------
g, _ = find(d['nodes'], 'galleon')
fr = 1 / 30
keys_x, keys_y = [], []
n = int(round((T1 - T0) / fr))
for i in range(n + 1):
    t = round(T0 + i * fr, 6)
    th = 2 * math.pi * ease(i / n)
    # J0119 fix (REVIEW J0133 D1): the loop stays entirely LEFT of the rest position, so the hull never reaches "Size";
    # leftmost point (theta = pi) = far point, 20 ms before "LAR-ger"
    keys_x.append([t, round(X0 - RX * (1 - math.cos(th)), 3), 'linear'])
    keys_y.append([t, round(Y0 + RY * math.sin(th), 3), 'linear'])
for k, new in (('x', keys_x), ('y', keys_y)):
    tr = g['tracks'][k]
    assert not any(isinstance(p[0], (int, float)) and T0 - 0.01 <= p[0] <= T1 + 0.01 for p in tr), 'keys already in window'
    head = [p for p in tr if p[0] < T0]
    tail = [p for p in tr if p[0] > T1]
    g['tracks'][k] = head + new + tail
g['why'] = ("the galleon circles once on the tray over \"among the larger boats\" (B022, Hadi 03:41: bring the circle back, "
            "more obvious; far point 20 ms before \"LAR-ger\"), then keeps its size coordinate but rises into the "
            "longer-history half (B022-B023): its x stays on the size column while the plane carries it up")

# 2. amber ring around the galleon ---------------------------------------
ring_parent = find(d['nodes'], 'size-column-ring')[1][-1]   # the plane-marks group
CX, CY, ERX, ERY = 980.0, 490.0, 76.0, 27.0   # J0119: centred nearer the pin (988), right edge ~13 px clear of "Size"
# start at the front of the ellipse, go round counter-clockwise on screen (same sense as the loop: left first, away from the Size label)
dpath = (f"M {CX:.2f} {CY+ERY:.2f} a {ERX:.2f} {ERY:.2f} 0 1 0 0 {-2*ERY:.2f} "
         f"a {ERX:.2f} {ERY:.2f} 0 1 0 0 {2*ERY:.2f}")
ring = {
    "id": "galleon-circle",
    "type": "path",
    "time": [round(T0, 6), round(T1 + 0.70, 6)],
    "path": {"d": dpath, "strokes": [
        {"color": "rgb(40,16,4)", "width": 9, "cap": "round"},      # thin dark outline under the amber (amber = the project arrow amber #803a18, 4.6:1 on the tray)
        {"color": "rgb(100,42,14)", "width": 6, "cap": "round"}]},   # J0119: darker amber, measured >=4.5:1 on the graded tray (project amber rendered 3.7:1)
    "tracks": {
        "draw": [[round(T0, 6), 0], [round(T1, 6), 1, "smooth"]],
        "opacity": [[round(T0, 6), 1.0], [round(T1 + 0.30, 6), 1.0], [round(T1 + 0.65, 6), 0.0, "smooth"]]},
    "why": ("the galleon's place among the larger boats is circled as it loops (B022, Hadi 03:41); amber like the other "
            "highlights, dark edge for contrast on the tray; it clears before the size column answers \"where could we move it\"")
}
kids = ring_parent['children']
idx = next(i for i, c in enumerate(kids) if c.get('id') == 'size-column-ring')
kids.insert(idx, ring)

# 3. size column: unchanged - it already draws at node 134.50 = film 136.63, just before "move" (film 136.78)

# 3b. the galleon's size trace moves onto "we had a PLACE for it" so it lands before the circle starts
#     (J0119: at 132.817-133.417 it drew to the galleon during the loop = two events at once)
PLACE = VOICE0 + 2.76 - CLK        # "place" word start (ASR) in node time = 132.107
sa, _ = find(d['nodes'], 'size-axis-galleon')
assert sa['tracks']['draw'] == [[132.817, 0], [133.417, 1, 'smooth']], sa['tracks']['draw']
D0, D1 = round(PLACE - 0.15, 6), round(PLACE + 0.45, 6)   # 0.6 s draw as before, lands 0.10 s before the loop starts
assert D1 <= T0 - 0.08
sa['time'][0] = round(D0 - 0.017, 6)
sa['tracks']['draw'] = [[D0, 0], [D1, 1, 'smooth']]
sa['why'] = sa.get('why', '') + ' Draws on "we had a place for it" (P091/J0119), landing before the galleon circle on "among the larger boats".'

# 4. beat notes -------------------------------------------------------------
for b in d['beats']:
    if b['id'] == 'B022':
        b['visual']['layers'].append({"layer": "two-numbers", "why": "the galleon circles its place among the larger boats, an amber ring drawn with it (Hadi 03:41)",
                                       "props": ["galleon", "plane-marks/galleon-circle"]})
json.dump(d, open(out, 'w'), indent=1, ensure_ascii=False)
print('T0', round(T0, 3), 'FAR', round(FAR, 3), 'T1', round(T1, 3))
