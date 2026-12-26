"""Plain-Python proof for kit/arrow_layer.py (KIT-BUILD-ARROWS-GRID). Run: python3 kit/test_arrow_layer.py
Every known-bad must be refused BY NAME; the filled fixture uses the reviewed U3-HUB-HEIGHT values (hub
(0.1,-0.58,0.1442), tray floor 0.083, boat shaft 0.018 -> head 0.153 x 0.1224) and fixture lengths/angles
(spec fill supplies the real ones)."""
import copy, json, math, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# project root: kit/.. normally; the work copy (work/arrow-layer/kit) and mutant copies set SZ_ROOT
ROOT = os.environ.get('SZ_ROOT') or os.path.dirname(HERE)
if not os.path.isdir(os.path.join(ROOT, 'unit3-build')):
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
assert os.path.isdir(os.path.join(ROOT, 'unit3-build', 'spec')), ('project root not found', ROOT)
sys.path.insert(0, HERE)
sys.path.append(os.path.join(ROOT, 'kit'))
import arrow_layer as AL  # noqa: E402

RES = []


def ok(name, cond, info=''):
    RES.append((name, bool(cond), info))
    print('%s %s %s' % ('PASS' if cond else 'FAIL', name, info if not cond else ''))


def refused(name, fn, *words):
    try:
        fn()
    except (AL.LayerError, ValueError, AssertionError) as e:
        m = str(e)
        ok(name, all(w.lower() in m.lower() for w in words), 'message %r lacks %r' % (m[:200], words))
        return
    ok(name, False, 'not refused')


HUB = list(json.load(open(os.path.join(ROOT, 'unit3-build', 'spec-hub-fill.json')))['hub']['point'])   # read, never hard-coded
BOATS = ['canoe', 'carrack', 'coracle', 'galleon', 'houseboat', 'hovercraft', 'kayak', 'longship', 'runabout',
         'speedboat', 'trireme', 'yacht']


def fixture():
    items, boats = [], []
    for i, b in enumerate(BOATS):
        L = 0.45 + 0.03 * i
        items.append({'id': b, 'shaft_d': 0.018, 'length': L, 'surface_z': 0.083, 'clearance': 0.0,
                      'head': 'standard', 'sizing': 'world', 'overlap': None})
        boats.append({'boat': b, 'angle_deg': 30.0 * i, 'length': L})
    arrows = {'map_arrows': {'defaults': {'seat': {'surface': 'tray', 'surface_z': 0.083, 'hub_z': 0.1442}},
                             'items': items},
              'history_axis': [
                  {'id': 'B023 EARLIER', 'shaft_d': 0.018, 'length': 0.852, 'surface_z': 0.083, 'clearance': 0.0,
                   'head': 'standard', 'sizing': 'world', 'overlap': None},
                  {'id': 'B023 RECENT', 'shaft_d': 0.018, 'length': 0.852, 'surface_z': 0.083, 'clearance': 0.0,
                   'head': 'standard', 'sizing': 'world', 'overlap': None}],
              'history_axis_placement': {'B023 EARLIER': {'start': [0.1, -0.497], 'end': [0.1, 0.355]},
                                         'B023 RECENT': {'start': [0.1, -0.663], 'end': [0.1, -1.515]},
                                         'z': 'axis z computed by plan_arrow'}}
    sets = {'grid': {'asset': 'kit/assets/grid.blend', 'instance': {
        'name': 'Grid \u2022 size and history', 'origin': list(HUB), 'size': 0.6, 'appear': 98, 'leave': 4084,
        'pulses': [400, 1200]}}}
    return {'arrows': arrows, 'boats_map': {'boats': boats}, 'sets': sets,
            'leaders': {'items': [{'id': 'Leader thread | carrack', 'from': {'obj': 'Boat | carrack', 'local': [0, 0, 0.1]},
                                   'to': {'obj': 'Word | carrack', 'local': [0, 0, 0]}, 'radius': 0.005,
                                   'shadow': False, 'enter': {'frame': 1900, 'frames': 12, 'mode': 'fade'}}]}}


def write(fx):
    d = tempfile.mkdtemp(prefix='arrowlayer-')
    for k, v in fx.items():
        if v is not None:
            json.dump(v, open(os.path.join(d, k + '.json'), 'w'))
    return d


def plan_of(mut=None):
    fx = fixture()
    if mut:
        mut(fx)
    return AL.plan_layer(write(fx))


# ---- live specs
u3 = os.path.join(ROOT, 'unit3-build', 'spec')
try:            # live spec is being filled by U3-SPEC-FILL: while incomplete it must be refused by a NAMED LayerError, never crash/pass
    AL.plan_layer(u3)
    ok('live U3 spec plans (spec fill complete)', True)
    print('INFO live U3 spec: plans')
except AL.LayerError as e:
    ok('live U3 spec refused by a named LayerError while incomplete', True)
    print('INFO live U3 spec refused:', str(e)[:300])
for u in ('unit1-build/spec', 'unit2-build/spec'):
    p = os.path.join(ROOT, u)
    if os.path.isdir(p):
        ok('%s: no arrows layer -> no-op (plan None)' % u, AL.plan_layer(p) is None)

# ---- filled fixture
P = plan_of()
maps = [a for a in P['arrows'] if a['kind'] == 'map']
hist = [a for a in P['arrows'] if a['kind'] == 'history']
ok('fixture: 12 boat arrows + 2 history rods', len(maps) == 12 and len(hist) == 2)
ok('every boat arrow axis z == hub z (from spec-hub-fill)', all(abs(a['axis_z'] - 0.1442) < 1e-9 for a in maps))
ok('every boat arrow tail == hub', all(math.dist(a['tail'], HUB) < 1e-12 for a in maps))
ok('boat head = kit standard 0.153 x 0.1224', all(abs(a['head_len'] - 0.153) < 1e-9 and abs(a['head_base_d'] - 0.1224) < 1e-9 for a in maps))
ok('history rods (shaft 0.018) ride the hub height', all(abs(a['axis_z'] - HUB[2]) < 1e-9 for a in hist))
def k_hist028(fx):
    for h in fx['arrows']['history_axis']: h['shaft_d'] = 0.028
refused('KB history rod own seat (v6 rod d 0.028 -> axis 0.1782) refused', lambda: plan_of(k_hist028), 'B023 EARLIER', 'same hub height')
ok('all 14 arrows share one axis z == hub z', len({round(a['axis_z'], 9) for a in P['arrows']}) == 1)
ok('object names: Shaft | <boat> for boats, Rod | for history (G9 regex ^Shaft \\| boat arrows only)',
   all(a['names']['shaft'] == 'Shaft | ' + a['id'] for a in maps) and all(a['names']['shaft'].startswith('Rod | ') for a in hist))
ok('direction = story angle (yacht 330 deg)', math.isclose(math.degrees(math.atan2(maps[-1]['dir'][1], maps[-1]['dir'][0])) % 360, 330, abs_tol=1e-9))

# ---- known-bads refused by name
def k_head_literal(fx): fx['arrows']['map_arrows']['items'][0]['head'] = {'len': 0.268, 'base': 0.24}
refused('KB v6-size head as spec literal', lambda: plan_of(k_head_literal), 'canoe', 'head must be "standard"')

def k_perarrow(fx): fx['arrows']['map_arrows']['items'][3]['clearance'] = 0.01
refused('KB per-arrow hub height (galleon +0.01)', lambda: plan_of(k_perarrow), 'galleon', 'per-arrow hub height')

def k_grid_up(fx): fx['sets']['grid']['instance']['origin'][2] = 0.1442 + 0.06
refused('KB grid 0.06 above hub (hub_z copy catches it)', lambda: plan_of(k_grid_up), 'grid not at the hub')
def k_grid_up2(fx): k_grid_up(fx); del fx['arrows']['map_arrows']['defaults']['seat']['hub_z']
refused('KB grid 0.06 above hub, no hub_z copy (arrow axis != grid origin)', lambda: plan_of(k_grid_up2), 'per-arrow hub height')

def k_hubz(fx): fx['arrows']['map_arrows']['defaults']['seat']['hub_z'] = 0.086
refused('KB hub_z copy disagrees with grid origin (v6 0.086)', lambda: plan_of(k_hubz), 'grid not at the hub')

def k_nooverlap(fx): del fx['arrows']['map_arrows']['items'][5]['overlap']
refused('KB missing overlap key', lambda: plan_of(k_nooverlap), 'hovercraft', 'overlap')

def k_badspell(fx): fx['arrows']['map_arrows']['items'][5]['overlap_factor'] = 0.9
refused('KB misspelt overlap key', lambda: plan_of(k_badspell), 'hovercraft', 'unknown')

def k_camera(fx): fx['arrows']['map_arrows']['items'][2]['sizing'] = 'camera'
refused('KB camera sizing', lambda: plan_of(k_camera), 'coracle', 'world')

def k_sink(fx): fx['arrows']['map_arrows']['items'][1]['clearance'] = -0.01
refused('KB sinking head (negative clearance)', lambda: plan_of(k_sink), 'carrack', 'clearance')

def k_todo(fx): fx['arrows']['map_arrows']['items'][0]['length'] = 'TODO_DUMP:x'
refused('KB TODO left in an item', lambda: plan_of(k_todo), 'not filled')

def k_dup(fx): fx['arrows']['map_arrows']['items'].append(copy.deepcopy(fx['arrows']['map_arrows']['items'][0]))
refused('KB duplicate arrow id', lambda: plan_of(k_dup), 'canoe', 'duplicate')

def k_len(fx): fx['boats_map']['boats'][0]['length'] = 0.9
refused('KB two different lengths (boats_map vs arrow)', lambda: plan_of(k_len), 'canoe', 'one length')

def k_noboat(fx): fx['boats_map']['boats'].pop(0)
refused('KB arrow without story angle', lambda: plan_of(k_noboat), 'canoe', 'boats_map')

def k_extra(fx): fx['boats_map']['boats'].append({'boat': 'raft', 'angle_deg': 5, 'length': 0.5})
refused('KB story boat without arrow', lambda: plan_of(k_extra), 'raft')

def k_histz(fx): fx['arrows']['history_axis_placement']['B023 EARLIER']['start'] = [0.1, -0.497, 0.107]
refused('KB history rod literal z (v6 0.107)', lambda: plan_of(k_histz), 'B023 EARLIER', 'literal')

def k_histlen(fx): fx['arrows']['history_axis_placement']['B023 RECENT']['end'] = [0.1, -1.4]
refused('KB history rod length mismatch', lambda: plan_of(k_histlen), 'B023 RECENT', 'spec length')

def shrinks(fx):
    for it in fx['arrows']['map_arrows']['items']:
        f = {'canoe': 0.826, 'kayak': 0.826, 'houseboat': 0.627, 'speedboat': 0.627}.get(it['id'])
        if f:
            it['overlap'] = {'factor': f, 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'static'}
            it['clearance'] = 0.1224 / 2 * (1 - f)
Psh = plan_of(shrinks)
ok('declared shrinks canoe/kayak x0.826, houseboat/speedboat x0.627 (static) seat at the hub; hovercraft/yacht unshrunk',
   all(abs(a['axis_z'] - HUB[2]) < 1e-9 for a in Psh['arrows']) and
   all(abs(a['head_len'] - 0.153 * {'canoe': 0.826, 'kayak': 0.826, 'houseboat': 0.627, 'speedboat': 0.627}.get(a['id'], 1.0)) < 1e-9
       for a in Psh['arrows'] if a['kind'] == 'map'))
ok('shrunk arrows pass geometry + gate entry point', all(not AL.geometry_problems(a, AL.world_points(a, 'shaft'), AL.world_points(a, 'head')) for a in Psh['arrows']))
def k_hubfill(fx): fx['sets']['grid']['instance']['origin'] = [0.1, -0.58, 0.1442 + 1e-3]; del fx['arrows']['map_arrows']['defaults']['seat']['hub_z']
def plan_in_unit(mut):
    fx = fixture(); mut(fx)
    root = tempfile.mkdtemp(prefix='al-unit-'); sd = os.path.join(root, 'spec'); os.makedirs(sd)
    for k, v in fx.items():
        json.dump(v, open(os.path.join(sd, k + '.json'), 'w'))
    json.dump({'hub': {'point': HUB}}, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    return AL.plan_layer(sd)
ok('spec dir next to spec-hub-fill.json with equal origin plans', plan_in_unit(lambda fx: None) is not None)
refused('KB grid origin != spec-hub-fill hub.point refused by name', lambda: plan_in_unit(k_hubfill), 'spec-hub-fill.json', 'reviewed hub')

def k_rect(fx): fx['sets']['grid']['instance']['size'] = [2.976, 1.69]
refused('KB v6 grid [w, h] rectangle size refused (kit grid has one scale)', lambda: plan_of(k_rect), 'ONE scale')
def k_nogrid(fx): fx['sets'] = {}
refused('KB arrows without grid/hub', lambda: plan_of(k_nogrid), 'no grid')

def k_gridkey(fx): fx['sets']['grid']['instance']['scale'] = 2
refused('KB unknown grid key', lambda: plan_of(k_gridkey), 'unknown key')

def k_leadtodo(fx): fx['leaders']['items'][0]['from']['obj'] = 'TODO_DUMP:x'
refused('KB leader TODO', lambda: plan_of(k_leadtodo), 'leaders', 'not filled')

def k_noarrows_leaders(fx): fx['arrows'] = None; fx['sets'] = None; fx['boats_map'] = None
refused('KB leaders without arrows layer', lambda: plan_of(k_noarrows_leaders), 'leaders.json without arrows.json')

# ---- overlap coverage: static shrink needs its declared clearance; episode builds standard
def m_static(fx, clear):
    it = fx['arrows']['map_arrows']['items'][4]   # houseboat
    it['overlap'] = {'factor': 0.612, 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'static'}
    it['clearance'] = clear
r_full = 0.1224 / 2
refused('static x0.612 with clearance 0 -> head lower, refused as per-arrow height',
        lambda: plan_of(lambda fx: m_static(fx, 0.0)), 'houseboat', 'per-arrow hub height')
Ps = plan_of(lambda fx: m_static(fx, r_full * (1 - 0.612)))
hb = [a for a in Ps['arrows'] if a['id'] == 'houseboat'][0]
ok('static x0.612 + clearance r(1-f) seats at hub, head 0.612 x standard',
   abs(hb['axis_z'] - 0.1442) < 1e-9 and abs(hb['head_len'] - 0.153 * 0.612) < 1e-9)
def m_episode(fx):
    fx['arrows']['map_arrows']['items'][0]['overlap'] = {'factor': 0.904, 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'episode'}
Pe = plan_of(m_episode)
ok('episode overlap builds the standard head at rest (shrink judged by world_sizing)',
   abs([a for a in Pe['arrows'] if a['id'] == 'canoe'][0]['head_len'] - 0.153) < 1e-9)
def m_thin(fx):
    it = fx['arrows']['map_arrows']['items'][9]
    it['overlap'] = {'factor': 0.612, 'mode': 'thinner', 'source': 'world_overlap', 'timing': 'static'}
    it['clearance'] = r_full * (1 - 0.612)
Pt = plan_of(m_thin)
sp = [a for a in Pt['arrows'] if a['id'] == 'speedboat'][0]
ok('thinner static: length standard, base x0.612', abs(sp['head_len'] - 0.153) < 1e-9 and abs(sp['head_base_d'] - 0.1224 * 0.612) < 1e-9)

# ---- geometry: built world verts vs plan, judged by the gate's ONE entry point (arrow_pair.check_unit_arrows)
for a in P['arrows']:
    sw, hw = AL.world_points(a, 'shaft'), AL.world_points(a, 'head')
    if AL.geometry_problems(a, sw, hw):
        ok('geometry of plan passes its own check: ' + a['id'], False, AL.geometry_problems(a, sw, hw)); break
else:
    ok('every planned arrow (14) passes geometry + arrow_pair.check_unit_arrows on measured records', True)
a = maps[0]
hw = AL.world_points(a, 'head')
cx = [sum(c[i] for c in hw[:-1]) / 16 for i in range(3)]
def scaled(k):
    tip = hw[-1]
    return [tuple(tip[i] + (h[i] - tip[i]) * k for i in range(3)) for h in hw]
v6 = scaled(0.8264)
bad = AL.geometry_problems(a, AL.world_points(a, 'shaft'), v6)
ok('KB v6-size head (x0.8264 about tip) built -> verify fails by name', bad and 'canoe head' in bad[0], bad)
# gate judge alone on the measured v6 head (geometry tolerance bypassed): names head length + base
seat, world = AL.gate_records(a, AL.world_points(a, 'shaft'), v6, 2000)
g = AL._P.check_unit_arrows([a['spec']], [seat], [world])
ok('gate entry point names the v6 head (head length/base)', any('head length' in x for x in g) and any('head base' in x or 'settled head' in x for x in g), g)
sunk = [(x, y, z - 0.024) for x, y, z in hw]
seat, world = AL.gate_records(a, AL.world_points(a, 'shaft'), sunk, 2000)
g = AL._P.check_unit_arrows([a['spec']], [seat], [world])
ok('KB head dipped 0.024 (v6 dip) -> gate entry point names the dip', any('dips' in x for x in g), g)
ok('KB head dipped -> verify fails', bool(AL.geometry_problems(a, AL.world_points(a, 'shaft'), sunk)))
seat, world = AL.gate_records(a, AL.world_points(a, 'shaft'), hw, 2000)
bad_spec = dict(a['spec'], shaft_d=0.014)
g = AL.geometry_problems(a, AL.world_points(a, 'shaft'), hw, spec_entry=bad_spec)
ok('KB spec entry disagrees with the built arrow (shaft_d 0.014) -> gate entry point names the binding', any('shaft_d' in x for x in g), g)
ok('measured records of the plan pass the gate entry point', AL._P.check_unit_arrows([a['spec']], [seat], [world]) == [])
ok('shaft ends exactly at head base (no overlap/gap)', math.dist(AL.world_points(a, 'shaft')[16], cx) <= a['shaft_d'] / 2 + 1e-9
   and abs(math.dist(AL.world_points(a, 'shaft')[16], cx) - a['shaft_d'] / 2) < 1e-9)

# ---- anim.json keys on the rig (v6 grammar)
def K(f, v): return {'co': [f, v]}
def chs(aid='canoe', x1=None, extra=()):
    p = [q for q in P['arrows'] if q['id'] == aid][0]
    x1 = AL.shaft_len(p) if x1 is None else x1
    out = [{'owner': 'Vector | ' + aid, 'path': 'scale', 'index': i, 'keys': [K(1889, 0.0), K(1891, 1.0)]} for i in range(3)]
    out += [{'owner': 'Length | ' + aid, 'path': 'scale', 'index': 0, 'keys': [K(1889, 0.004), K(1916, x1)]},
            {'owner': 'Head | ' + aid, 'path': 'location', 'index': 0, 'keys': [K(1889, 0.004), K(1916, x1)]}]
    out += [{'owner': 'Head | ' + aid, 'path': 'scale', 'index': i, 'keys': [K(1889, 0.0), K(1895, 1.0)]} for i in range(3)]
    return out + list(extra)
ok('anim: plan-derived draw-on keys pass', AL.anim_problems(P, chs()) == [], AL.anim_problems(P, chs()))
b = AL.anim_problems(P, [dict(c, keys=[K(1889, 0.004), K(1916, 0.919)]) if c['owner'].startswith(('Length', 'Head')) and c['path'] != 'scale' or c['owner'].startswith('Length') else c for c in chs()])
ok('KB anim: v6 settled length 0.919/0.914 refused by name', any('canoe' in x and 'plan rest' in x for x in b), b)
c2 = chs(); c2[4] = dict(c2[4], keys=[K(1889, 0.004), K(1916, AL.shaft_len(maps[0]) - 0.005)])
ok('KB anim: head off the shaft end refused', any('head off the shaft end' in x or 'plan rest' in x for x in AL.anim_problems(P, c2)))
b = AL.anim_problems(P, chs(extra=[{'owner': 'Vector | canoe', 'path': 'location', 'index': 2, 'keys': [K(1, 0.124)]}]))
ok('KB anim: root location keyed (per-arrow height via keys) refused', any('location' in x and 'tail fixed' in x for x in b), b)
b = AL.anim_problems(P, chs(extra=[{'owner': 'Arrowhead | canoe', 'path': 'scale', 'index': 0, 'keys': [K(1, 0.8264)]}]))
ok('KB anim: scale keys on the cone mesh refused', any('Arrowhead | canoe' in x for x in b), b)
ang = math.atan2(maps[9]['dir'][1], maps[9]['dir'][0])
ep = [{'owner': 'Vector | speedboat', 'path': 'rotation_euler', 'index': 2, 'keys': [K(3704, ang), K(3770, ang + 0.41), K(3849, ang)]},
      {'owner': 'Vector | speedboat', 'path': 'rotation_euler', 'index': 0, 'keys': [K(3704, 0.0), K(3849, 0.0)]}]
x1s = AL.shaft_len(maps[9])
ep += [{'owner': 'Length | speedboat', 'path': 'scale', 'index': 0, 'keys': [K(2559, 0.004), K(2565, x1s), K(3770, x1s + 0.137), K(3849, x1s)]},
       {'owner': 'Head | speedboat', 'path': 'location', 'index': 0, 'keys': [K(2559, 0.004), K(2565, x1s), K(3770, x1s + 0.137), K(3849, x1s)]}]
ok('anim: speedboat heading/length episode returning to story values passes', AL.anim_problems(P, ep) == [], AL.anim_problems(P, ep))
ep2 = [dict(e, keys=e['keys'][:-1]) if e['path'] == 'rotation_euler' and e['index'] == 2 else e for e in ep]
ok('KB anim: episode not returning to the story heading refused', any('last heading' in x for x in AL.anim_problems(P, ep2)))
ep3 = ep + [{'owner': 'Vector | speedboat', 'path': 'rotation_euler', 'index': 1, 'keys': [K(3704, 0.0), K(3770, 0.1)]}]
ok('KB anim: tilt off world Z refused', any('off the world Z axis' in x for x in AL.anim_problems(P, ep3)))
hx = [{'owner': 'History vector | B023 EARLIER', 'path': 'scale', 'index': i, 'keys': [K(450, 0.0), K(453, 1.0), K(545, 1.0), K(556, 0.0)]} for i in range(3)]
ok('anim: history rod exit to 0 after holding rest passes', AL.anim_problems(P, hx) == [], AL.anim_problems(P, hx))
hx2 = [dict(h, keys=[K(450, 0.0), K(453, 0.9), K(556, 0.0)]) for h in hx]
ok('KB anim: exit without ever holding rest refused', bool(AL.anim_problems(P, hx2)))
c3 = chs(); x1c = AL.shaft_len(maps[0])
c3[3] = dict(c3[3], keys=[K(1889, 0.004), K(1900, 0.5), K(1916, x1c)]); c3[4] = dict(c3[4], keys=[K(1889, 0.004), K(1900, 0.45), K(1916, x1c)])
ok('KB anim: head lags the shaft end mid draw-on (both settle right) refused', any('head off the shaft end at f1900' in x for x in AL.anim_problems(P, c3)), AL.anim_problems(P, c3))
ok('KB anim: Length keys without Head keys refused', any('detach' in x for x in AL.anim_problems(P, [chs()[3]])))


# ---- grid: hub, kit occurrence, verify
occ = AL.grid_occurrence(P)
import grid_asset as G  # noqa: E402
ok('kit grid occurrence: origin == hub, world axes, constant scale every frame',
   G.check_occurrences([occ], {AL.HUB_NAME: tuple(HUB)}, range(98, 4085, 7)) == [])
gm = G.build_mesh_data()
ok('kit master grid lines lie exactly in the hub plane (mesh z == 0)', all(v[2] == 0.0 for v in gm['verts']))
I = [[1, 0, 0, HUB[0]], [0, 1, 0, HUB[1]], [0, 0, 1, HUB[2]], [0, 0, 0, 1]]
Gm = [[0.6, 0, 0, HUB[0]], [0, 0.6, 0, HUB[1]], [0, 0, 0.6, HUB[2]], [0, 0, 0, 1]]
ok('verify_grid passes hub + grid at hub', AL.verify_grid(P, I, Gm) == [])
up = copy.deepcopy(Gm); up[2][3] += 0.06
ok('KB grid 0.06 above hub -> verify_grid fails by name', any('grid origin' in s for s in AL.verify_grid(P, I, up)))
v6g = copy.deepcopy(Gm); v6g[2][3] = 0.086
ok('KB v6 grid z 0.086 (0.058 below hub) -> verify_grid fails', any('grid origin' in s for s in AL.verify_grid(P, I, v6g)))
c, s_ = math.cos(0.1), math.sin(0.1)
rot = [[c, -s_, 0, HUB[0]], [s_, c, 0, HUB[1]], [0, 0, 1, HUB[2]], [0, 0, 0, 1]]
ok('KB rotated hub -> verify_grid fails', any('hub rotation' in x for x in AL.verify_grid(P, rot, Gm)))
mir = copy.deepcopy(Gm); mir[0][0] = -0.6
ok('KB mirrored grid (det<0) -> verify_grid fails', any('grid rotation' in x for x in AL.verify_grid(P, I, mir)))
shear = copy.deepcopy(Gm); shear[0][1] = 0.05
ok('KB sheared grid -> verify_grid fails', any('grid rotation' in x for x in AL.verify_grid(P, I, shear)))


# ---- fake bpy: build + collision + evaluated verify
class _Coll(list):
    def link(self, o): self.append(o)
    @property
    def objects(self): return self


class _Mesh:
    def __init__(s, n): s.name, s.v, s.materials = n, [], []
    def from_pydata(s, v, e, f): s.v = [tuple(x) for x in v]


class _Cons(list):
    def new(s, t):
        c = type('C', (), {})(); c.type = t; s.append(c); return c


class _Obj(dict):
    def __init__(s, n, data):
        super().__init__(); s.name, s.data, s.parent = n, data, None
        s.location = (0, 0, 0); s.rotation_euler = (0, 0, 0); s.scale = (1, 1, 1); s.rotation_mode = 'XYZ'
        s.constraints = _Cons(); s.visible_shadow = True
    def world(s, p):
        x, y, z = p
        o = s
        while o is not None:
            x, y, z = x * o.scale[0], y * o.scale[1], z * o.scale[2]
            rz = o.rotation_euler[2]; c_, s_ = math.cos(rz), math.sin(rz)
            x, y = c_ * x - s_ * y, s_ * x + c_ * y
            x, y, z = x + o.location[0], y + o.location[1], z + o.location[2]
            o = o.parent
        return (x, y, z)


class _Objs(dict):
    def new(s, n, data): o = _Obj(n, data); s[n] = o; return o
    def get(s, n): return dict.get(s, n)
    def __iter__(s): return iter(list(s.values()))


class _Meshes:
    def new(s, n): return _Mesh(n)


class FakeBpy:
    class data:
        objects = _Objs(); meshes = _Meshes()


coll = _Coll()
made = AL.build_arrows(FakeBpy, P, coll)
ev = {aid: ([m['shaft'].world(v) for v in m['shaft'].data.v], [m['head'].world(v) for v in m['head'].data.v]) for aid, m in made.items()}
ok('fake build: 14 rigs built, verify_arrows passes (rest pose)', AL.verify_arrows(P, ev) == [] and len(made) == 14, AL.verify_arrows(P, ev)[:3])
ok('rig roots scale 1, rotation about Z only; Length scale y,z == 1 (radius never scaled)',
   all(m['root'].scale == (1.0, 1.0, 1.0) and m['root'].rotation_euler[:2] == (0.0, 0.0) and m['length'].scale[1:] == (1.0, 1.0) for m in made.values()))
ok('rig names: Vector/Length/Shaft/Head/Arrowhead | boat', set(made['canoe']['root'].name.split(' | ')[:1]) == {'Vector'} and made['canoe']['headpivot'].name == 'Head | canoe')
ev2 = dict(ev); sw, hw_ = ev2['kayak']; ev2['kayak'] = (sw, [(x, y, z + 1e-3) for x, y, z in hw_])
ok('KB built head moved 1 mm -> verify_arrows fails', any('kayak head' in x for x in AL.verify_arrows(P, ev2)))
ev3 = dict(ev); ev3.pop('yacht')
ok('KB arrow missing from build -> verify_arrows fails', any('planned' in x for x in AL.verify_arrows(P, ev3)))
ok('KB empty evidence -> verify_arrows fails', AL.verify_arrows(P, {}) != [])
FakeBpy.data.objects = _Objs(); FakeBpy.data.objects.new('Shaft | canoe', _Mesh('x'))
refused('KB v6 arrow already in the shot (name collision) refused', lambda: AL.build_arrows(FakeBpy, P, _Coll()), 'canoe', 'already in the shot')
FakeBpy.data.objects = _Objs()
g = FakeBpy.data.objects.new('Grid \u2022 divisions', None); ax = FakeBpy.data.objects.new('Size axis', _Mesh('a')); ax.parent = g
FakeBpy.data.objects.new('Size axis.001', _Mesh('b'))
ok('v6 grid objects (root + children) detected by name', AL.v6_grid_carried(FakeBpy) == ['Grid \u2022 divisions', 'Size axis'], AL.v6_grid_carried(FakeBpy))
FakeBpy.data.objects = _Objs()
FakeBpy.data.objects.new('Boat | carrack', None); FakeBpy.data.objects.new('Word | carrack', None)
got = []
lead = AL.build_leaders(FakeBpy, P, _Coll(), fade=lambda line, req: got.append(req))
ln = lead[0][1]
ok('leader built by kit leader_rig: Copy Location + Stretch To, no parent, shadow off, fade request',
   [c.type for c in ln.constraints] == ['COPY_LOCATION', 'STRETCH_TO'] and ln.parent is None and ln.visible_shadow is False
   and got == [{'frame': 1900, 'frames': 12, 'mode': 'fade'}])
FakeBpy.data.objects = _Objs()
refused('KB leader end object missing refused by name', lambda: AL.build_leaders(FakeBpy, P, _Coll(), fade=lambda *a: None), 'Leader thread | carrack', 'not found')

n_fail = sum(1 for r in RES if not r[1])
print('ARROW LAYER TESTS %s %d/%d' % ('PASS' if not n_fail else 'FAIL', len(RES) - n_fail, len(RES)))
sys.exit(1 if n_fail else 0)
