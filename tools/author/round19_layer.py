# Authoring aid (round 19, plan/CHOREOGRAPHY-r19.md): the round 19 layer over the acts. Run after round3_act4.py, before round3_soft.py.
# It adds what the plan adds to the one world: the cloud's soft body (act 1 onward), the rain from it (act 2), the electron stream on its
# wires (act 2), and the one continuous camera (no cuts). The JSON it writes is the decision layer; this script does the arithmetic.
import json, math, sys
sys.path.insert(0, '/home/claude/q4/wt/tools/author')
import camsim
ROOT = '/home/claude/q4/wt/'
world = json.load(open(ROOT + 'units/world.json'))
def add(a, b): return [a[i] + b[i] for i in range(3)]
def r1(v): return [round(x, 2) for x in v]
R = [880, 330, -90]; CREAM = [680, 320, -80]; PAST = [740, 340, -100]
CW, CH = 260.0, 130.0          # the cloud body: tools/blender/token_cloud.py renders 12.4 x 6.2 units; at 21 m a unit (round3_act1.py CLOUD_S)
k_c = round((562/6000)**(1/3), 3); k_p = round((18/6000)**(1/3), 3)
plates = world.setdefault('plates', [])
plates[:] = [p for p in plates if p['id'] not in ('cloud', 'cloud_past', 'cloud_cream')]
# a slow breath on the body's size (+-1.5%, 7 s a cycle): a cloud is never still; keyed every 1.75 s with sine eases, one continuous swell
breath = [[0.0, [CW, CH]]]; t = 1.75   # keys at each crest and trough only (sine between them is the sine wave itself; keys at the mid-swell stopped it there: tools/qa/stopstart_json.py)
while t < 200:
    k = 1 + 0.015*math.sin(2*math.pi*t/7.0); breath.append([round(t, 2), [round(CW*k, 1), round(CH*k, 1)], "sine"]); t += 3.5
plates.append({"id": "cloud", "asset": "cloud_amber", "at": r1(R), "size": [CW, CH], "billboard": True, "depthWrite": False, "alphaTest": 0.0, "gain": 1.05, "fog": False, "order": -2,
  "tracks": {"size": breath},
  "opacity": [[0, 0.5], ["@hook.three", 0.5], ["@hook.quadrillion", 1.0, "inout"], ["@growth.Its-0.5", 1.0], ["@growth.monthly:end+0.5", 0.12, "inout"], ["@growth.grew+1.7", 0.12],
              ["@growth.times:end", 1.0, "inout"], ["@tenth", 1.0], ["@tenth.tenth+0.6", 0.18, "inout"], ["@where.And", 0.18], ["@where.And+1.2", 1.0, "inout"]],
  "why": "round 19 (Hadi, Dec 21: the source of tokens is a literal cloud in the sky): the month's tokens are a cloud over the east district; this is its soft body (a volumetric cumulus rendered in Blender, tools/blender/token_cloud.py), 260 m wide, its flat base 55 m under its centre; it always faces the camera (a cloud has no sides) and breathes slowly",
  "opacity_why": "dim before it is named; lights on 'quadrillion' as its motes do; on 'Its monthly processing' it fades to where it stood two years before (May 2024's cloud then grows into it); while the month is a cube it is a faint haze; it fills again as the cube loosens back into it, before it rains"})
past = []
for j in range(13):   # 'grew by more than three hundred times in two years': one eased move, position and size together
    u = j/12; e = 0.5 - 0.5*math.cos(math.pi*u); kk = k_p + (1 - k_p)*e
    past.append([("@growth.grew+%.3f" % (1.7*u)), r1([PAST[i] + (R[i] - PAST[i])*e for i in range(3)]), "linear"])
plates.append({"id": "cloud_past", "asset": "cloud_amber", "at": r1(PAST), "size": [round(CW*k_p, 1), round(CH*k_p, 1)], "billboard": True, "depthWrite": False, "alphaTest": 0.0, "gain": 1.05, "fog": False, "order": -2,
  "tracks": {"at": [[0, r1(PAST)]] + past, "size": [[0, [round(CW*k_p, 1), round(CH*k_p, 1)]]] + [[p[0], [round(CW*(k_p + (1 - k_p)*(0.5 - 0.5*math.cos(math.pi*j/12))), 1), round(CH*(k_p + (1 - k_p)*(0.5 - 0.5*math.cos(math.pi*j/12))), 1)], "linear"] for j, p in enumerate(past)]},
  "opacity": [[0, 0], ["@growth.Its", 0], ["@growth.Its+0.5", 1.0, "inout"], ["@growth.grew+1.7", 1.0], ["@growth.times:end", 0.0, "inout"]],
  "why": "May 2024: the same cloud two years earlier, its volume 1/330 of today's (so its size is 1/6.9); on 'grew' it travels right (later is right) and grows into today's cloud in one eased move (13 keys on one cosine curve, so it never stops on the way), and hands over to it"})
plates.append({"id": "cloud_cream", "asset": "cloud_cream", "at": r1(CREAM), "size": [round(CW*k_c, 1), round(CH*k_c, 1)], "billboard": True, "depthWrite": False, "alphaTest": 0.0, "gain": 1.0, "fog": False, "order": -2,
  "opacity": [[0, 0], ["@howmuch.people", 0], ["@howmuch.three", 0.9, "inout"], ["@tenth", 0.9], ["@tenth.tenth+0.6", 0.15, "inout"], ["@where.And", 0.15], ["@where.And+0.6", 0, "inout"]],
  "why": "people's text, counted: a small cream cloud beside the month, its volume a tenth of it (size to the cube root); it forms as the rising writing reaches the sky"})
world['plates'] = plates
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
print('round 19 layer: plates', len(plates))

# ---------------- the grid: one flow of electricity, plant -> pylons -> street poles -> buildings -> the machines inside ----------------
# (Hadi, Dec 21: "the electricity comes through the posts, the grid line posts, and then goes into the buildings and feeds into different
# instruments ... you want to show the flow of electricity from there to there"). The plant is the old district's power station (the four
# stacks at x -720, act 2); a high-voltage line on four pylons runs from its substation south-east to the avenue, and a line of street poles
# carries it east along the avenue's north curb to the shop street; at every fourth pole a service drop runs into a building, and at the
# shop street one drop runs into each shop, where the machines are. The geometry is written once here (world.grid) and built in Blender
# (tools/blender/soft_city.py) and followed by the current (population 'electron'), so the current always runs on a wire that is there.
def lerp(a, b, u): return [a[i] + (b[i] - a[i])*u for i in range(3)]
def sag(a, b, d, n=6):   # a hanging wire from a to b with sag d at its middle (a parabola, close to the catenary for a small sag)
    return [r1([a[0] + (b[0] - a[0])*k/n, a[1] + (b[1] - a[1])*k/n - d*4*(k/n)*(1 - k/n), a[2] + (b[2] - a[2])*k/n]) for k in range(n + 1)]
SUB = [-660.0, 0.0, -440.0]; PY_H = 55.0;   # round 19 second review B8: 55 m lattice towers (were 40 m with 0.35 m members, lost in the 640 px paint)
PY_BASE, PY_MEMBER = 6.0, 1.0; PO_H = 8.5; CURB_Z = -16.0
pylons = [r1(lerp([-640.0, 0, -420.0], [-575.0, 0, -95.0], k/3)) for k in range(4)]
poles = [[round(-540.0 + 40*k, 1), 0.0, CURB_Z] for k in range(0, 34)]     # x -540 to 780
SHOPX = [765.7, 771.9, 778.1, 784.3]; WIN_Y, HWIN, SWIN, GZ = 6.0, 3.8, 5.4, -20.5
drops = []
for x in SHOPX:   # into each shop: from the pole at x 780 (the shop street's pole) to the window's top right corner, then in to its machine
    p = min(poles, key=lambda q: abs(q[0] - x)); top = [p[0], PO_H, p[2]]
    entry = [x + SWIN/2 - 0.5, WIN_Y + HWIN/2 + 0.5, GZ + 0.3]
    drops.append({"to": "shop", "x": x, "points": sag(top, entry, 0.4, 12) + [r1([x + 0.8, WIN_Y - 0.2, GZ - 1.0])],
                  "why": "a service drop from the street pole into the shop over its window's right corner, down to the machine inside (the token rain comes in on the window's left)"})
for k in range(2, 30, 4):   # into the avenue's buildings on the way: every fourth pole, a drop to the facade across the curb, into a window
    p = poles[k]; top = [p[0], PO_H, p[2]]; entry = [p[0] + 6.0, 9.0, -21.0]
    drops.append({"to": "building", "x": p[0], "points": sag(top, entry, 0.3, 12) + [r1([p[0] + 6.0, 8.0, -24.0])],
                  "why": "a service drop into a building on the avenue: the current reaches every street, and goes into the buildings"})
world['grid'] = {"substation": SUB, "pylons": pylons, "pylonHeight": PY_H, "pylonBase": PY_BASE, "pylonMember": PY_MEMBER, "poles": poles, "poleHeight": PO_H, "drops": drops,
  "plant": {"hall": {"x": -690.0, "z": -465.0, "w": 40.0, "d": 240.0, "h": 36.0}, "why": "the power station's turbine hall, beside its four stacks (round 19 second review B8: brick, 36 m, so the station has a body)"},
  "why": "the electric grid (Hadi, Dec 21: one continuous flow, plant to grid posts to buildings to the instruments inside); built in Blender, followed by the current"}
# the current's paths: the trunk along the wires, then one branch per drop
trunk = [r1([-700.0, 30.0, -440.0]), r1([SUB[0], 30.0, SUB[2]])]   # round 19 third review (B8: the current began in mid-air beside a stack): it leaves the turbine hall itself, at the foot of the stacks, 6 m under its roof, and crosses to the substation at the same height before the line rises to the first tower
prev = trunk[-1]
for q in pylons:
    top = [q[0], PY_H - 2.0, q[2]]; trunk += sag(prev, top, 0 if prev is trunk[0] else 3.0, 6)[1:]; prev = top
first_pole = [poles[0][0], PO_H, poles[0][2]]; trunk += sag(prev, first_pole, 2.0, 6)[1:]; prev = first_pole
epaths = []
for d in drops:
    pole_i = min(range(len(poles)), key=lambda i: abs(poles[i][0] - d["points"][0][0]))
    line = list(trunk); pv = first_pole
    for q in poles[1:pole_i + 1]:
        top = [q[0], PO_H, q[2]]; line += sag(pv, top, 0.5, 8)[1:]; pv = top
    line += d["points"][1:]
    epaths.append({"points": line, "share": 4 if d["to"] == "shop" else 1, "why": "plant, pylons, street poles, " + d["why"]})
def plen(ps): return sum(math.dist(ps[i], ps[i + 1]) for i in range(len(ps) - 1))
_te0, _te1 = camsim.resolve("@power.electron"), camsim.resolve("@power.energy")
SPEED_E = 160.0
L_shop = plen(epaths[0]["points"])
electron = {"id": "electron", "count": 5200, "color": "#b9c9ea", "hot": "#e6eeff", "size": 0.9, "streak": 0.08, "maxStreak": 10.0,
  "gain": [[0, 0], ["@lang", 0], ["@lang:end", 0.25, "sine"], ["@power.electron", 0.25], ["@power.electron+0.4", 0.7, "sine"], ["@minds:end", 0.7], ["@begin.What", 0.3, "sine"]],
  "gain_why": "the current is always on (electricity is already in the city): faint from the end of the language line as the camera pulls back past the shop's drops, bright from 'the electron stream', through both eras, dimmer as the film turns back to 2017",
  "t0": round(_te0 - L_shop/SPEED_E - 2.0, 2), "near": [[0, [4.0, 9.0]]], "near_why": "the drops pass a few metres from the lens at the shop; motes nearer than 4-9 m fade",
  "start": {"kind": "ball", "center": r1([-700.0, 30.0, -440.0]), "radius": 1, "alpha": 0},
  "phases": [{"id": "current", "at": round(_te0 - L_shop/SPEED_E - 1.5, 2), "mode": "stream", "agents": [0, 5200], "paths": epaths, "lanes": 3, "radius": 0.35,
              "speed": SPEED_E, "slow": {"last": 8.0, "speed": 30.0}, "loop": True, "edge": 0.02, "arrive": 0.15, "alpha": 1,
              "speed_why": "160 m/s: the fastest thing in the film; it takes about %.0f s from the plant to a shop, so it starts flowing that long before it is seen, and the wires are full when it shows" % (L_shop/SPEED_E),
              "why": "the current runs on the wires only: out of the substation, along the high-voltage line on its four pylons, down to the first street pole, pole to pole along the avenue, and in by a service drop to a shop's machine or a building's room"}],
  "flock": {"k": 7, "cell": 9, "speed": [10, 15], "turn": 2.2, "separate": 30, "align": 2.6, "cohere": 0.1, "centroid": -0.01, "flat": 1.0, "bound": 0.8, "sep": 11.0, "why": "unused (the current only streams)"},
  "core": 0.3, "soft": 0.8,
  "why": "the electron stream (Hadi, Dec 21: one continuous flow): cold blue-white, the film's colour for electricity and the industrial era, on the grid's wires from the plant into the buildings"}
world['populations'] = [p for p in world['populations'] if p['id'] not in ('electron', 'eshop')] + [electron]
# round 19 second review B8 (1:10-1:22: "no plant body, no chimneys or smoke"): the station burns, so each of its four stacks breathes a
# slow plume: it leaves the top at 5 m/s, rises about 45 m and leans east with the evening wind (the sky's glow is in the west), widening
# as it goes (five strands a stack, fanning from 1 m to 14 m apart), soft and dim, the colour of the haze. Each plume stays in its own
# 70 m band, so no plume meets another. It is on while the old era is on screen and fades with it.
SMOKE_N = 900
spaths = []
for zs in (-360.0, -430.0, -500.0, -570.0):
    for k in range(5):
        f = (k - 2)/2.0
        spaths.append({"points": [r1(p) for p in ([-720.0, 141.0, zs + f*1.0], [-716.0, 160.0, zs + f*3.0], [-700.0, 178.0, zs + f*6.0], [-672.0, 190.0, zs + f*9.0], [-630.0, 198.0, zs + f*12.0], [-580.0, 203.0, zs + f*14.0])],
                       "why": "smoke from the stack at z %d: up out of its top, then leaning east with the wind" % zs})
for sp in spaths: sp["share"] = round(plen(sp["points"]), 1)
smoke = {"id": "smoke", "count": SMOKE_N, "color": "#8d8899", "hot": "#8d8899", "size": 3.2, "streak": 0.0, "maxStreak": 0.0,
  "gain": [[0, 0], ["@humanity.machines", 0], ["@humanity.machines+1.0", 0.14, "inout"], ["@minds:end", 0.14], ["@minds:end+2.0", 0.0, "inout"]],
  "gain_why": "on as the old district comes into the frame, off with the old era as the film turns back to 2017",
  "t0": 20.0, "start": {"kind": "ball", "center": [-720.0, 141.0, -465.0], "radius": 1, "alpha": 0},
  "phases": [{"id": "plume", "at": 20.5, "mode": "stream", "agents": [0, SMOKE_N], "paths": spaths, "lanes": 1, "radius": 6.0, "speed": 5.0, "loop": True, "edge": 0.2, "arrive": 0.5, "alpha": 1,
              "why": "a slow even plume from each stack (it started 50 s before it is first seen, so each plume is whole)"}],
  "flock": electron["flock"], "core": 0.0, "soft": 1.0,
  "why": "the power station's smoke: the stacks are chimneys of a working plant, the source of the electron stream"}
world['populations'] = [p for p in world['populations'] if p['id'] != 'smoke']   # round 19: tried and taken out (stills 76.5 s: motes in a stream drew each plume as a hard honey rope, not smoke); the stacks read as chimneys once their windows are gone

# round 19 third review (B8: "no smoke", the stacks read as slim towers): each stack breathes a soft plume (a plate drawn in code,
# tools/assets/smoke_plume.py): narrow and dense at the top, widening and thinning as it rises 115 m and leans east with the wind, in the
# haze's lilac grey. It is fogged like the city, faces the camera, and swells slowly (about 4% over 7 s) so it is never a still shape.
plates[:] = [p for p in plates if not p['id'].startswith('smoke')]
for _k, _zs in enumerate((-360.0, -430.0, -500.0, -570.0)):
    _c = [-720.0, round(141.0 + 0.46*120.0, 1), _zs]
    plates.append({"id": "smoke%d" % _k, "asset": "smoke_plume", "at": _c, "size": [80.0, 120.0], "billboard": True, "depthWrite": False, "alphaTest": 0.0,
                   "gain": 1.0, "fog": True, "order": -1,
                   "tracks": {"size": [[0, [80.0, 120.0]]] + [[round(20.0 + 3.5*m + 0.9*_k, 2), [80.0*(1.04 if m % 2 else 1.0), 120.0*(1.04 if m % 2 else 1.0)], "sine"] for m in range(1, 36)]},
                   "why": "smoke from the power station's stack at z %d: the stacks are chimneys of a working plant, the source of the current" % _zs})
world['plates'] = plates
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
print('grid: pylons', len(pylons), 'poles', len(poles), 'drops', len(drops), 'shop path %.0f m' % L_shop)

# ---------------- the rain: the month goes to work ----------------
# (plan/CHOREOGRAPHY-r19.md, grammar: rain = tokens going to work; Hadi, Dec 21: no streams converging on one place, no stray stream across).
# Every stream falls straight down from the cloud's flat base to one window, so all streams are parallel and none crosses another; the
# four shops get one each, down the stone pier to the window's left and in at its lower left corner (the electricity comes in over its
# right corner); the other streams fall onto the street faces of the buildings under the cloud, into one window each.
amber = next(p for p in world['populations'] if p['id'] == 'amber')
work = next(ph for ph in amber['phases'] if ph['id'] == 'work')
BASE_Y = round(R[1] + (0.2 - 2.75)*21.0 - 1.0, 1)
rp = []
# round 19 preview (r19/prev 40-55 s): ending at the shop windows, the four streams fell down the facade past the upper floors' jobs
# and swooped across the neighbouring glass. The rain now ends on the roofs: four streams onto the hero building's roof, one over each
# shop (the building takes the month's work in from above and its windows show the jobs), and one onto the roof of each building
# under the cloud. Every stream is a straight vertical line from the cloud's flat base to a roof, so none crosses glass, words or
# another stream; the electricity comes in at street level (the drops), the tokens from the sky.
HERO_TOP = 26.0; HERO_Z = -40.0
for x in SHOPX:
    rp.append({"points": [[round(x, 2), BASE_Y, HERO_Z], [round(x, 2), round(HERO_TOP + 6.0, 2), HERO_Z], [round(x, 2), round(HERO_TOP + 0.3, 2), HERO_Z]],
               "share": 4, "why": "the shop building: straight down from the cloud onto its roof, over the shop whose window shows the job"})
BOX = json.load(open('/home/claude/q4/r14/boxes.json'))
cand = []
for b in BOX:
    x, z, w, d, h = b[0], b[1], b[2], b[3], b[4]
    if abs(x - R[0]) < 150 and -175 < z + d/2 < -24 and h > 10 and not (740 < x < 810 and z > -70):
        cand.append([x, z, h])
cand.sort(key=lambda c: (round(c[1]/20), c[0]))
step = max(1, len(cand)//28)
for c in cand[::step][:28]:
    rp.append({"points": [[round(c[0], 1), BASE_Y, round(c[1], 1)], [round(c[0], 1), round(c[2] + 6.0, 1), round(c[1], 1)], [round(c[0], 1), round(c[2] + 0.3, 1), round(c[1], 1)]],
               "share": 1, "why": "a building under the cloud: straight down onto its roof"})
work['paths'] = rp
work['why'] = ("round 19: 'every token of it goes to work': the cloud rains: %d streams fall straight down from its flat base, each onto one roof "
               "(four of them onto the shops' building), each onto a roof, parallel, none crossing another; laminar, every mote keeps its lane" % len(rp))
work['path_why'] = "rain: straight down, source above destination; no stream bends across another (Hadi, Dec 21)"
work.pop('order', None); work['order'] = {"by": "axis", "axis": [0, -1, 0]}
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
print('rain streams', len(rp), 'from y', BASE_Y)

# ---------------- fewer lit windows (Hadi, Dec 21: "right now it just looks a sea of windows") ----------------
# every lit-window fraction the acts set is capped at 0.28 (round 18 went to 0.6 while the jobs spread over the city): the windows sit
# inside buildings with visible edges instead of making the picture
wi = world['city']['windows']
def cap(tr, m):
    if isinstance(tr, list): return [[k[0], min(k[1], m)] + k[2:] for k in tr]
    return min(tr, m) if isinstance(tr, (int, float)) else tr
wi['lit'] = cap(wi.get('lit', 0.16), 0.28)
if 'wave' in wi: wi['wave']['lit'] = cap(wi['wave']['lit'], 0.28)
wi['lit_cap_why'] = "round 19: at most 28% of windows lit at any time (round 18: up to 60%), so the city reads as buildings, not a sea of windows"
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)

# ---------------- the one camera: no cuts (Hadi, Dec 21: "if you can avoid every single cut in the video ... that's ideal") ----------------
# plan/CHOREOGRAPHY-r19.md section 5. Every cut the acts made (a 'hold' key) is replaced by a continuous move, and the moves between
# the acts' own framings are rebuilt: each is one orbit-dolly (distance changes geometrically, so the scene's apparent speed is even) with
# sine easing, timed so nothing moves faster than about 0.8 of its distance per second (grammar_v4.py checks it and prints 'fast:').
cam = world['camera']; T = camsim.resolve
def drop(lst, a, b):   # remove keys with a < t < b (film seconds)
    lst[:] = [k for k in lst if not (a < T(k[0]) < b)]
def key(lst, t, v, *e): lst.append([t, r1(v)] + list(e))
P_, G_ = cam['pos'], cam['target']
for lst in (P_, G_):
    lst[:] = [k for k in lst if not (len(k) > 2 and k[2] == 'hold')]   # no cuts anywhere
# 1. act 1 to act 2: descend with the rain from the two volumes to the first shop window (was a cut at 'a small job')
_P0, _G0, _ = camsim.camera(world); _pA, _gA = r1(_P0(T("@again.The"))), r1(_G0(T("@again.The")))   # where act 1 leaves the camera
drop(P_, T("@again.The") - 0.01, T("@search.back+0.1") + 0.01); drop(G_, T("@again.The") - 0.01, T("@search.back+0.1") + 0.01)
key(P_, "@again.The", _pA, "sine"); key(G_, "@again.The", _gA, "sine")
# the look reaches the first window 60% of the way through the descent, while the camera is still far from it, so the view turns while
# turning is slow (a turn's rate is the look's speed over its distance), and the last part is a straight dolly in
# round 19 review (0:38-0:43: 'every token of it goes to work' showed an empty dive to a grey wall; the rain fell above the frame): the look
# follows the rain down: it is on the shops' rain under the cloud as 'every token' is said, on its lower stretch over the roof as 'work'
# is said, and reaches the first window as the first tokens arrive ('a search')
key(G_, "@again.again#2", [872.0, 333.0, -90.0], "sine")   # round 19 second review N1 (0:38.0: the cube was cut by the frame's top while 'passing through again and again' was said): the look stays on the cube while the camera starts down, so the band's pass through it stays in the frame; the look follows the rain down after the line
key(G_, "@where.every", [775.0, 95.0, -40.0], "sine"); key(G_, "@where.work", [769.0, 26.0, -21.0], "sine")
key(P_, "@where.every", [776.0, 55.0, 45.0], "sine"); key(P_, "@where.work", [768.0, 18.0, 5.0], "sine")   # the camera comes down with the rain (85 m south of it, then 45 m, above the street), so the falling streams stay in the frame over the roofline
key(P_, "@search.back+0.3", [765.7, 6.35, -12.0], "sine", "dolly", [765.7, 6.0, -20.5]); key(G_, "@search.back+0.3", [765.7, 6.0, -20.5], "sine")
# (the act's own key at "@search.back+0.1" is a dolly about the first window: from the last act 1 key it carries the camera down in one arc)
# 2. act 2: from the last shop, back up the rain and out to the thesis wide (replaces the 1:06 swing and its fly-back)
a2 = T("@lang:end+0.45"); b2 = T("@minds:end") + 0.01
drop(P_, a2 + 0.01, b2 + 2.0); drop(G_, a2 + 0.01, b2 + 2.0)
# round 19 preview (r19/prev 58-71 s): pulling back only on 'And so humanity' left 'the electron stream' and 'the token stream' over a
# foggy close shot of a facade, and the wide held a single wire for 7 s with the plant off the left edge and the cloud cut at the right.
# Now the pull-back starts on 'One stream does all of this' and shows each stream as it is named: on 'the electron stream' the camera
# stands over the street looking west along the poles (the current running toward the shops and in at their windows); on 'the token
# stream' it has risen so the cloud's base and its rain onto the roofs share the frame with the street's wires; on 'And so humanity' it
# goes on out to the whole city, the plant on the left and the cloud on the right, and drifts slowly across it while the two eras are named
ST_P, ST_T = [775.0, 30.0, 15.0], [775.0, 11.0, -22.0]          # round 19 full render (63-65 s: the old place, south of the avenue, was inside a block): over the avenue, 37 m out, looking straight at the shop building: the pole line runs across the frame in front of it, the current flowing in from the left (the plant) and down each drop into a shop; no turn from the window
RN_P, RN_T = [850.0, 330.0, 600.0], [650.0, 160.0, -150.0]      # round 19 review B3 (1:04-1:07: the rain ran through both screen captions at the top left, and fell from a cloud still above the frame): risen and swung east, so the whole cloud (x 1140-1740 px, top 65 px), its rain onto the roofs and the street's wire share the right two thirds of the frame, and the captions' corner holds only city (searched by projection: tools-scratch rn_search)
# (round 19: the south wide of both eras, WIDE_P/WIDE_T, is replaced by the west view below)
key(P_, "@power.electron+0.8", ST_P, "glide", "dolly", [784.3, 6.0, -20.5]); key(G_, "@power.electron+0.8", ST_T, "sine")
_ta, _tb = a2, T("@power.electron+0.8"); key(G_, round(_ta + 0.45*(_tb - _ta), 3), [784.3, 6.0, -20.5], "sine")   # the look stays on the shop until the camera is back, then turns west along the street
key(P_, "@stream.intelligence:end+1.0", RN_P, "sine")   # round 19: a straight climb (an orbit-dolly about the roof dipped into the block south of the avenue), landing 1 s after the line so it keeps under 1 of its depth a second
key(G_, "@stream.intelligence:end+1.0", RN_T, "sine")   # round 19: lands after the line (the turn up to the cloud took 40 degrees a second when it landed on "intelligence")
key(G_, "@humanity.machines", RN_T, "sine")   # round 19 review B3: the look stays on the cloud and its rain through "And so humanity, with its machines" while the camera starts west, so the cloud is seen whole for about 2 s before the flight turns away
# round 19 review B8 (1:10-1:22: the plant was a white smudge cut by the left edge, no pylon readable, and the wide stood near-still for 8 s with
# 40% empty haze): on 'And so humanity ... at this scale' the camera flies west over the whole city, turning to look east, and lands on
# 'physical power' west of the old district, 650 m from the power station: the plant's four stacks stand large on the left (about 265 px),
# its line runs east into the city, the 2017 window sits right of centre and the cloud raining on today's city stands far off on the right
# (fully in frame): the industrial past in front, the cognitive era ahead, the film's left-to-right time line in one frame. It then pushes
# in slowly through 'cognitive power'. (searched by projection: tools-scratch frame_search; the window's place is where act 3 goes next)
WEST_P, WEST_T = [-1300.0, 400.0, 300.0], [-200.0, 60.0, -300.0]
key(P_, "@minds.physical:end", WEST_P, "sine"); key(G_, "@minds.physical:end", WEST_T, "sine")
key(P_, "@minds:end", add(WEST_P, [(WEST_T[i] - WEST_P[i])*0.15 for i in range(3)]), "sine"); key(G_, "@minds:end", WEST_T, "sine")
# 3. act 2 to act 3: from the wide, one orbit-dolly about the 2017 paper, west along the avenue (the trail back), down and through the 2017
#    window into the study, landing as the paper's title is said (was a cut to an aerial at 2019)
drop(P_, T("@minds:end") + 0.01, T("@begin.Need:end") - 0.01); drop(G_, T("@minds:end") + 0.01, T("@begin.Need:end") + 0.01)
key(G_, "@begin.Need:end+0.5", [-299.644, 5.718, -29.5], "sine")
# (round 19: from the west view the act's own landing key, an orbit-dolly about the paper, swings the camera round from west to south as it closes in, so it comes in through the window square on)
_ta, _tb = T("@minds:end"), T("@begin.Need:end+0.5"); key(G_, round(_ta + 0.6*(_tb - _ta), 3), [-299.644, 5.718, -29.5], "sine")   # the look is on the paper by 60% of the move, while the camera is still far
# 4. act 3 to act 4: the act's back-out from the desk through the window (named:end -> named:end+4.3) continues up and east over the river
# round 19 review B5 (1:56.70: backing out, the camera crossed the glass 2.7 m east of the window's middle, so the wall beside the
# window swept across half the frame in one frame): it now crosses the glass at x -298.3, 1 m inside the opening's east edge,
# then on out and up as before
_tw = T("@named:end"); _tb4 = T("@named:end+4.3"); _P4, _G4, _ = camsim.camera(world)
_tc = None; _tt = _tw
while _tt < _tb4:
    if _P4(_tt)[2] >= -17.5: _tc = _tt; break
    _tt += 1/120
if _tc is not None:   # a key 3 m outside the glass, on a straight line from the desk view that crosses the glass at x -298.3 (the opening is x -302.7 to -297.3), so the path bends only 45 degrees there and is passed through at speed
    key(P_, round(_tc, 3), [-299.5, 6.8, -17.5], "sine")
drop(P_, T("@named:end+4.3") + 0.01, 1e9); drop(G_, T("@named:end+4.3") + 0.01, 1e9)
key(P_, "@along.intuitive", [-60.0, 300.0, 380.0], "sine", "dolly"); key(G_, "@along.intuitive", [160.0, 9.0, -60.0], "sine")   # round 19: sine, not glide (the glide front-loaded the climb: 1.04 of its depth a second at 114.6 s)
# 5. the end: up into the cloud's base, where one token falls out of it toward the camera (was a cut back to the sky)
OPEN = add(R, [-40.0, -150.0, 380.0]); CB = [R[0] - 20.0, round(R[1] + (0.2 - 2.75)*21.0, 1), R[2] + 40.0]   # the same places as round3_act4.py
LT = add(OPEN, [(CB[i] - OPEN[i])*130.0/math.dist(CB, OPEN) for i in range(3)])
# round 19 preview (the swing from the avenue to the cloud turned at 76 degrees a second): first the look turns right and up to the
# token under the cloud while the camera only rises a little ('how to live through it'), then the camera dollies straight in along
# that look as the question begins, arriving at the opening's framing 2.6 s into it (under 0.8 of its depth a second)
key(G_, "@along:end+0.4", LT, "sine")   # (the position has no key here: it goes on in one dolly to the opening framing, so it never rests: tools/qa/stopstart_json.py)
key(P_, "@question.how+2.6", OPEN, "glide", "dolly", r1(LT)); key(G_, "@question.how+2.6", LT, "glide")
END = round(T("@question.meaning:end") + 4.0, 1)
key(P_, END, add(OPEN, [(LT[i] - OPEN[i])*0.25 for i in range(3)]), "sine", "dolly"); key(G_, END, LT, "sine")
P_.sort(key=lambda k: T(k[0])); G_.sort(key=lambda k: T(k[0]))
# no stop-start (Hadi, Dec 21): every key where the move goes on in the same direction is passed through at speed (tools/author/camsmooth.py)
import camsmooth
# (the act 2 window walk keeps its rests: each comes where the truck along the row turns into a slow push at a window, while its words are written)
_G2, _nG = camsmooth.smooth(G_); _Tg, _ = camsim.track(_G2); _P2, _nP = camsmooth.smooth(P_, _Tg)
G_[:] = _G2; P_[:] = _P2
cam['smooth_why'] = ("round 19: the engine eases each segment between two keys on its own, so with 'sine' the camera came to rest at every key, even mid-move "
  "(move, stop, move). Keys where the move continues within 60 degrees are now passed through at matched speed: %d look keys and %d position keys "
  "(those segments are written as one key a frame, sampled from a cubic Hermite easing); keys where a move ends or reverses keep their rest" % (_nG, _nP))
print('camera smooth: continuing keys, look', _nG, 'position', _nP)
cam['why'] = ("round 19: one camera, one continuous move from the first frame to the last, with no cuts (Hadi, Dec 21). It starts under the token "
  "cloud, pulls back as the cloud lights, goes under it for the tokens, wide for the growth, down to the windows people write from and up to "
  "the two volumes; descends with the rain to the shop windows and walks them; pulls back up the rain to the whole city (the plant and the "
  "cloud, the two sources); travels west along the avenue, back in time, down through the 2017 window into the study; backs out of the same "
  "window and rises east over the river of years; and rises to the cloud's base, where one token falls out of it toward the camera. "
  "Every move is one orbit-dolly or eased glide timed to the words.")
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
# the year counter of act 3 follows the camera's new path (its distance to the paper, on a log scale) from the wide to the window
a3 = json.load(open(ROOT + 'units/a3.json'))
Pc, _ = camsim.camera(world)[0], None
PAPER = [-299.644, 5.718, -29.5]
t0c, t1c = T("@minds:end"), T("@begin.seventeen")
d0, d1 = math.dist(Pc(t0c), PAPER), math.dist(Pc(t1c), PAPER)
def yr(t): return round(2017 + 9.0*max(0.0, math.log(max(math.dist(Pc(t), PAPER), d1)/d1))/math.log(d0/d1), 3)
for n in a3['children']:
    if n.get('id') == 'yearc':
        n['tracks']['value'] = [[0, 2026], [round(t0c, 3), 2026]] + [[round(t0c + (t1c - t0c)*i/16, 3), yr(t0c + (t1c - t0c)*i/16), "linear"] for i in range(1, 17)]
        n['in'] = {"at": "@minds:end+0.9", "dur": "quick", "preset": "fade"}   # round 19 third preview (81 s): at +0.3 it sat on the fading "cognitive power"
json.dump(a3, open(ROOT + 'units/a3.json', 'w'), indent=1, ensure_ascii=False)
print('camera: pos keys', len(P_), 'target keys', len(G_), 'end', END)
