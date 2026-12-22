# Authoring aid (not part of the film): computes geometry for the round-3 JSON and writes units/world.json and units/a1.json.
# The JSON it writes is the decision layer; this script only does the arithmetic (camera framings, label anchors).
import json, math, sys
sys.path.insert(0, '/home/claude/q4/wt/scratch')
W, H, FOV = 1920, 1080, 40.0
Fpx = (H/2)/math.tan(math.radians(FOV/2))

_C = json.load(open('/home/claude/q4/wt/cues.json'))
def cue_t(line, word, n=1, end=False):
    import re
    L = next(l for l in _C['lines'] if l['id'] == line); off = L['place']['at'] - L['words'][0]['s']; k = 0
    for w in L['words']:
        if re.sub(r'[^a-z0-9]', '', w['w'].lower()) == word.lower():
            k += 1
            if k == n: return off + (w['e'] if end else w['s'])
    raise KeyError(line + '.' + word)
FILL_DUR = round(cue_t('again', 'again', 2, end=True) - cue_t('tenfold', 'ten'), 2)
def add(a, b): return [a[i]+b[i] for i in range(3)]
def sub(a, b): return [a[i]-b[i] for i in range(3)]
def mul(a, k): return [x*k for x in a]
def norm(a): l = math.sqrt(sum(x*x for x in a)); return [x/l for x in a]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def r1(v): return [round(x, 1) for x in v]
def basis(cam, tgt):
    f = norm(sub(tgt, cam)); r = norm(cross(f, [0, 1, 0])); u = cross(r, f); return f, r, u
def project(cam, tgt, p):
    f, r, u = basis(cam, tgt); d = sub(p, cam); z = sum(d[i]*f[i] for i in range(3))
    return [W/2 + sum(d[i]*r[i] for i in range(3))*Fpx/z, H/2 - sum(d[i]*u[i] for i in range(3))*Fpx/z, z]
def unproject(cam, tgt, sx, sy, z):
    f, r, u = basis(cam, tgt); x = (sx - W/2)*z/Fpx; y = -(sy - H/2)*z/Fpx
    return [cam[i] + f[i]*z + r[i]*x + u[i]*y for i in range(3)]


# ---------------- places ----------------
# round 19 (plan/CHOREOGRAPHY-r19.md; Hadi, Dec 21: the token source is "a literal cloud on the sky"): the month's tokens are a cloud
# over the east district, low enough over the shop street (x 765-784, z -20.5) that its rain falls straight down into the shop windows
# (act 2), and the camera keys of this act moved with it (D, below)
R = [880, 330, -90]           # the cloud's centre: over the east district, its west part over the shop street
D = [-70, -10, 160]           # how far the cloud moved from round 18's roost ([950, 340, -250]); the act's absolute framings move by the same
CREAM = [680, 320, -80]       # people's text: a small cream cloud west of (left of) the month: written earlier; it rises from the city into it
PAST = [740, 340, -100]       # May 2024: left of the month (earlier is left)
# the cloud's shape: the puffs of the cloud body (tools/blender/token_cloud.py, the same list) in its units, 21 m to a unit, so the
# motes fill the same cumulus as the plate: a base row, a middle row and a crown on a flat base
CLOUD_S = 21.0
PUFFS = [(-3.6, 1.0, 1.3), (-2.2, 1.3, 1.7), (-0.5, 1.5, 2.0), (1.3, 1.4, 1.8), (2.9, 1.1, 1.4), (4.1, 0.8, 1.0),
         (-1.6, 2.9, 1.5), (0.2, 3.3, 1.8), (1.8, 2.8, 1.4), (-0.3, 4.6, 1.2), (0.9, 4.4, 1.0)]
def cloud_points(n, c, k=1.0, seed=19):
    # n points filling the cumulus at scale k (1 = the month), centred on c; each puff gets points in proportion to its volume, spread
    # by a fixed seed (19) so the cloud is not a lattice; denser toward the puffs' outer shells (a cloud reads by its edge)
    import random
    rnd = random.Random(seed); vol = [r**2 for _, _, r in PUFFS]; tot = sum(vol); pts = []   # round 19 preview (r19/prev 5-7 s: the motes sat in the lower half, under a bare pale top): points per puff by its surface (r squared), not its volume, so the small upper puffs are as full as the body
    for (x, z, r), v in zip(PUFFS, vol):
        m = round(n*v/tot)
        for _ in range(m):
            while True:
                a, b, d = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)
                q = a*a + b*b + d*d
                if q <= 1 and q > 0.25*rnd.random() and z + b*r*0.9 >= 0.2: break   # inside the puff, outer shells favoured, above the flat base
            px = (x - 0.2 + a*r)*CLOUD_S*k; py = (z - 2.75 + b*r*0.9)*CLOUD_S*k; pz = d*r*0.8*CLOUD_S*k
            pts.append([round(c[0] + px, 1), round(c[1] + py, 1), round(c[2] + pz, 1)])
    while len(pts) < n: pts.append(pts[len(pts) % max(1, len(pts))])
    return pts[:n]
CLOUD_BASE_Y = round(R[1] + (0.2 - 2.75)*CLOUD_S, 1)

# ---------------- camera keys (pos, target), each with its reason ----------------
C2 = add(R, [-150, -40, 230]); T2 = add(R, [0, 25, 0])
C1 = add(R, mul(sub(C2, R), 0.42)); T1 = R
f2, r2, u2 = basis(C2, T2)
C3 = add(C2, mul(sub(T2, C2), 0.12)); T3 = add(T2, [0, -22, 0])   # round 19: v7's token line is 2.4 s long, so the camera only leans in from the wide (12% closer, the look 22 m lower) and the tiles come forward out of the cloud in front of it   # round 19: under the cloud's base, looking up a little: the tiles drop out of the cloud toward the lens, the cloud above them
C4 = add(R, [-150, -70, 250]); T4 = add(R, [-60, 20, 0])    # wide, trucked right and back: room on the left for 2024
C6, T6 = [580, 130, 470], [700, 170, -60]   # round 19 preview (r19/prev 19-24 s: the cream cloud the writing rises into was 1,000 px above the frame): back 500 m and level, so the city's windows (bottom, y 955-1005 px), the small cream cloud (898, 154) and the month's cloud (1361, 174) share the frame: the writing is seen rising from the windows into its cloud
T7 = add([925, 322, -250], D); C7 = add([858, 337, -116], D)
C7 = add(T7, mul(sub(C7, T7), 1.25))   # round 19: 25% farther (188 m), so the move in from the 570 m city view stays under 0.8 of its depth a second   # 150 m from the two cubes: the pair spans about half the frame width
def _orbit7(deg, k):   # round 19: C7 turned deg degrees about T7 (vertical axis, toward +x) and brought to k of its distance
    a = math.radians(deg); v = sub(C7, T7); x, z = v[0]*math.cos(a) - v[2]*math.sin(a), v[0]*math.sin(a) + v[2]*math.cos(a)
    if x < v[0]: x, z = v[0]*math.cos(-a) - v[2]*math.sin(-a), v[0]*math.sin(-a) + v[2]*math.cos(-a)
    return add(T7, [k*x, k*v[1], k*z])
# Moves (Dec 14 soft rule): every move is an orbit-dolly (distance changes geometrically, so the scene's apparent speed stays even)
# with sine easing, long enough that nothing in frame moves faster than about 0.8 of its distance per second or turns over 25 deg/s.
# Each move starts on the word that ends the last idea and lands on the word that needs the new view.
cam_pos = [
  [0, r1(add(add(R, [-22, -84, 34]), [-6, -12, 88]))],               # round 19: 90 m from the first token, which glides down out of the cloud's base, the cloud's base in the frame's top third
  ["@hook:end", r1(C2), "sine", "dolly"],                        # the whole hook is one pull-back: the token divides into the month as we leave it
  ["@token.token", r1(add(C2, [1.5, 0, -1.5])), "sine"],         # breath while the number returns to the swarm
  ["@token.a#2", r1(C3), "sine", "dolly"],                       # into the swarm, arriving as the first tile is spoken
  ["@google.alone+0.12", r1(add(C3, [-1.0, 0, 1.0])), "sine"],         # held on the tiles until they go back into the swarm on "just" (round 7: held 0.5 s longer than round 6 so the split and whose split it is can be read for 2 s; the pull-back to "In" is then 2.6 s, under 0.8 of its depth per second)
  ["@growth.Its+0.3", r1(C4), "sine", "dolly"],                   # out to the wide view while Google is named, landing just after "In May 2024", which needs the wide view (round 7: 2.6 s, under 0.8 of its depth per second)
  ["@growth.times:end+0.3", r1(add(C4, [-4, 0, 6])), "sine"],
  ["@howmuch.usable", r1(C6), "sine"],                            # round 16: tilt down to the windows during "to understand the scale, consider this", landing as "usable public text" begins, so the writing rises in a still frame
  ["@howmuch:end", r1(add(C6, [2, 0, -3])), "sine"],
  ["@tenth:end+0.6", r1(C7), "sine"],                              # round 17 (r16 review B4: the 1.2 s move on 'a tenth' was the fastest in the film): up to the two volumes over the whole of "That's about a tenth of Google's monthly volume" (2.7 s)
  ["@again.again#2:end", r1(_orbit7(12, 0.85)), "sine"],     # round 19 full render (stillness check: 29.9-32.2 s showed no visible change; the old 14 m drift over 11 s was 0.8% of the distance a second): an orbit of 12 degrees about the two volumes and 15% nearer, about 2.3% of the distance a second, so the city below slides under them (parallax) the whole hold; earlier: round 17 (B4: 29-34 s read as frozen)
]
cam_tgt = [   # round 19 preview (r19/prev 4.5 s: the number formed above the frame's top while the look was still under the cloud): the look rises to the cloud's middle as "quadrillion" is said, so the number forms in the frame
  [0, r1(add(R, [-22, -62, 30]))], ["@hook.three", r1(add(R, [-22, -70, 32])), "sine"], ["@hook.quadrillion+0.6", r1(add(R, [-14, 0, 22])), "sine"], ["@hook:end", r1(T2), "sine"], ["@token.token", r1(T2)],
  ["@token.a#2", r1(T3), "sine"], ["@google.alone+0.12", r1(T3)],
  ["@growth.Its+0.3", r1(T4), "sine"], ["@growth.times:end+0.3", r1(T4)],
  ["@howmuch.usable", r1(T6), "sine"], ["@howmuch:end", r1(T6)],
  ["@tenth:end+0.6", r1(T7), "sine"], ["@again.again#2:end", r1(T7)],
]
cam_why = ("One camera; each act is one continuous shot, and acts are joined by a soft cut matched on a shared element (into act 2 on 'a small job', on the falling streams; into acts 3 and 4 on the paragraph break, on the river; the closing question back on the one token). Act 1: it starts 42 m from one token (the frame's subject, centred, the city below), pulls back while the token divides "
  "into the month's swarm (the scale is revealed by the pull-back), pushes inside the swarm to see single tokens (N02), "
  "pulls wide with room on the left for the past (L03), tilts down to the windows where people's text comes from (L04), "
  "and frames the two volumes side by side for the comparison (L05-N10). Every move is one orbit-dolly with sine easing, timed to the words; "
  "between moves the camera drifts slowly (sine) so the frame stays alive without moving the subject.")

# ---------------- the number form: '3.2 quadrillion' made of tokens, upper third ----------------
num_h = 27.0
num_c = unproject(C2, T2, W/2, 300, 277.0)
num_shape = {"kind": "text", "string": "3.2 quadrillion", "center": r1(num_c), "height": num_h, "right": [round(x, 4) for x in r2], "up": [round(x, 4) for x in u2],
  "family": "Plex Sans", "weight": 600}
# ---------------- N02 tiles: a short sentence as tokens, in a row in front of the camera ----------------
f3, r3, u3 = basis(C3, T3); P0 = add(C3, mul(f3, 30))
def at_r(x, y=0): return r1(add(add(P0, mul(r3, x)), mul(u3, y)))
# 1 m at 30 m is 49.4 px. Tile widths come from the tile font (Lora 600, 70 px; round3_soft.py) plus 24 px each side, at least 90 px:
# a 90, short 225, word 218, long 192, er 118. 'longer' is two motes from the start, 'long' and 'er' packed edge to edge (one 310 px tile),
# so at the split nothing jumps: the shared tile hands over to two tiles in place, then the two motes part.
# one gap (30 px) between every tile, so the row reads as a sentence; the split opens one more gap of the same size.
# Round 5 review: the widths were set for the earlier sans face, so 'long' ran past its tile; these are measured from the face drawn.
PXM1 = 49.4
# Round 7 (review r6, blocker 6): the longer word is 'hamburger', split 'ham' + 'bur' + 'ger', the split OpenAI's own guide gives
# ("What are tokens and how to count them", help.openai.com; repeated in Microsoft Learn's Azure Cosmos DB page on tokens). Where a
# word is cut differs between tokenizers, so the film shows a documented split and says whose it is, instead of an invented one
# ('longer' -> 'long' + 'er' could not be checked here and is most likely one token in common tokenizers).
TW = {"a": 90, "short": 225, "word": 218, "hamburger": 415, "ham": 191, "bur": 164, "ger": 157}
ROW = ["word", "ham", "bur", "ger"]   # round 19 (v7: "A token is a word, or a piece of one."): one whole word, then one word in pieces
_x = -(sum(TW[w] for w in ROW) + 30*(len(ROW) - 1))/2; _cs = []   # the row after the split: every gap 30 px, centred
for _w in ROW:
    _cs.append(_x + TW[_w]/2); _x += TW[_w] + 30
_c = _cs[:1] + [_cs[1] + 30, _cs[2], _cs[3] - 30]       # before the split: the three pieces packed edge to edge around 'bur'
                                                         # before the whole word is 60 px), and the split opens 30 px each side of 'bur'
tiles_pts = [at_r(round(c/PXM1, 2)) for c in _c]
split_pts = [at_r(round(c/PXM1, 2)) for c in _cs]
HB_SPAN = (_c[1] - TW["ham"]/2, _c[3] + TW["ger"]/2)    # the whole word's tile, edge to edge over its three motes (px on the row)
SPLIT_MID = ((_cs[1] - TW["ham"]/2) + (_cs[3] + TW["ger"]/2))/2 - _cs[2]   # the three pieces' centre, from 'bur' after the split

# ---------------- cubes (L05): equal lattice spacing, so volume is true to the count ----------------
AMB_N, CRM_N, PAST_N = 6000, 562, 18     # 3.2e15 : 3.0e14 : 9.7e12  ->  6000 : 562 : 18
sp = 3.0
side_a = round(sp*AMB_N**(1/3), 1); side_c = round(sp*CRM_N**(1/3), 1)
f7, r7, u7 = basis(C7, T7)
cube_a = {"kind": "box", "center": [R[0], 330, R[2]], "size": [side_a]*3, "fill": "solid"}
# the cream cube stands on the same floor and at the same depth as the amber one, 15 m to its left: equal depth means equal scale, so the eye can compare
cube_c = {"kind": "box", "center": [round(R[0] - side_a/2 - 15 - side_c/2, 1), round(330 - (side_a - side_c)/2, 1), R[2]], "size": [side_c]*3, "fill": "solid"}

# ---------------- the loop (N10): people's text passes through the month again and again ----------------
ac = cube_a['center']; cc = cube_c['center']
loop = [r1(cc), r1(add(ac, [-side_a*0.75, 0, 0])), r1(ac), r1(add(ac, [side_a*0.8, 0, 0])), r1(add(ac, [side_a*1.05, 4, -side_a*0.7])),
        r1(add(ac, [0, 6, -side_a*1.15])), r1(add(cc, [0, 4, -side_a*0.9])), r1(add(cc, [-side_c*1.3, 2, -side_a*0.4]))]

# ---------------- work streams (L08): from the swarm's lower edge down into the city ----------------
HERO = [ [760, 16, -20.5], [800, 22, -20.5], [840, 13, -20.5], [880, 19, -20.5] ]   # the four windows of act 2 (north side of the avenue)
others = [[1060, 30, -140], [1180, 44, -90], [620, 20, -170], [1300, 26, -260], [990, 18, 90], [1120, 36, 160], [700, 24, 130], [1400, 50, -40]]
paths = []
for k, end in enumerate(HERO + others):
    src = add(R, [(-60 + 120*(k % 6)/5), -45, (-30 + 60*(k//6)/2)])
    mid = [ (src[0]*0.55 + end[0]*0.45), (src[1]*0.5 + end[1]*0.5) + 30, (src[2]*0.5 + end[2]*0.5)]
    near = [end[0], end[1] + 6, end[2] + (14 if k < 4 else 10)]
    paths.append({"points": [r1(src), r1(mid), r1(near), r1(end)], "why": ("hero window %d of act 2" % (k + 1)) if k < 4 else "another window in the east district: the work happens all over the city"})


# ---------------- the measure (S9, r8 review B4): people's text, as a ghost band of its own volume, steps up the month's cube ----------------
# the cream cube's 562 motes leave their cube and wrap the month's cube as a band whose volume equals the cream cube's
# (full width and depth, height side_a/10.7), then step up the cube one band-height at a time: 10 full steps and a last 0.7,
# as "the same text passing through again and again" is said. The month's motes keep their honey colour (no tint: r8 B4).
BAND_H = side_a/(side_a**3/side_c**3)
BAND_OUT = 1.6      # metres outside the cube's faces, so the band reads as an outline around the month, not mixed into it
def band(y0, hgt, n=CRM_N):
    half = side_a/2 + BAND_OUT; per = 8*half; rows = 3; m = n//rows; pts = []
    for r in range(rows):
        y = y0 + hgt*(r + 0.5)/rows
        for q in range(m + (n - m*rows if r == rows - 1 else 0)):
            d = (q + 0.5*(r % 2))*per/(m + (n - m*rows if r == rows - 1 else 0)); side, u = int(d//(2*half)), d % (2*half) - half
            x, z = [(u, half), (half, -u), (-u, -half), (-half, u)][side % 4]
            pts.append([round(ac[0] + x, 2), round(y, 2), round(ac[2] + z, 2)])
    return pts
_bot = ac[1] - side_a/2
# round 16 (Hadi, Dec 20: the motion must follow the words; plan/BEATS-r16.md beats 9-12), on script v6's three lines:
#  'That's about a tenth of Google's monthly volume': people's text leaves its cube and wraps the bottom of the month's cube as one
#     band of its own volume: one tenth of the cube's height, seen as one slab of ten;
#  'Let me say that again': the band holds;
#  'more than ten times the estimated usable public text': the band steps up the cube one band-height at a time, 10.7 steps from 'ten'
#     to the line's end, counting the tens;
#  'The same words, passing through again and again': the same band, carrying the same line of writing, passes up through the cube
#     and out of its top, twice, re-entering at the bottom unseen (alpha 0) between passes.
_T0 = cue_t('tenfold', 'ten'); _T1 = cue_t('tenfold', 'people', end=True); _dt = (_T1 - _T0)/10.7
def _bandshape(k):
    hgt = BAND_H*(0.7 if k == 10 else 1.0); y0 = _bot + BAND_H*k if k < 10 else _bot + side_a - hgt
    return {"kind": "points", "points": band(y0, hgt), "right": [1, 0, 0], "up": [0, 1, 0]}
band_phases = [{"id": "band0", "at": round(cue_t('tenth', 'tenth'), 3), "mode": "form", "agents": [0, CRM_N], "shape": _bandshape(0), "arrive": 0.8, "sway": 0.05, "swayRate": 0.25, "alpha": 1,
  "why": "beat 9, 'a tenth': people's text wraps the bottom of the month's cube as one band of the same volume, one slab of the cube's ten"}]
# round 19 (Hadi Dec 21: stop-start motion is objectively wrong): the band rises up the cube in one continuous move from 'ten' to the line's
# end, at an even speed (it counts the tens by passing them, it does not stop at each); 40 targets a quarter band apart, each reached in
# 0.6 of the time between two bands, so it never settles on the way
_NB = 40
for j in range(1, _NB + 1):
    _y = _bot + (side_a - BAND_H)*j/_NB
    band_phases.append({"id": "band%d" % j, "at": round(_T0 + (_T1 - _T0)*j/_NB, 3), "mode": "form", "agents": [0, CRM_N],
      "shape": {"kind": "points", "points": band(_y, BAND_H), "right": [1, 0, 0], "up": [0, 1, 0]}, "arrive": round(1.8*(_T1 - _T0)/_NB, 3), "sway": 0.05, "swayRate": 0.25, "alpha": 1,
      "why": "beat 11: the band rises continuously up the month's cube as 'more than ten times' is said (%d of %d)" % (j, _NB)})
_top = {"kind": "points", "points": band(_bot + side_a + BAND_H*1.5, BAND_H), "right": [1, 0, 0], "up": [0, 1, 0]}
band_phases += [
  {"id": "exit0", "at": round(_T1 + 0.1, 3), "mode": "form", "agents": [0, CRM_N], "shape": _top, "arrive": 0.4, "sway": 0.05, "swayRate": 0.25, "alpha": 0, "fade": 0.15,
   "why": "the tenth step done, the band leaves through the cube's top and fades (round 19 review B2: with a 0.3 s fade the band was still 40% lit when it was moved back under the cube, so it jumped from the top to the middle at 36.07 s; 0.15 s is gone by the move)"},
  {"id": "pass0", "at": round(cue_t('again', 'The') + 0.15, 3), "mode": "form", "agents": [0, CRM_N], "shape": _bandshape(0), "arrive": 0.2, "sway": 0.05, "swayRate": 0.25, "alpha": 0, "fade": 0.05,
   "why": "unseen, the band returns under the cube (a spring of 0.2 s: anything shorter is unstable at 30 fps)"},
  {"id": "pass0v", "at": round(cue_t('again', 'words'), 3), "mode": "form", "agents": [0, CRM_N], "shape": _bandshape(0), "arrive": 0.2, "sway": 0.05, "swayRate": 0.25, "alpha": 1, "fade": 0.2,
   "why": "beat 12, 'The same words': the same band appears at the bottom, carrying the same line of writing"},
  ]
# round 19 second review N1 (0:37.70 and 0:38.53: the band crossed the whole cube in 2 frames, twice, and the second pass came as the cube
# left the frame): one pass, at the same even speed as the rise on 'more than ten times', from the bottom just after 'words' to the top by
# 38.45 s (the look now stays on the cube until 'again and again' ends, round19_layer.py), then out of the top, fading, so it is seen to pass through
_P0 = round(cue_t('again', 'words') + 0.07, 3); _P1 = 38.45; _NP = 20   # the first step 0.07 s after the band appears, closer than the spring's arrival, so the rise starts as one move (stop-start check)
for j in range(1, _NP + 1):
    _y = _bot + (side_a - BAND_H)*j/_NP
    band_phases.append({"id": "pass%d" % j, "at": round(_P0 + (_P1 - _P0)*(j - 1)/_NP, 3), "mode": "form", "agents": [0, CRM_N],
      "shape": {"kind": "points", "points": band(_y, BAND_H), "right": [1, 0, 0], "up": [0, 1, 0]}, "arrive": round(1.8*(_P1 - _P0)/_NP, 3), "sway": 0.05, "swayRate": 0.25, "alpha": 1,
      "why": "beat 12, 'passing through': the same band passes up through the cube at an even speed (%d of %d)" % (j, _NP)})
band_phases += [
  {"id": "pass_out", "at": _P1, "mode": "form", "agents": [0, CRM_N], "shape": _top, "arrive": 0.5, "sway": 0.05, "swayRate": 0.25, "alpha": 0, "fade": 0.45,
   "why": "beat 12, 'again and again': it leaves through the top at the same speed and fades as it goes, before the cube's top leaves the frame"},
  {"id": "band_home", "at": round(cue_t('again', 'again', 2, end=True) + 0.35, 3), "mode": "form", "agents": [0, CRM_N], "shape": dict(cube_c, right=[1, 0, 0], up=[0, 1, 0]),
   "arrive": 1.0, "sway": 0.15, "swayRate": 0.25, "alpha": 1, "fade": 0.4, "why": "the measure is done: people's text goes back to its own cube beside the month"}]

CLOUD = {"kind": "points", "points": cloud_points(AMB_N, R), "center": R, "right": [1, 0, 0], "up": [0, 1, 0]}
NUM_C = r1(num_c)
ONE = r1(add(R, [-22, -84, 34]))   # where the first token comes to rest: 42 m in front of the first camera, under the cloud's base
amber = {
  "id": "amber", "count": AMB_N, "color": "#f2a64a", "hot": "#ffcf7a", "size": 0.8, "streak": 0.12, "maxStreak": 5, "gain": [[0, 0.65], ["@hook.three", 0.65], ["@hook.tokens", 0.6, "inout"], ["@hook.processed:end", 0.45, "inout"], ["@token.A", 0.3, "inout"], ["@token.is", 0.36, "inout"], ["@google.alone", 0.36], ["@google.alone+1.2", 0.65, "inout"], ["@growth.Its-0.5", 0.65], ["@growth.monthly:end+0.5", 0.07, "inout"], ["@growth.grew+0.3", 0.07], ["@growth.grew+1.71", 0.65, "in"], ["@tenth", 0.65], ["@tenth+1.5", 0.38, "inout"], ["@where.And", 0.38], ["@where.And+1.5", 0.65, "inout"]], "gain_why": "round 19 review (6.63 s: the number flared in one frame as its motes began to move, their streaks adding light; 13.13 s: the cloud dimmed in half a second): the gain eases to 0.3 before the number leaves, so the streaks bring it back to its level, and the dim to May 2024 takes 1.5 s; round 15 (stills: at 4.5 s the copies leaving the first token stacked into a clipped white triangle with a square bloom): while the swarm is born at one point the gain dips to 0.3 for 1.3 s, so the birth reads as amber copies pouring out, never a white blot; round 15 (figure and ground): while the six tiles are read ('small' to 'just') the swarm behind them is the context, at 0.36, so the tiles are the figure; round 9 (r8 review note 2: the swarm condensed under the number clipped to white, 12,308 px at 250 or more at 7.0 s): it eases to 0.45 from the end of the first line until 'small', while it is packed tight behind the number; 0.65: 6,000 motes overlap in the swarm; higher gain blooms the dense core to white and the amber is lost. Packed into the cube (3 m apart, seen from 150 m) they overlap far more, so the gain eases to 0.38 while the cube stands (round 5 review: the month cube clipped to white)",
  "why": "The film's one character: a token is a warm amber mote with a short streak along its direction of travel. Same size at the same depth in every shot.",
  "start": {"kind": "points", "points": CLOUD["points"], "alpha": 0, "why": "round 19: every token of the month starts in its place in the cloud"},
  "t0": -1.0,
  "flock": {"k": 7, "cell": 9, "speed": [10, 15], "turn": 2.2, "separate": 30, "align": 2.6, "cohere": 0.1, "centroid": -0.01, "flat": 1.0, "bound": 0.8, "sep": 11.0,
    "tune_why": "round 8 (r7 review B5: a dense crest band rode on a sparse body, about 10:1 in 60 px blocks at 16 and 18 s, read as two objects): with 4.5-6 m spacing and a soft bound the motes piled up against the top of the bounding ellipsoid. Spacing 11 m held three times as firmly and a slightly firmer bound (0.8, on a 92 x 36 x 50 m ellipsoid so the swarm keeps its size in frame) spread them evenly: the block p90/median fell from 3.4 to 2.1 in stills at 16 and 18 s, 9 settings tried (/home/claude/q4/r8 notes)",
    "why": "Murmuration model (Ballerini 2008; Hemelrijk 2015): each mote aligns with and moves toward its 7 nearest neighbours and keeps about 11 m apart; speed 10-15 m/s; turn rate at most 2.2 rad/s. A weak pull to the flock's own centre keeps one body (without it the flock breaks into groups of eight). These numbers never change in the film, so the swarm always behaves the same way."},
  "phases": [
    # round 19 (plan/CHOREOGRAPHY-r19.md rows 1-2): the month is a cloud. It hangs over the city from the first frame, dim; one token
    # drops out of its base and glides down into the frame's centre while "Did you know?" is said; on "three point two quadrillion" the
    # cloud lights from inside (every mote in it is a token like the one we followed) and the one token rises back into it. The cloud
    # then billows in place: its motes keep their places in the cumulus and turn slowly with it (one turn in about 160 s) with a slow
    # sway, so it is alive without ever spraying, smearing or flying apart (round 18's early swarm faults).
    {"id": "one0", "at": -1.0, "mode": "form", "agents": [0, 1], "shape": {"kind": "points", "points": [[R[0], CLOUD_BASE_Y, R[2]]]}, "alpha": 1, "fade": 0.6, "arrive": 0.3, "size": 6,
     "size_why": "the first token is seen close: drawn 6 times a mote (about 40 px) so it is one clear light, not a speck",
     "why": "S1: one token, at the cloud's base, before the film starts"},
    {"id": "one", "at": 0.0, "mode": "form", "agents": [0, 1], "shape": {"kind": "points", "points": [ONE]}, "alpha": 1, "arrive": 0.9, "sway": 0.25, "size": 6,
     "why": "S1: it glides down out of the cloud's base into the centre of the frame (one damped move, about 2.5 s), while 'Did you know?' is said"},
    {"id": "cloud0", "at": -1.0, "mode": "form", "agents": [1, AMB_N], "shape": CLOUD, "alpha": 0.12, "arrive": 0.4, "sway": 1.2, "swayRate": 0.2, "spin": 0.04, "size": 1,
     "why": "the cloud before it is named: its motes faint, the cloud's body (a plate) carries it"},
    {"id": "divide", "at": "@hook.three", "mode": "form", "agents": [0, AMB_N], "shape": CLOUD, "alpha": 1, "fade": 1.6, "arrive": 1.2, "sway": 1.2, "swayRate": 0.2, "spin": 0.04, "size": 1, "sizeFade": 1.0,
     "spin_why": "beat 3, 'are processed every month': the cloud turns slowly about its own axis (0.04 rad/s), a body circulating in place: tokens going through, not sitting",
     "fade_why": "the motes brighten over about 1.6 s from 'three' to 'quadrillion': the cloud lights from inside",
     "why": "S2: on 'three point two quadrillion' the cloud lights from inside; the one token rises back into it"},
    {"id": "num", "at": "@hook.quadrillion", "mode": "form", "agents": {"nearest": NUM_C, "n": 2300}, "shape": num_shape, "arrive": 0.6, "sway": 0.12, "swayRate": 0.6, "alpha": 1, "release": 7,
     "why": "S2: the number is made of the cloud's own tokens: the 2,300 motes nearest the number's place (the cloud's front face) leave it, arrive on damped springs in 0.6 s and sway"},
    {"id": "num_back", "at": "@token.A", "mode": "form", "agents": {"phase": "num"}, "shape": CLOUD, "arrive": 1.0, "sway": 1.2, "swayRate": 0.2, "spin": 0.04, "alpha": 1,
     "why": "the number goes back into the cloud as the next line begins (one move, released along the glyphs' edges)"},
    {"id": "tiles", "at": "@token", "mode": "form", "agents": {"nearest": at_r(0), "n": 4}, "shape": {"kind": "points", "points": tiles_pts, "right": [round(x, 4) for x in r3], "up": [round(x, 4) for x in u3]},
     "order": {"by": "distance", "from": at_r(0)}, "stagger": 0.2, "arrive": 0.7, "sway": 0.06, "arrive_why": "round 19 text check (7.5 s: the word tile was 19 px as it was named): the tiles start forward on 'A token' and arrive in 0.7 s, so each is at reading size when its word is said", "swayRate": 0.4, "alpha": 1,
     "why": "S3: six tokens nearest the camera come forward into a row and become the tiles 'a', 'short', 'word' and 'hamburger' (three tokens)"},
    {"id": "split", "at": "@token.piece", "mode": "form", "agents": {"phase": "tiles"}, "shape": {"kind": "points", "points": split_pts, "right": [round(x, 4) for x in r3], "up": [round(x, 4) for x in u3]},
     "arrive": 0.45, "sway": 0.06, "swayRate": 0.4, "alpha": 1,
     "why": "S3: on 'longer', 'hamburger' parts into 'ham', 'bur' and 'ger': three tokens, each part of a longer word"},
    {"id": "tiles_back", "at": "@google.alone", "mode": "form", "agents": {"phase": "tiles"}, "shape": CLOUD, "arrive": 1.0, "sway": 1.2, "swayRate": 0.2, "spin": 0.04, "alpha": 1,
     "why": "the tiles fold back into motes and return to the cloud as the camera pulls back"},
    {"id": "cube", "at": "@howmuch:end", "mode": "form", "agents": [0, AMB_N], "shape": dict(cube_a, right=[1, 0, 0], up=[0, 1, 0]), "order": {"by": "distance", "from": cube_a['center']}, "stagger": 1.2,
     "arrive": 1.0, "sway": 0.6, "swayRate": 0.2, "alpha": 1, "release": 5,
     "stagger_why": "round 17 (r16 review B4: the swarm burst across the frame at 17.4 per frame): the month gathers into its cube from the end of 'How much' over about 2.2 s, nearest motes first, so it is mostly formed as 'a tenth' is said and the camera arrives; a slow sway keeps the cube alive through the hold",
     "why": "S7: to compare two amounts the eye needs two shapes of the same kind: the month gathers into a cube (6,000 motes, 3 m apart)"},
    {"id": "cube_back", "at": "@where.And", "mode": "form", "agents": [0, AMB_N], "shape": CLOUD, "arrive": 1.2, "sway": 1.2, "swayRate": 0.2, "spin": 0.04, "alpha": 1,
     "why": "the comparison is over: the cube loosens back into the cloud (one move) before it rains into the city"},
    {"id": "work", "at": "@where.every", "mode": "stream", "agents": [0, AMB_N], "order": {"by": "axis", "axis": [0, -1, 0]}, "paths": paths, "lanes": 19, "radius": 2.2, "speed": 42, "join": "fly", "arrive": 0.7, "alpha": 1,
     "why": "S10: 'every token of it goes to work': the swarm drains from its lower edge (lowest motes first) into twelve streams that run down into the city's windows. Streams are laminar: each mote keeps its lane, 42 m/s for every stream."},
  ]}
cream = {
  "id": "cream", "count": CRM_N, "color": "#e3c48e", "hot": "#efd9ae", "size": 0.8, "streak": 0.12, "maxStreak": 5, "gain": [[0, 0.5], ["@tenth", 0.5], ["@tenth+1.5", 0.34, "inout"], ["@where.And", 0.34], ["@where.And+1.5", 0.5, "inout"]], "gain_why": "eased while packed into its cube, as the amber cube is, so it reads as cream, not white",
  "color_why": "cream, not white: it must read as paper-coloured text next to the amber tokens without blooming to white",
  "why": "Text written by people: the same mote, in cream. It rises from the city's windows (people write it), never from the sky.",
  "start": {"kind": "box", "center": CREAM, "size": [18, 10, 18], "fill": "solid", "alpha": 0, "why": "round 16: where the lines of people's writing gather (beat 7); the grains are born there, unseen, and appear as the writing is counted"},
  "t0": -1.0,
  "flock": dict(amber["flock"], align=1.2, cohere=0.5, centroid=0.12, speed=[7, 10], sep=5.0,
    why="the same murmuration rules as the month's swarm, with a stronger pull to its own centre (0.06, cohesion 0.35): 562 motes are too few to hold one body on the month's looser settings; round 7 review r6 (24.5-27.5 s): the cream flock left as a funnel column, so it now turns as one wide cloud at the month's own speed"),
  "phases": [
    {"id": "rise", "at": "@howmuch.people", "mode": "form", "agents": [0, CRM_N], "shape": {"kind": "points", "points": cloud_points(CRM_N, CREAM, round((CRM_N/AMB_N)**(1/3), 3), seed=23), "center": CREAM, "right": [1, 0, 0], "up": [0, 1, 0]}, "spin": 0.04, "shape_why": "round 19: people's text gathers into a small cream cloud beside the month (its volume a tenth of the month's, so its size is a tenth to the cube root), the same kind of thing, smaller",
     "order": {"by": "distance", "from": CREAM}, "stagger": 0.0, "arrive": 1.6, "sway": 3.0, "swayRate": 0.12, "alpha": 1, "fade": 0.6,
     "round16_why": "beats 7-8: as each line of writing rises it is counted: it fades halfway up and its grains appear where the lines are going; by 'estimated at three hundred trillion tokens' the writing is all grains, it turns into cream grains, one per token, that open into a cloud of its volume where the lines met",
     "why": ("S6: people's public text rises out of the windows and gathers as one loose cloud west of (left of) the month: it was written earlier. "
             "Round 9 (r8 review note 1: rising as a flock toward one centre, the motes converged in two crossing lanes, a funnel, and then sat as a hollow ball; "
             "lanes are the film's sign for a stream, and this is an amount at rest): every mote leaves its window at once and rises on a slow spring (3.4 s) to its own "
             "place in a cloud twice the cube's size (64 x 34 x 64 m), places matched left to right so no two paths cross; the cloud keeps a slow shared sway "
             "(3 m, golden-angle phases, so neighbours turn together) while its size is named, and closes from there into the cube on 'So'")},
    {"id": "ccube", "at": "@tenth", "mode": "form", "agents": [0, CRM_N], "shape": dict(cube_c, right=[1, 0, 0], up=[0, 1, 0]), "order": {"by": "distance", "from": cube_c['center']}, "stagger": 0.0,
     "arrive": 2.0, "sway": 0.15, "swayRate": 0.25, "alpha": 1, "release": 3,
     "arrive_why": ("round 6 (review: at 'So' the swarm left nearest-first and crossed the frame as one diagonal lane, a stream): every "
                    "mote leaves at once and settles over 2 s, so the swarm rises as one body and closes into the cube where it arrives "
                    "(agents and cells are matched left to right, so no two paths cross)"),
     "why": "S7: people's text gathers into a cube with the same 3 m spacing: 562 motes, about a tenth of the month's 6,000"},
    *band_phases,
    {"id": "cback", "at": "@where.And", "mode": "flock", "agents": [0, CRM_N], "center": CREAM, "radius": [40, 25, 40], "alpha": 1,
     "why": "the loop ends; people's text stays where it was written"},
  ]}
past = {
  "id": "past", "count": PAST_N, "color": "#f2a64a", "hot": "#ffcf7a", "size": 0.8, "streak": 0.12, "maxStreak": 5, "gain": 0.8,
  "why": "May 2024: the same count two years earlier, 18 motes for the month's 6,000 (9.7 trillion : 3.2 quadrillion, about 1 : 330)",
  "start": {"kind": "ball", "center": PAST, "radius": 6, "alpha": 0}, "t0": -1.0, "flock": amber["flock"],
  "phases": [
    {"id": "p_in", "at": "@growth.Its", "mode": "form", "shape": {"kind": "points", "points": cloud_points(PAST_N, PAST, 0.15, seed=29), "center": PAST}, "arrive": 0.6, "sway": 0.6, "swayRate": 0.3, "alpha": 1, "fade": 0.5, "why": "S5: a small swarm, left of the month (earlier is left)"},
    ] + [{"id": "p_grow%d" % _k, "at": "@growth.grew+%.3f" % (_k*1.68/24), "mode": "form",
          "shape": {"kind": "ball", "center": r1([PAST[i] + (R[i] - PAST[i])*(0.5 - 0.5*math.cos(math.pi*(_k + 1)/24)) for i in range(3)]), "radius": round(10 + 18*(_k + 1)/24, 2)},
          "arrive": 0.35, "alpha": 1, "fade": 0.5,
          "why": "S5 (round 19, Hadi Dec 21: the swarm moved and stopped four times, objectively wrong): the small swarm travels right (later is right) in one continuous eased move from 'grew' to the month, 1.68 s; 24 targets 0.07 s apart, each reached in 0.35 s, so it never settles between them (speed never drops to zero), eased in and out along the path, and it grows as it goes"} for _k in range(24)] + [
    {"id": "p_gone", "at": "@growth.grew+1.68", "mode": "form", "shape": {"kind": "ball", "center": R, "radius": 60}, "arrive": 0.8, "alpha": 0, "fade": 0.4,
     "why": "S5: arrived, it is lost in the month's swarm, which has swollen back to full around it"},
  ]}
world = {
  "type": "world", "id": "world", "time": [0, 1e9], "msaa": 4,
  "why": "The whole film happens in one city at night, seen by one camera. West (left) is the past, east (right) is the present; the token stream flows west to east.",
  "camera": {"fov": FOV, "pos": cam_pos, "target": cam_tgt, "why": cam_why},
  "sky": {"top": "#02040a", "horizon": "#18213c", "glow": "#25304f", "glowDir": [1, 0.05, -0.6], "why": "night sky; the faint glow sits low in the east (where the present is)"},
  "fog": {"color": "#18213c", "density": 0.00062, "why": "distance haze: far blocks lose contrast so the near subject reads first"},
  "bloom": {"strength": 0.42, "radius": 0.3, "threshold": 0.3, "why": "light only glows where it is bright (tokens, lit windows); the dark city stays crisp"},
  "city": {"seed": 7, "x": [-2400, 2600], "z": [-2200, 1000], "block": [90, 70], "street": 18, "lotGap": 3, "avenue": {"z": 0, "width": 40},
    "height": {"byX": [[-2400, 8], [-1600, 9], [-400, 16], [300, 34], [1600, 70], [2600, 80]], "spread": 0.45, "towerShare": 0.12, "towerScale": 2.4,
      "extent_why": "the city runs past the fog line in every direction the camera looks, so no frame shows an empty plain", "why": "the era rule: low old houses in the west, towers in the east; the seed (7) only varies each lot by up to 45% around the rule so the skyline is not a staircase"},
    "districts": [{"x": [-1600, -700], "z": [-900, -150], "cold": True, "lots": [1, 1], "height": 16, "why": "the old industrial district, north-west: the physical-power era (L17)"}],
    "windows": {"color": "#ffd9a0", "cold": "#8fb3ff", "lit": 0.16, "gain": [[0, 0.55]], "why": "a city at night: about one window in six is lit; the seed decides which"},
    "wall": "#0b1224", "roof": "#080d1a",
    "lights": {"spacing": 14, "y": 6, "color": "#6f93e8", "hot": "#cfe0ff", "size": 0.9, "gain": [[0, 0.5]], "why": "the electric grid: cold blue street lights, present from the first frame, brightened only on 'electron stream'"}},
  "populations": [amber, cream, past],
}
json.dump(world, open('/home/claude/q4/wt/units/world.json', 'w'), indent=1)

# ---------------- act 1 words (2D) ----------------
def text(id, tier, at, txt, t_in, t_out, why, **kw):
    n = {"type": "text", "id": id, "tier": tier, "at": at, "text": txt, "in": {"at": t_in, "dur": "std", "preset": "fade"}, "out": {"at": t_out, "dur": "quick"}, "why": why}; n.update(kw); return n
def label(id, tier, p3, txt, t_in, t_out, why, extra=()):
    return {"type": "pin", "id": id, "at3d": r1(p3), "in": {"at": t_in, "dur": "std", "preset": "fade"}, "out": {"at": t_out, "dur": "quick"},
      "pinned": [{"type": "text", "tier": tier, "at": [0, 0], "text": txt}] + list(extra), "why": why + " (pinned to a point in the world, so it moves with the camera like the thing it names)"}
def tile(id, k, phase, word, t_in, t_out, w):
    return {"type": "pin", "id": id, "at3d": {"pop": "amber", "phase": phase, "k": k}, "scaleWithDepth": 30.0, "in": {"at": t_in, "dur": 0.35, "preset": "fade"}, "out": {"at": t_out, "dur": 0.3},
      "pinned": [{"type": "rect", "box": [-w/2, -46, w, 92], "radius": 14, "fill": "#f2a64a"}, {"type": "text", "tier": "tile", "at": [0, 23], "text": word}],
      "why": "a token, seen close, is a piece of text: the tile sits on its mote"}
a1 = {"type": "group", "id": "a1", "chapter": "Scale", "time": [0, "@where:end"],
  "why": "Act 1 words: only the numbers and names the narration says, in the upper third, while they are spoken.",
  "children": [
    dict(label("a1-google", "must", add(R, [0, 78, 0]), "Google · one month", "@google:end", "@growth.monthly:end", "S4: names the swarm just above it, as 'by its own count' ends, once the pull-back has brought that place inside title-safe (r7 review B7: on 'by' it entered from above the frame; camsim puts its line at y 161 at 14.3 s, 298 at 15.0 s, still by 15.3 s); it stays until 'more than 300×' takes its place, 3 s on screen"),
         pinned=[{"type": "text", "tier": "must", "at": [0, 0], "text": "Google · one month", "backing": {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22},
                  "why": "a soft dark backing, as on the other labels over the swarm, so no mote passes through the words (r7 review B7)"}]),
] + [   # round 16 (beat 6, Hadi Dec 20: visuals must play along with the words): 'grew by more than three hundred times in two years'
    # is shown as growth over time: the month's swarm dims to almost nothing as 'Its monthly processing' is said (that is where it stood
    # two years before), the May 2024 swarm (18 motes for its 6,000) flies right toward it, and the date under it ticks forward with it,
    # quarter by quarter, from 'grew' to 'years'; as it arrives the month's swarm swells back to full ('three hundred times').
    {"type": "pin", "id": "a1-d%d" % _k, "at3d": r1(add(PAST, [0, 24, 0])),
     "in": {"at": ("@growth.Its" if _k == 0 else "@growth.grew+%.2f" % (_k*0.28 + 0.03)), "dur": (0.4 if _k == 0 else 0.06), "preset": "fade"},
     "out": {"at": ("@growth.grew+%.2f" % ((_k + 1)*0.28) if _k < 6 else "@growth.times:end+0.6"), "dur": (0.03 if _k < 6 else "quick")},
     "pinned": [{"type": "text", "tier": "sourceL", "at": [0, 0], "text": _d}],
     "why": "S5 ticker (%s): the date counts forward in place, quarter by quarter, from 'grew' to 'years', while the May 2024 swarm leaves it and flies right into the month (later is right); each date is replaced in 0.08 s, so only one is ever on screen" % _d}
    for _k, _d in enumerate(["May 2024", "Aug 2024", "Nov 2024", "Feb 2025", "May 2025", "Nov 2025", "2026"])] + [
    dict(label("a1-2026", "amber", add(R, [0, 78, 0]), "more than 300×", "@growth.three", "@growth.times:end+0.6", "S5: the growth the narration states, in the place the swarm's name stood"),
         pinned=[{"type": "text", "tier": "amber", "at": [0, 0], "text": "more than 300×", "backing": {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22},
                  "why": "the same soft backing as the name it replaces, so the swarm's top edge never shows through the words"}]),
    label("a1-people", "must", unproject(C6, T6, 350, 150, project(C6, T6, CREAM)[2]), "usable public text written by people", "@howmuch.usable", "@howmuch:end", "S6: names the cream swarm beside it, to its right (round 6 stills: placed above it, the swarm gathers onto the words, because the swarm settles 300 px under the frame top and is about 400 px tall). The right third is the one region no rising mote crosses: the motes climb from the windows lower right toward the swarm's centre, left of x 1000 above y 400; two short centred lines keep the block 270 px tall",
          extra=[{"type": "text", "tier": "source", "at": [0, 228], "text": "≈ 300 trillion tokens", "in": {"at": "@howmuch.three", "dur": "std", "preset": "fade"}, "why": "written as the number is said (round 8, r7 review note 2: on 'estimated' it came about 1 s before the number)"}]),
    label("a1-10x", "amber", [round(ac[0], 1), round(ac[1] - side_a/2 - 6, 1), round(ac[2] + side_a/2, 1)], "more than 10× that, every month", "@tenfold.ten", "@again.passing", "S9: the multiple the narration says ('more than ten times that'), over the cube that is filling"),
    ]}
for c_ in a1["children"]:
    if c_["id"] == "a1-10x":   # round 19 previews (over the cube's top the rising band crossed it; left of it, it ran off the frame): centred under the cube, where the band has already left
        c_["pinned"][0]["style"] = {"align": "center"}; c_["pinned"][0]["at"] = [0, 60]
        c_["pinned"][0]["readUntil"] = "@again.The"; c_["out_r19_why"] = "round 19 (own check of the re-render, 38.5 s: as the camera began its descent the caption rode up and out of the top edge with the cube): it fades on 'passing', before the cube leaves the frame"; c_["pinned"][0]["wrap"] = 760; c_["pinned"][0]["words"] = [{"text": w_, "t": -1e9} for w_ in c_["pinned"][0]["text"].split()]   # round 19 text check (37 s: 1,081 px wide, its right end past title-safe as the camera turned): two lines
    if c_["id"] == "a1-people":   # 'public text' / 'written by people' and '≈ 300 trillion tokens' / '(an estimate)': the engine wraps between words, so the words are listed
        for tx_, wrap_ in ((c_["pinned"][0], 440), (c_["pinned"][1], 470)):   # round 19 full render (23-25 s: "Happy birthday, Grandpa" and "Has anyone fixed this?" ran into "written by" and "tokens": the column of rising writing reaches x 640 at its left): centred at x 350 (text check: at 330 the source line started at 86 px, outside title-safe) and 440 px wide (usable public / text written / by people), so the caption ends by x 560, left of the column
          # round 19: '(an estimate)' removed (Hadi Dec 21: no side notes; the narration says 'estimated')
            tx_["wrap"] = wrap_; tx_["words"] = [{"text": w_, "t": -1e9} for w_ in tx_["text"].split()]
a1["children"][-1]["pinned"][0]["at"] = [0, 72]   # 72 px under its point: the text check found the caption 27 px from the top edge (title-safe starts at 54), and 49 px as the camera tilts down on "So where"
# ---------------- beat 7 (round 16): text written by people, shown as people's writing ----------------
# Hadi, Dec 20: "When you say the human written text, the animation is just random." So the line shows what it names: as "usable public
# text written by people" is said, lines of real writing (a letter, a novel, a recipe, the news, a forum post, lecture notes, a birthday
# message, a notice) rise from the lit windows of the city below, where people write, and gather in the sky at one place; on "estimated"
# they are counted: they fade as the cream grains (one per token) are born where they met (the cream population's 'rise' phase).
# Each line starts over the windows in the lower half of the frame at the camera's resting view (C6), 180 m out along its ray, and rises
# on an eased path to the gathering point (295 m out), so it shrinks with distance as it goes (scaleWithDepth 180: 54 px at the start,
# under 48 px within the first quarter of the climb, so converging lines never overlap at a readable size). Cream, the film's colour for
# people's text; serif, like print and handwriting. Marked texture: the narration says what they are; the eye reads that they are writing.
WRITING = [("Dear Maria, thank you!", 480, 620), ("Chapter One. It rained.", 1440, 640), ("Mix two cups of flour", 470, 770),
           ("Council approves new park", 1430, 790), ("Has anyone fixed this?", 490, 920), ("Happy birthday, Grandpa", 1420, 930)]
# each line lifts a quarter of the way toward the gathering point and fades as it goes (seen 1.0 s, 0.32 s apart, left and right in
# turn); two columns either side of the gathering point, so lines move toward the middle without meeting while readable
# (round 16 stills: with three columns and longer climbs they collided)
_w0 = cue_t('howmuch', 'text') - 0.35; _w1 = cue_t('howmuch', 'estimated')
for i_, (txt_, sx_, sy_) in enumerate(WRITING):
    t_in = round(_w0 + 0.32*i_, 3); t_end = round(t_in + 1.45, 3)
    # round 19: the camera is 500 m out (it was 180). Second preview (r19/prev2 20-23 s): lines converging from two columns crossed each
    # other, so every line now rises on one vertical path, straight up from the windows under the cream cloud into it, at an even speed
    # (linear: a steady current), 0.32 s apart, so consecutive lines are about 95 px apart and never touch; each fades as it enters the cloud
    t_end = round(t_in + 2.2, 3)
    _cx, _cy = project(C6, T6, CREAM)[0] + 45, project(C6, T6, CREAM)[1]   # round 19 full render (23.5 s): 45 px right of the cream cloud's centre (still under its body, 765-1005 px), so the widest line clears the caption on its left by 40 px
    p0 = r1(unproject(C6, T6, _cx, 960, 500.0)); p1 = r1(unproject(C6, T6, _cx, _cy + 40, 500.0))
    a1["children"].append({"type": "pin", "id": "wr%d" % i_, "at3d": [[0, p0], [t_in, p0], [t_end, p1, "linear"]], "scaleWithDepth": 500.0,
      "in": {"at": t_in, "dur": 0.3, "preset": "fade"}, "out": {"at": round(t_in + 1.25, 3), "dur": 0.45},   # round 19 review B9 (23-24.5 s: the top lines ran into the month's cloud): each line is gone by 1.7 s, at about three quarters of its climb, under the clouds
      "pinned": [{"type": "text", "tier": "hand", "at": [0, 0], "text": txt_, "texture": True, "style": {"align": "center"}}],
      "why": "beat 7: one line of people's writing lifts from the windows where it was written toward the place where people's text gathers; beat 8: it is counted on the way (it fades as its grains appear there)"})
a1["children"].append(label("a1-tenth", "must", [round(ac[0] - side_a/2 - 4, 1), round(_bot + BAND_H/2, 1), round(ac[2] + side_a/2, 1)], "about a tenth", "@tenth.tenth+0.5", "@tenfold",
    "beat 9: names the band as it wraps the bottom slab of the month's cube: one slab of ten"))
a1["children"][-1]["pinned"][0]["style"] = {"align": "right"}; a1["children"][-1]["pinned"][0]["at"] = [-120, 40]
# round 19 review B1 (36.0-37.3 s: the band's glowing edges crossed "Dear Maria, thank you!" as it rode in the band): the line of writing on the band is cut; the band itself (people's text, in cream) is what passes through, as it is said
# the tiles go back into the swarm on "And" ('tiles_back'), as the camera starts to pull back; they scale with their motes' depth
# (designed size at 30 m), so in their 0.3 s fade they recede with the motes instead of sliding into each other (round 5 review, 11.3-11.5 s)
TOUT = "@google.alone-0.3"   # round 19 text check (10.5 s: the tiles were still 80% opaque at 30 px as they went back): gone 0.05 s before the tiles leave for the cloud
TOUT_OLD = "@google.alone-0.05"   # gone just as "And" starts, before the pull-back recedes them under the reading size (round 5 text check: 61 px at 11.75 s)
a1["children"] += [
    tile("t-word", 0, "tiles", "word", "@token.word+0.3", TOUT, TW["word"]),
    {**tile("t-hamburger", 2, "tiles", "hamburger", "@token.or", "@token.piece", TW["hamburger"]), "id": "t-hamburger",
      "out": {"at": "@token.piece", "dur": 0.08},
      "pinned": [{"type": "rect", "box": [round(HB_SPAN[0] - _c[2], 1), -46, round(HB_SPAN[1] - HB_SPAN[0], 1), 92], "radius": 14, "fill": "#f2a64a"},
                 {"type": "text", "tier": "tile", "at": [round((HB_SPAN[0] + HB_SPAN[1])/2 - _c[2], 1), 23], "text": "hamburger"}],
      "why": "'or a piece of one': one tile over three motes packed edge to edge, the whole word, so at the split nothing jumps"},
    {**tile("t-ham", 1, "split", "ham", "@token.piece", TOUT, TW["ham"]), "in": {"at": "@token.piece", "dur": 0.08, "preset": "fade"}},
    {**tile("t-bur", 2, "split", "bur", "@token.piece", TOUT, TW["bur"]), "in": {"at": "@token.piece", "dur": 0.08, "preset": "fade"}},
    {**tile("t-ger", 3, "split", "ger", "@token.piece", TOUT, TW["ger"]), "in": {"at": "@token.piece", "dur": 0.08, "preset": "fade"}},
  ]
# the source of the split, under the word from the moment it appears (2.1 s on screen), on a dark backing so it reads over the motes
# behind it (round 6 review: 0.5 s, 1.7:1 over the motes)
# round 19 (Hadi Dec 21: side notes are not video-level content): the "split as in OpenAI's own example" source line is gone; the source stays in plan/facts.md
json.dump(a1, open('/home/claude/q4/wt/units/a1.json', 'w'), indent=1, ensure_ascii=False)
print('cube sides', side_a, side_c, 'C2', r1(C2), 'num', r1(num_c))
