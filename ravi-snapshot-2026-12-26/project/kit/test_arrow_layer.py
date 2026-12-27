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
def MAT(b):
    """v6 material grammar (dump-v6 material slots): per-boat line, canoe/hovercraft honey heads, speedboat 24 sheen bands."""
    head = 'Map | %s | head honey W4b' % b if b in ('canoe', 'hovercraft') else 'Map | %s | line' % b
    if b == 'speedboat':
        return {'shaft': ['Map | speedboat | line | sheen shaft %02d' % k for k in range(1, 25)],
                'head': 'Map | speedboat | line | sheen head'}
    return {'shaft': 'Map | %s | line' % b, 'head': head}
AXIS_MAT = {'shaft': 'Inlay | #132B39', 'head': 'Inlay | #132B39'}
BOATS = ['canoe', 'carrack', 'coracle', 'galleon', 'houseboat', 'hovercraft', 'kayak', 'longship', 'runabout',
         'speedboat', 'trireme', 'yacht']


def fixture():
    items, boats = [], []
    for i, b in enumerate(BOATS):
        L = 0.45 + 0.03 * i
        items.append({'id': b, 'shaft_d': 0.018, 'length': L, 'surface_z': 0.083, 'clearance': 0.0,
                      'head': 'standard', 'sizing': 'world', 'overlap': None, 'material': MAT(b)})
        boats.append({'boat': b, 'angle_deg': 30.0 * i, 'length': L})
    arrows = {'map_arrows': {'defaults': {'seat': {'surface': 'tray', 'surface_z': 0.083, 'hub_z': 0.1442}},
                             'items': items},
              'history_axis': [
                  {'id': 'B023 EARLIER', 'shaft_d': 0.018, 'length': 0.852, 'surface_z': 0.083, 'clearance': 0.0,
                   'head': 'standard', 'sizing': 'world', 'overlap': None, 'material': dict(AXIS_MAT)},
                  {'id': 'B023 RECENT', 'shaft_d': 0.018, 'length': 0.852, 'surface_z': 0.083, 'clearance': 0.0,
                   'head': 'standard', 'sizing': 'world', 'overlap': None, 'material': dict(AXIS_MAT)}],
              'history_axis_placement': {'B023 EARLIER': {'start': [0.1, -0.497], 'end': [0.1, 0.355]},
                                         'B023 RECENT': {'start': [0.1, -0.663], 'end': [0.1, -1.515]}}}
    sets = {'grid': {'asset': 'kit/assets/grid.blend', 'instance': {
        'name': 'Grid \u2022 size and history', 'origin': list(HUB), 'size': 0.6, 'appear': 98, 'leave': 4084,
        'pulses': [400, 1200], 'z_axis': False,
        'z_axis_reason': 'fixture: the story has not introduced the Z axis'}}}
    return {'arrows': arrows, 'boats_map': {'boats': boats}, 'sets': sets,
            'leaders': {'defaults': {'shadow': False, 'constraint': 'STRETCH_TO', 'keys': 'none'},
                        'print': {'id': 'B033 photo print'},
                        'items': [{'id': 'Leader thread | carrack', 'from': {'obj': 'Boat | carrack', 'local': [0, 0, 0.1]},
                                   'to': {'obj': 'Word | carrack', 'local': [0, 0, 0]}, 'radius': 0.005,
                                   'shadow': False, 'enter': {'frame': 1900, 'frames': 12, 'mode': 'fade'},
                                   'material': 'Map | carrack | line'}],
                        'more_items': [{'id': 'Leader | galleon', 'from': {'obj': 'B022 | Pin galleon', 'local': [0, 0, 0]},
                                        'to': {'obj': 'Word | galleon', 'local': [0, 0, 0]}, 'radius': 0.005,
                                        'shadow': False, 'enter': {'frame': 203, 'frames': 6, 'mode': 'fade'},
                                        'material': 'Inlay | #9C3D23'}]}}


def write(fx, root, hub_fill=True):
    """<root>/spec/*.json plus, like a real unit, <root>/spec-hub-fill.json beside the spec dir (finding 4: required).
    root is the caller's TemporaryDirectory: the scratch deletes itself, success or refusal."""
    d = os.path.join(root, 'spec'); os.makedirs(d)
    for k, v in fx.items():
        if v is not None:
            json.dump(v, open(os.path.join(d, k + '.json'), 'w'))
    if hub_fill:
        json.dump({'hub': {'point': HUB}}, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    return d


def plan_written(fx, hub_fill=True):
    with tempfile.TemporaryDirectory(prefix='arrowlayer-') as root:
        return AL.plan_layer(write(fx, root, hub_fill=hub_fill))


def plan_of(mut=None):
    fx = fixture()
    if mut:
        mut(fx)
    with tempfile.TemporaryDirectory(prefix='arrowlayer-') as root:
        return AL.plan_layer(write(fx, root))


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
def plan_fill_at(mut, z):          # the fill moved WITH the grid, so the hub_z copy / arrow-axis paths are the ones exercised
    fx = fixture(); mut(fx)
    with tempfile.TemporaryDirectory(prefix='arrowlayer-') as root:
        d = write(fx, root, hub_fill=False)
        json.dump({'hub': {'point': [HUB[0], HUB[1], z]}}, open(os.path.join(os.path.dirname(d), 'spec-hub-fill.json'), 'w'))
        return AL.plan_layer(d)
refused('KB grid 0.06 above hub (hub_z copy catches it)', lambda: plan_fill_at(k_grid_up, 0.1442 + 0.06), 'grid not at the hub')
def k_grid_up2(fx): k_grid_up(fx); del fx['arrows']['map_arrows']['defaults']['seat']['hub_z']
refused('KB grid 0.06 above hub, no hub_z copy (arrow axis != grid origin)', lambda: plan_fill_at(k_grid_up2, 0.1442 + 0.06), 'per-arrow hub height')
refused('KB grid 0.06 above hub, fill at the reviewed hub -> fill catches it', lambda: plan_of(k_grid_up), 'reviewed hub')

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
    with tempfile.TemporaryDirectory(prefix='al-unit-') as root:
        sd = os.path.join(root, 'spec'); os.makedirs(sd)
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
NS = AL.SEGMENTS
cx = [sum(c[i] for c in hw[:NS]) / NS for i in range(3)]
def scaled(k):
    tip = hw[NS]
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
ok('shaft ends exactly at head base (no overlap/gap)', math.dist(AL.world_points(a, 'shaft')[NS], cx) <= a['shaft_d'] / 2 + 1e-9
   and abs(math.dist(AL.world_points(a, 'shaft')[NS], cx) - a['shaft_d'] / 2) < 1e-9)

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


class _Poly:
    def __init__(s): s.material_index, s.use_smooth = 0, False


class _Mesh:
    def __init__(s, n): s.name, s.v, s.materials, s.polygons = n, [], [], []
    def from_pydata(s, v, e, f): s.v = [tuple(x) for x in v]; s.polygons = [_Poly() for _ in f]


class _Mat:
    def __init__(s, n, lib=None): s.name, s.library = n, lib


def all_mats(P):
    names = {n for p in P['arrows'] for n in p['material']['shaft'] + [p['material']['head']]}
    return [_Mat(n) for n in sorted(names | {it['material'] for it in P['leaders']})]


class _Cons(list):
    def new(s, t):
        c = type('C', (), {})(); c.type = t; s.append(c); return c


class _Obj(dict):
    def __init__(s, n, data):
        super().__init__(); s.name, s.data, s.parent = n, data, None
        s.location = (0, 0, 0); s.rotation_euler = (0, 0, 0); s.scale = (1, 1, 1); s.rotation_mode = 'XYZ'
        s.constraints = _Cons(); s.visible_shadow = True; s.library = None   # build_leaders keeps only local objects (U3-GEN-BUILD)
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
        objects = _Objs(); meshes = _Meshes(); materials = []


coll = _Coll()
FakeBpy.data.materials = all_mats(P)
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
for nm in ('Boat | carrack', 'Word | carrack', 'B022 | Pin galleon', 'Word | galleon'):
    FakeBpy.data.objects.new(nm, None)
got = []
lead = AL.build_leaders(FakeBpy, P, _Coll(), fade=lambda line, req: got.append((line.name, list(m.name for m in line.data.materials), req)))
ln = lead[0][1]
ok('leader built by kit leader_rig: Copy Location + Stretch To, no parent, shadow off, fade request',
   [c.type for c in ln.constraints] == ['COPY_LOCATION', 'STRETCH_TO'] and ln.parent is None and ln.visible_shadow is False
   and got[0][2] == {'frame': 1900, 'frames': 12, 'mode': 'fade'})
ok('leaders.more_items built through the same leader path (galleon leader, finding 1)',
   [r[0] for r in lead] == ['Leader thread | carrack', 'Leader | galleon'] and got[1][2] == {'frame': 203, 'frames': 6, 'mode': 'fade'})
ok('leader material assigned BEFORE the fade request (fade acts on it)',
   got[0][1] == ['Map | carrack | line'] and got[1][1] == ['Inlay | #9C3D23'])
ok('verify_leader_looks passes the built leaders', AL.verify_leader_looks(P, lead) == [], AL.verify_leader_looks(P, lead))
b = AL.verify_leader_looks(P, lead[:1])
ok('KB filled more_items leader missing from the build -> verify fails by name', any('Leader | galleon' in x and 'built 0' in x for x in b), b)
ln.data.materials.clear()
ok('KB leader built without its material -> verify fails by name', any('Leader thread | carrack' in x and 'materials' in x for x in AL.verify_leader_looks(P, lead)))
FakeBpy.data.objects = _Objs()
refused('KB leader end object missing refused by name', lambda: AL.build_leaders(FakeBpy, P, _Coll(), fade=lambda *a: None), 'Leader thread | carrack', 'not found')

# ==== KIT-BUILD-ARROWS-GRID-2: review findings (REV-KIT-BUILD-ARROWS-GRID) ====
import arrows as KA  # noqa: E402
ok('SEGMENTS == kit/arrows.SEGMENTS_3D (kit 3D arrow standard, 24)', AL.SEGMENTS == KA.SEGMENTS_3D == 24)

# -- finding 2: material route
def k_nomat(fx): del fx['arrows']['map_arrows']['items'][2]['material']
refused('KB boat arrow without material refused by name', lambda: plan_of(k_nomat), 'coracle', 'material missing')
def k_nomat_h(fx): del fx['arrows']['history_axis'][1]['material']
refused('KB history rod without material refused by name', lambda: plan_of(k_nomat_h), 'B023 RECENT', 'material missing')
def k_matnull(fx): fx['arrows']['map_arrows']['items'][0]['material'] = None
refused('KB material null (the mat=None route) refused', lambda: plan_of(k_matnull), 'canoe', 'material missing')
def k_matstr(fx): fx['arrows']['map_arrows']['items'][0]['material'] = 'Map | canoe | line'
refused('KB material as bare string (one shape only) refused', lambda: plan_of(k_matstr), 'canoe', '{shaft, head}')
def k_matcol(fx): fx['arrows']['map_arrows']['items'][0]['material']['colour'] = [1, 0, 0]
refused('KB unknown material key (colour) refused', lambda: plan_of(k_matcol), 'canoe', 'unknown')
def k_matnohead(fx): del fx['arrows']['map_arrows']['items'][0]['material']['head']
refused('KB material without head refused', lambda: plan_of(k_matnohead), 'canoe', 'missing')
def k_matempty(fx): fx['arrows']['map_arrows']['items'][0]['material']['shaft'] = []
refused('KB empty band list refused', lambda: plan_of(k_matempty), 'canoe', 'empty')
def k_matblank(fx): fx['arrows']['map_arrows']['items'][0]['material']['head'] = ' '
refused('KB blank material name refused', lambda: plan_of(k_matblank), 'canoe', 'non-empty string')
def k_matdup(fx): fx['arrows']['map_arrows']['items'][9]['material']['shaft'][3] = 'Map | speedboat | line | sheen shaft 01'
refused('KB repeated band names refused', lambda: plan_of(k_matdup), 'speedboat', 'repeat')
def k_matshare(fx): fx['arrows']['map_arrows']['items'][1]['material']['shaft'] = 'Map | canoe | line'
refused('KB two boats sharing a material refused (emphasis would leak)', lambda: plan_of(k_matshare), 'Map | canoe | line', 'shared')
def k_axisonboat(fx): fx['arrows']['map_arrows']['items'][1]['material']['head'] = 'Inlay | #132B39'
refused('KB reserved axis colour on a boat arrow refused', lambda: plan_of(k_axisonboat), 'reserved history-axis', 'carrack')
def k_mattodo(fx): fx['arrows']['map_arrows']['items'][0]['material']['head'] = 'TODO_DUMP:head mat'
refused('KB material still TODO refused', lambda: plan_of(k_mattodo), 'not filled')
sb = [a for a in P['arrows'] if a['id'] == 'speedboat'][0]
v_, f_ = AL.shaft_mesh(sb)
ok('speedboat 24 sheen bands -> 25 rings x 24 sides, 24x24 side quads + 2 caps', len(v_) == 25 * 24 and len(f_) == 24 * 24 + 2)
mats_, idx_, sm_ = AL.mesh_look(sb, 'shaft')
ok('band k (tail->head) -> slot k', idx_[:24] == [0] * 24 and idx_[24 * 23:24 * 24] == [23] * 24 and mats_[0].endswith('01') and mats_[23].endswith('24'))
ok('speedboat banded shaft still equals plan geometry (gate entry point)', AL.geometry_problems(sb, AL.world_points(sb, 'shaft'), AL.world_points(sb, 'head')) == [])
ok('banded shaft ring spacing equal (band b at x=b/24 of shaft length)',
   all(abs(v_[b * 24][0] - b / 24.0) < 1e-12 for b in range(25)))

FakeBpy.data.objects = _Objs(); FakeBpy.data.materials = all_mats(P)
made2 = AL.build_arrows(FakeBpy, P, _Coll())
ok('fake build: every shaft/head carries its declared materials, bands and kit shading', AL.verify_looks(P, made2) == [], AL.verify_looks(P, made2)[:3])
cs = made2['canoe']
ok('canoe: shaft "Map | canoe | line", head honey (two declared materials)',
   [m.name for m in cs['shaft'].data.materials] == ['Map | canoe | line'] and [m.name for m in cs['head'].data.materials] == ['Map | canoe | head honey W4b'])
hv, hf = AL.head_mesh(maps[0])
ok('head cone: separate base-cap ring + centre (kit cone_mesh_data grammar; smooth side never shares cap verts)',
   len(hv) == 2 * 24 + 2 and all(max(f) <= 24 for f in hf[:24]) and all(min(f) >= 25 for f in hf[24:]))
ok('head: 24 smooth sides + 24 flat cap faces; shaft: sides smooth, 2 caps flat',
   [q.use_smooth for q in cs['head'].data.polygons] == [True] * 24 + [False] * 24
   and [q.use_smooth for q in cs['shaft'].data.polygons] == [True] * 24 + [False] * 2)
cs['shaft'].data.materials.clear()
ok('KB built shaft with no material (mat=None build) -> verify_looks fails by name', any('canoe shaft: materials' in x for x in AL.verify_looks(P, made2)))
for q in cs['head'].data.polygons: q.use_smooth = False
ok('KB flat-faceted head -> verify_looks fails (shading)', any('canoe head: shading' in x for x in AL.verify_looks(P, made2)))
made2['speedboat']['shaft'].data.polygons[30].material_index = 0
ok('KB band material index scrambled -> verify_looks fails', any('speedboat shaft: per-face material index' in x for x in AL.verify_looks(P, made2)))
ok('KB empty build evidence -> verify_looks fails', AL.verify_looks(P, {}) != [])
ok('grid-only plan (no arrows planned, none built) -> verify_looks passes (U6 crude fault 2)',
   AL.verify_looks(dict(P, arrows=[]), {}) == [])
ok('KB built but not planned -> verify_looks fails by name',
   any('built but not planned' in x for x in AL.verify_looks(dict(P, arrows=[]), made2)))

# 16-segment flat facets (the round-1 build) must fail
import importlib.util  # noqa: E402
spec_ = importlib.util.spec_from_file_location('al16', os.path.join(HERE, 'arrow_layer.py'))
AL16 = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(AL16); AL16.SEGMENTS = 16
a16 = maps[1]
b16 = AL.geometry_problems(a16, AL16.world_points(a16, 'shaft'), AL16.world_points(a16, 'head'))
ok('KB 16-segment arrow geometry -> verify fails by name (vert count)', any('verts vs plan' in x for x in b16), b16)
f16 = ([a16['material']['head']], [0] * 17, [False] * 17)
ok('KB 16-seg flat cone look (round-1: 16 sides + cap, no smooth) -> look_problems fails',
   bool(AL.look_problems(a16, 'head', *f16)))

FakeBpy.data.objects = _Objs(); FakeBpy.data.materials = [m for m in all_mats(P) if m.name != 'Map | yacht | line']
refused('KB declared material not in the shot -> refused by name before anything is built',
        lambda: AL.build_arrows(FakeBpy, P, _Coll()), 'yacht', 'not in the shot')
ok('refused build left the shot untouched (0 objects)', len(FakeBpy.data.objects) == 0)
FakeBpy.data.materials = all_mats(P) + [_Mat('Map | kayak | line', lib='other.blend')]
refused('KB ambiguous material (two datablocks one name) refused', lambda: AL.build_arrows(FakeBpy, P, _Coll()), 'kayak', 'ambiguous')
FakeBpy.data.objects = _Objs(); FakeBpy.data.materials = [m for m in all_mats(P) if m.name != 'Inlay | #9C3D23']
for nm in ('Boat | carrack', 'Word | carrack', 'B022 | Pin galleon', 'Word | galleon'):
    FakeBpy.data.objects.new(nm, None)
pp = AL.preflight_problems(FakeBpy, P)
ok('preflight names a missing leader material', any('Leader | galleon' in x and 'not in the shot' in x for x in pp), pp)
FakeBpy.data.materials = all_mats(P); FakeBpy.data.objects = _Objs()
for nm in ('Boat | carrack', 'Word | carrack', 'Word | galleon'):
    FakeBpy.data.objects.new(nm, None)
pp = AL.preflight_problems(FakeBpy, P)
ok('preflight names a missing leader end (B022 | Pin galleon) before building', any("'B022 | Pin galleon'" in x for x in pp), pp)
def k_lead_arrowend(fx): fx['leaders']['items'][0]['from']['obj'] = 'Head | carrack'
FakeBpy.data.objects = _Objs()
for nm in ('Word | carrack', 'B022 | Pin galleon', 'Word | galleon'):
    FakeBpy.data.objects.new(nm, None)
ok('preflight accepts a leader end this layer builds (Head | carrack)', AL.preflight_problems(FakeBpy, plan_of(k_lead_arrowend)) == [])

# -- finding 1: leaders lists
def k_lcolour(fx): fx['leaders']['more_items'][0]['colour'] = [0.33, 0.05, 0.02]
refused('KB leader colour (no build route) refused by name, not dropped', lambda: plan_of(k_lcolour), 'Leader | galleon', 'colour')
def k_lnomat(fx): del fx['leaders']['items'][0]['material']
refused('KB leader without material refused', lambda: plan_of(k_lnomat), 'Leader thread | carrack', 'material missing')
def k_lkey(fx): fx['leaders']['extra_items'] = [dict(fx['leaders']['items'][0], id='x')]
refused('KB unknown leaders list (extra_items) refused, never dropped', lambda: plan_of(k_lkey), 'extra_items')
def k_ldup(fx): fx['leaders']['more_items'][0]['id'] = 'Leader thread | carrack'
refused('KB duplicate leader id across items/more_items refused', lambda: plan_of(k_ldup), 'duplicate')
def k_lmtodo(fx): fx['leaders']['more_items'][0]['to']['obj'] = 'TODO_DUMP:x'
refused('KB more_items TODO refused', lambda: plan_of(k_lmtodo), 'more_items', 'not filled')
def k_lmnotlist(fx): fx['leaders']['more_items'] = {'id': 'Leader | galleon'}
refused('KB more_items not a list refused', lambda: plan_of(k_lmnotlist), 'more_items', 'list')
def k_ldef(fx): fx['leaders']['defaults']['shadow'] = True
refused('KB leader defaults the rig cannot honour (shadow on) refused', lambda: plan_of(k_ldef), 'defaults')
ok('plan carries items + more_items (2 leaders)', [it['id'] for it in P['leaders']] == ['Leader thread | carrack', 'Leader | galleon'])
# ---- U4-KIT-LEADER-EXIT: optional leader exit accepted by the plan, carried to the fade step, bad values refused
def k_lexit(fx): fx['leaders']['items'][0]['exit'] = {'frame': 1920, 'frames': 14, 'mode': 'fade'}
PX = plan_of(k_lexit)
ok('EXIT leader item key accepted by plan_leaders (LEADER_ITEM_KEYS)', PX['leaders'][0].get('exit') == {'frame': 1920, 'frames': 14, 'mode': 'fade'})
_saved_objs = FakeBpy.data.objects
FakeBpy.data.objects = _Objs()
for nm in ('Boat | carrack', 'Word | carrack', 'B022 | Pin galleon', 'Word | galleon'):
    FakeBpy.data.objects.new(nm, None)
gotx = []
AL.build_leaders(FakeBpy, PX, _Coll(), fade=lambda line, req: gotx.append((line.name, req)))
ok('EXIT reaches the fade step for that leader only; the other leader request is unchanged',
   gotx[0][1] == {'frame': 1900, 'frames': 12, 'mode': 'fade', 'exit': {'frame': 1920, 'frames': 14, 'mode': 'fade'}}
   and gotx[1][1] == {'frame': 203, 'frames': 6, 'mode': 'fade'}, gotx)
def k_lexit0(fx): fx['leaders']['items'][0]['exit'] = {'frame': 1920, 'frames': 0}
refused('KB leader exit frames 0 refused by name at build (validate before any build)',
        lambda: AL.build_leaders(FakeBpy, plan_of(k_lexit0), _Coll(), fade=lambda *a: None), 'Leader thread | carrack', 'exit.frames')
def k_lexits(fx): fx['leaders']['items'][0]['exit'] = {'frame': 1920, 'frames': '14'}
refused('KB leader exit frames non-number refused by name at build',
        lambda: AL.build_leaders(FakeBpy, plan_of(k_lexits), _Coll(), fade=lambda *a: None), 'Leader thread | carrack', 'exit.frames')
FakeBpy.data.objects = _saved_objs

# -- other declared lists the layer reads (same class)
def k_plextra(fx): fx['arrows']['history_axis_placement']['B023 OLDER'] = {'start': [0, 0], 'end': [0, 1]}
refused('KB placement with no history arrow refused', lambda: plan_of(k_plextra), 'B023 OLDER', 'nothing would build')
def k_akey(fx): fx['arrows']['history_axes'] = []
refused('KB unknown arrows.json key refused', lambda: plan_of(k_akey), 'history_axes')
def k_mkey(fx): fx['arrows']['map_arrows']['more_items'] = []
refused('KB unknown map_arrows key refused', lambda: plan_of(k_mkey), 'more_items')
def k_eptodo(fx): fx['arrows']['overlap_episodes'] = 'TODO_DUMP:keep a shrink only where...'
refused('KB overlap_episodes still TODO refused', lambda: plan_of(k_eptodo), 'overlap_episodes', 'not filled')
# TODO owner is data (U3-OVERLAP-EPISODES-OWNER): refusal names the declared live owner,
# never a job hard-coded in the kit (the old text named superseded U3-SPEC-FILL)
def k_epowner(fx): fx['arrows']['overlap_episodes'] = 'TODO_DUMP:decide; owner LOCK-U3'
refused('KB overlap_episodes TODO names marker-declared owner', lambda: plan_of(k_epowner),
        'overlap_episodes', 'owner LOCK-U3')
def k_epnoowner(fx): fx['arrows']['overlap_episodes'] = 'TODO_DUMP:decide'
refused('KB overlap_episodes TODO with no owner names the gap', lambda: plan_of(k_epnoowner),
        'overlap_episodes', 'no owner declared')
def k_epbadowner(fx): fx['arrows']['overlap_episodes'] = 'TODO_DUMP:decide; owner lock-u3'
refused('KB overlap_episodes malformed owner declaration refused', lambda: plan_of(k_epbadowner),
        'overlap_episodes', 'not a job id')
def plan_manifest(manifest):
    fx = fixture(); fx['arrows']['overlap_episodes'] = 'TODO_DUMP:decide'
    with tempfile.TemporaryDirectory(prefix='arrowlayer-') as root:
        d = write(fx, root)
        open(os.path.join(d, 'TODO-FILL.tsv'), 'w').write(manifest)
        return AL.plan_layer(d)
refused('KB overlap_episodes TODO names manifest owner',
        lambda: plan_manifest('arrows.json.overlap_episodes\tdecide\tLOCK-U3\n'),
        'overlap_episodes', 'owner LOCK-U3')
refused('KB manifest malformed owner refused by name',
        lambda: plan_manifest('arrows.json.overlap_episodes\tdecide\tlock-u3\n'),
        'TODO-FILL', 'owner')
refused('KB manifest conflicting owners refused by name',
        lambda: plan_manifest('arrows.json.overlap_episodes\tdecide\tLOCK-U3\n'
                              'arrows.json.overlap_episodes\tdecide\tU4-GEN-INPUTS\n'),
        'TODO-FILL', 'conflicting')
def k_epbad(fx): fx['arrows']['overlap_episodes'] = [{'id': 'canoe', 'first': 30, 'last': 79}]
refused('KB episode naming an arrow without episode timing refused', lambda: plan_of(k_epbad), 'canoe', 'episode')
def k_epok(fx): m_episode(fx); fx['arrows']['overlap_episodes'] = [{'id': 'canoe', 'first': 30, 'last': 79}]
ok('episode list naming an episode-timed arrow plans', plan_of(k_epok) is not None)
def k_dsz(fx): fx['arrows']['map_arrows']['defaults']['seat']['surface_z'] = 0.086
refused('KB defaults.seat.surface_z (v6 0.086) disagrees with items refused', lambda: plan_of(k_dsz), 'one tray floor')
def k_dkey(fx): fx['arrows']['map_arrows']['defaults']['seat']['hub'] = 1
refused('KB unknown defaults.seat key refused', lambda: plan_of(k_dkey), 'unknown')

# -- finding 3: grid scale
ns = [[0.6, 0, 0, HUB[0]], [0, 0.3, 0, HUB[1]], [0, 0, 1.2, HUB[2]], [0, 0, 0, 1]]
ok('KB non-uniform grid scale 0.6/0.3/1.2 at the hub -> verify_grid fails by name', any('grid scale' in x for x in AL.verify_grid(P, I, ns)), AL.verify_grid(P, I, ns))
u7 = [[0.7, 0, 0, HUB[0]], [0, 0.7, 0, HUB[1]], [0, 0, 0.7, HUB[2]], [0, 0, 0, 1]]
ok('KB uniform grid scale 0.7 != planned size 0.6 -> verify_grid fails', any('grid scale' in x for x in AL.verify_grid(P, I, u7)))
hs = [[2, 0, 0, HUB[0]], [0, 2, 0, HUB[1]], [0, 0, 2, HUB[2]], [0, 0, 0, 1]]
ok('KB scaled hub -> verify_grid fails', any('hub rotation/scale' in x for x in AL.verify_grid(P, hs, Gm)))
# Story order (Hadi, Dec 26 2026 01:02 "We haven't started the z axis"): Z axis is a per-grid declaration
def k_noz(fx): del fx['sets']['grid']['instance']['z_axis']
refused('KB grid z_axis missing refused (no kit default decides the Z axis)', lambda: plan_of(k_noz), 'z_axis', 'true or false')
def k_zstr(fx): fx['sets']['grid']['instance']['z_axis'] = 'no'
refused('KB grid z_axis non-bool refused', lambda: plan_of(k_zstr), 'z_axis', 'true or false')
def k_nozr(fx): del fx['sets']['grid']['instance']['z_axis_reason']
refused('KB grid z_axis_reason missing refused', lambda: plan_of(k_nozr), 'z_axis_reason')
ok('grid z_axis false reaches the kit Occurrence (no spindle built)', AL.grid_occurrence(plan_of(lambda fx: None)).z_axis is False)
def k_zon(fx): fx['sets']['grid']['instance']['z_axis'] = True
ok('grid z_axis true reaches the kit Occurrence (spindle variant)', AL.grid_occurrence(plan_of(k_zon)).z_axis is True)
def k_gap(fx): fx['sets']['grid']['instance']['appear'] = 5000
refused('KB grid appear after leave refused', lambda: plan_of(k_gap), 'appear', 'before leave')
def k_gpulse(fx): fx['sets']['grid']['instance']['pulses'] = [4090]
refused('KB grid pulse outside the event refused at plan time', lambda: plan_of(k_gpulse), 'kit grid event rules')
def k_glevel(fx): fx['sets']['grid']['instance']['level'] = 1.5
refused('KB grid level > 1 refused', lambda: plan_of(k_glevel), 'level')

# -- finding 4: hub fill required when arrows are declared
def k_shift(fx):
    fx['sets']['grid']['instance']['origin'] = [HUB[0], HUB[1], HUB[2] + 0.01]
    del fx['arrows']['map_arrows']['defaults']['seat']['hub_z']
    for it in fx['arrows']['map_arrows']['items'] + fx['arrows']['history_axis']:
        it['clearance'] = it.get('clearance', 0.0) + 0.01
refused('KB hub shifted +0.01 with arrows re-seated and NO spec-hub-fill.json -> refused by name',
        lambda: plan_written((lambda f: (k_shift(f), f)[1])(fixture()), hub_fill=False), 'spec-hub-fill.json missing')
refused('KB arrows declared, fill absent (unshifted) -> still refused', lambda: plan_written(fixture(), hub_fill=False), 'spec-hub-fill.json missing')
refused('KB same shift WITH the fill -> refused (grid not at the reviewed hub)', lambda: plan_of(k_shift), 'reviewed hub')
ok('no arrows.json and no fill (Unit 1/2 shape) -> no-op', plan_written({'sets': {}}, hub_fill=False) is None)

# -- KIT-ARROW-LAYER-HARDEN: verify/audit corners (NaN matrices, silently dropped spec values)
for nm, m, which in [('hub NaN scale', I, 'hub'), ('grid NaN scale', Gm, 'grid')]:
    bad_m = copy.deepcopy(m); bad_m[0][0] = float('nan')
    h_m, g_m = (bad_m, Gm) if which == 'hub' else (I, bad_m)
    ok('KB verify_grid %s -> fails by name' % nm,
       any(which in x and 'finite' in x for x in AL.verify_grid(P, h_m, g_m)), AL.verify_grid(P, h_m, g_m))
nan_o = copy.deepcopy(I); nan_o[1][3] = float('nan')
ok('KB verify_grid hub NaN origin -> fails by name',
   any('hub' in x and 'finite' in x for x in AL.verify_grid(P, nan_o, Gm)))
inf_g = copy.deepcopy(Gm); inf_g[0][1] = float('inf')
ok('KB verify_grid grid inf entry -> fails by name',
   any('grid' in x and 'finite' in x for x in AL.verify_grid(P, I, inf_g)))
bool_h = copy.deepcopy(I); bool_h[0][1] = True
ok('KB verify_grid hub bool entry -> fails by name',
   any('hub' in x and 'finite' in x for x in AL.verify_grid(P, bool_h, Gm)))
str_g = copy.deepcopy(Gm); str_g[1][0] = 'x'
ok('KB verify_grid grid string entry -> fails by name, no crash',
   any('grid' in x and 'finite' in x for x in AL.verify_grid(P, I, str_g)))
ok('KB verify_grid short hub matrix -> fails by name, no crash',
   any('hub' in x and 'finite' in x for x in AL.verify_grid(P, [[1, 0]], Gm)))
def k_lkeys(fx): fx['leaders']['defaults']['keys'] = ['scale']
refused('KB leaders.defaults.keys list refused', lambda: plan_of(k_lkeys), 'defaults.keys')
def k_lkeys2(fx): fx['leaders']['defaults']['keys'] = 'scale keys on every leader'
refused('KB leaders.defaults.keys other prose refused', lambda: plan_of(k_lkeys2), 'defaults.keys')
def k_lkeys3(fx): fx['leaders']['defaults']['keys'] = 'none (assert refuses scale keys)'
ok('leaders.defaults.keys "none (reason)" plans', plan_of(k_lkeys3) is not None)
def k_surf(fx): fx['arrows']['map_arrows']['defaults']['seat']['surface'] = 'floor'
refused('KB defaults.seat.surface other name refused', lambda: plan_of(k_surf), 'seat.surface')
def k_surf2(fx): fx['arrows']['map_arrows']['defaults']['seat']['surface'] = ['tray']
refused('KB defaults.seat.surface list refused', lambda: plan_of(k_surf2), 'seat.surface')
def k_boatkey(fx): fx['boats_map']['boats'][0]['colour'] = 'red'
refused('KB boats_map row extra key refused', lambda: plan_of(k_boatkey), 'boats_map', 'colour')
def k_placekey(fx): fx['arrows']['history_axis_placement']['B023 EARLIER']['z'] = 9
refused('KB history_axis_placement entry extra key refused', lambda: plan_of(k_placekey), 'history_axis_placement')
def k_docitems(fx): fx['arrows']['patterns'] = [{'id': 'extra arrow'}]
refused('KB arrows patterns list of items refused', lambda: plan_of(k_docitems), 'patterns', 'prose')
def k_docitems2(fx): fx['leaders']['rules'] = [{'id': 'x'}]
refused('KB leaders rules list of items refused', lambda: plan_of(k_docitems2), 'rules', 'prose')
def k_docstr(fx): fx['arrows']['patterns'] = ['P1', 'P2']
ok('documentation list of strings plans', plan_of(k_docstr) is not None)


# ---- bend passage (U5-ARCS-DASHES): arcs/dashes/glow/mean plans + hostile shapes
BHUBS = {'Hub | local': (0.0, 0.0, 0.0), 'Hub | distant': (1.0, 1.0, -1.0)}
def bend_fixture():
    tip = {'id': 'canoe', 'shaft_d': 0.002, 'material': {'shaft': 'M', 'head': 'M'},
           'hub_spans': [[1, 300, 'Hub | distant']],
           'tip_keys': {c: [{'co': [1, v], 'ipo': 'CONSTANT'}] for c, v in zip('xyz', (0.1, 0.0, 0.05))},
           'drawn_runs': [[1, 100], [200, 300]]}
    arrows = {'tip_arrows': {'items': [tip]},
              'arcs': {'items': [{'id': 'canoe', 'from_hub': 'Hub | distant', 'control_hub': 'Hub | local',
                                  'bend_keys': [[110, 0.0], [130, 1.0]], 'drawn_runs': [[101, 199]],
                                  'material': 'M', 'color_keys': [[101, [1, 0, 0, 1]]]}],
                       'common': {'from_hub': 'Hub | distant', 'to_hub': 'Hub | local', 'radius': 0.001,
                                  'material': 'M', 'grow_keys': [[110, 0.0], [130, 1.0]],
                                  'color_keys': [[101, [1, 0.5, 0, 1]]], 'drawn_runs': [[101, 199]]}},
              'dashes': {'items': [{'id': 'canoe', 'from_hub': 'Hub | distant', 'dash_px': 20, 'gap_px': 16,
                                    'phase_px': 8, 'width_px': 2.0, 'material': 'M',
                                    'color_keys': [[90, [1, 0, 0, 1]]],
                                    'alpha_keys': [[90, 0.0], [110, 1.0], [150, 0.0]],
                                    'drawn_runs': [[90, 150]]}]},
              'glow_runs': {'items': [{'id': 'canoe', 'from_hub': 'Hub | distant', 'length': 0.07,
                                       'material': 'M',
                                       'center_keys': {c: [{'co': [10, v]}] for c, v in zip('xyz', (0.5, 0.5, -0.5))},
                                       'color_keys': [[10, [1, 1, 1, 0.5]]], 'drawn_runs': [[10, 50]]}]},
              'mean_arrow': {'id': 'mean', 'shaft_d': 0.005, 'head_len': 0.05, 'head_base_d': 0.028,
                             'material': {'shaft': 'M', 'head': 'M'},
                             'hub_spans': [[1, 300, 'Hub | distant']],
                             'tip_keys': {c: [{'co': [1, v], 'ipo': 'CONSTANT'}]
                                          for c, v in zip('xyz', (0.0, 0.0, 0.0))},
                             'drawn_runs': [[150, 300]],
                             'shaft_color_keys': [[150, [1, 0.5, 0, 1]]],
                             'head_color_keys': [[150, [1, 0.6, 0, 1]]]}}
    return arrows
def bend_plan_of(mut=None):
    a = bend_fixture()
    if mut: mut(a)
    tips = AL.plan_tip_arrows(a, BHUBS)
    return AL.plan_bend(a, BHUBS, tips)
BP = bend_plan_of()
ok('bend fixture plans arcs/dashes/glow/common/mean',
   len(BP['arcs']) == len(BP['dashes']) == len(BP['glow']) == 1 and BP['common'] and BP['mean']['id'] == 'mean')
_a, _c, _e = AL.arc_points(BP['arcs'][0], BHUBS, 110)
ok('arc at bend start is the straight shaft (control = midpoint)',
   _a == BHUBS['Hub | distant'] and _e == (0.1, 0.0, 0.05)
   and math.dist(_c, tuple((_a[i] + _e[i]) / 2 for i in range(3))) < 1e-12)
_a, _c, _e = AL.arc_points(BP['arcs'][0], BHUBS, 130)
ok('arc landed: control on Hub | local, tail on Hub | distant',
   _c == BHUBS['Hub | local'] and _a == BHUBS['Hub | distant'])
ok('arc curve endpoints are tail and tip',
   AL.arc_curve_point(BP['arcs'][0], BHUBS, 130, 0.0) == _a
   and math.dist(AL.arc_curve_point(BP['arcs'][0], BHUBS, 130, 1.0), _e) < 1e-12)
ok('mean head dims are the declared measured dims',
   (BP['mean']['head_len'], BP['mean']['head_base_d']) == (0.05, 0.028))
def b_arc_id(a): a['arcs']['items'][0]['id'] = 'nope'
refused('KB arc id not a tip arrow refused', lambda: bend_plan_of(b_arc_id), 'arcs', 'tip')
def b_arc_dup(a): a['arcs']['items'].append(dict(a['arcs']['items'][0]))
refused('KB duplicate arc refused', lambda: bend_plan_of(b_arc_dup), 'duplicate')
def b_bend_early(a): a['arcs']['items'][0]['bend_keys'] = [[50, 0.0], [130, 1.0]]
refused('KB bend outside drawn run refused', lambda: bend_plan_of(b_bend_early), 'bend', 'drawn')
def b_bend_s(a): a['arcs']['items'][0]['bend_keys'] = [[110, 0.2], [130, 1.0]]
refused('KB bend not starting straight refused', lambda: bend_plan_of(b_bend_s), 's=0')
def b_bend_mono(a): a['arcs']['items'][0]['bend_keys'] = [[110, 0.0], [120, 0.9], [130, 0.5]]
refused('KB bend s not monotone refused', lambda: bend_plan_of(b_bend_mono), 'monotone')
def b_bend_nan(a): a['arcs']['items'][0]['bend_keys'] = [[110, 0.0], [130, float('nan')]]
refused('KB bend s NaN refused', lambda: bend_plan_of(b_bend_nan), 'bend')
def b_dash_width(a): a['dashes']['items'][0]['width_px'] = 1.0
refused('KB dash width below 1.5px floor refused', lambda: bend_plan_of(b_dash_width), 'floor')
def b_dash_key(a): a['dashes']['items'][0]['colour'] = 'red'
refused('KB dash unknown key refused', lambda: bend_plan_of(b_dash_key), 'colour')
def b_glow_len(a): a['glow_runs']['items'][0]['length'] = -1
refused('KB glow negative length refused', lambda: bend_plan_of(b_glow_len), 'length')
def b_mean_id(a): a['mean_arrow']['id'] = 'canoe'
refused('KB mean id colliding with tip refused', lambda: bend_plan_of(b_mean_id), 'mean')
def b_mean_head(a): del a['mean_arrow']['head_len']
refused('KB mean missing head_len refused', lambda: bend_plan_of(b_mean_head), 'head_len')
def b_color_alpha(a): a['arcs']['items'][0]['color_keys'] = [[101, [1, 0, 0, 2]]]
refused('KB color alpha >1 refused', lambda: bend_plan_of(b_color_alpha), 'alpha')
def b_hub(a): a['arcs']['items'][0]['control_hub'] = 'Hub | nowhere'
refused('KB arc control hub undeclared refused', lambda: bend_plan_of(b_hub), 'hub')
refused('KB bend pieces without hubs refused',
        lambda: AL.plan_bend(bend_fixture(), None, []), 'named hubs')

# ---- curve arcs (U6-ARCS): static curve tubes + hostile shapes
def curve_fixture():
    return {'curve_arcs': {'items': [{'id': 'arc-0', 'points': [[0, 0, 0], [0.01, 0.01, 0], [0.02, 0.01, 0.01]],
                                      'radius': 0.00016, 'material': 'M', 'drawn_runs': [[1065, 1350]],
                                      'color_keys': [[1064, [1, 0.5, 0.2, 0.0]], [1100, [1, 0.5, 0.2, 0.79]],
                                                     [1351, [1, 0.5, 0.2, 0.0]]]}]}}
def curve_plan_of(mut=None):
    a = curve_fixture()
    if mut: mut(a)
    return AL.plan_curve_arcs(a)
CP = curve_plan_of()
ok('curve arc plans points/radius/runs/name', len(CP) == 1 and CP[0]['names']['line'] == 'Arc | arc-0'
   and CP[0]['drawn_runs'] == [(1065, 1350)] and len(CP[0]['points']) == 3)
ok('no curve_arcs section plans empty', AL.plan_curve_arcs({}) == [])
def c_dup(a): a['curve_arcs']['items'].append(dict(a['curve_arcs']['items'][0]))
refused('KB duplicate curve arc refused', lambda: curve_plan_of(c_dup), 'duplicate')
def c_empty(a): a['curve_arcs']['items'] = []
refused('KB empty curve_arcs items refused', lambda: curve_plan_of(c_empty), 'non-empty')
def c_falsy(a): a['curve_arcs'] = []
refused('KB falsy curve_arcs section refused', lambda: curve_plan_of(c_falsy), 'curve_arcs')
def c_one_pt(a): a['curve_arcs']['items'][0]['points'] = [[0, 0, 0]]
refused('KB single-point curve arc refused', lambda: curve_plan_of(c_one_pt), 'points')
def c_coincide(a): a['curve_arcs']['items'][0]['points'][1] = [0, 0, 0]
refused('KB coincident consecutive points refused', lambda: curve_plan_of(c_coincide), 'coincide')
def c_nan_pt(a): a['curve_arcs']['items'][0]['points'][1] = [float('nan'), 0, 0]
refused('KB NaN point refused', lambda: curve_plan_of(c_nan_pt), 'points')
def c_bool_pt(a): a['curve_arcs']['items'][0]['points'][1] = [True, 0, 0]
refused('KB bool point refused', lambda: curve_plan_of(c_bool_pt), 'points')
def c_radius(a): a['curve_arcs']['items'][0]['radius'] = 0
refused('KB zero radius refused', lambda: curve_plan_of(c_radius), 'radius')
def c_radius_bool(a): a['curve_arcs']['items'][0]['radius'] = True
refused('KB bool radius refused', lambda: curve_plan_of(c_radius_bool), 'radius')
def c_key(a): a['curve_arcs']['items'][0]['colour'] = 'red'
refused('KB curve arc unknown key refused', lambda: curve_plan_of(c_key), 'colour')
def c_runs(a): a['curve_arcs']['items'][0]['drawn_runs'] = [[1350, 1065]]
refused('KB reversed drawn run refused', lambda: curve_plan_of(c_runs), 'drawn_runs')
def c_alpha(a): a['curve_arcs']['items'][0]['color_keys'][0][1][3] = 2
refused('KB curve arc alpha >1 refused', lambda: curve_plan_of(c_alpha), 'alpha')
def c_mat(a): del a['curve_arcs']['items'][0]['material']
refused('KB curve arc missing material refused', lambda: curve_plan_of(c_mat), 'material')
ok('KB anim channel on curve arc refused by name',
   any('double-key' in x for x in AL.anim_problems(
       {'arrows': [], 'curve_arcs': CP},
       [{'owner': 'Arc | arc-0', 'path': 'color', 'index': 3, 'keys': []}])))


# ---- tip extras (U6-ARROW-EXTRAS): pin/edge/exit_shrink/screen floor + hostile shapes
def extras_fixture():
    a = bend_fixture()
    tip = a['tip_arrows']['items'][0]
    tip['screen_floor_px'] = 1.6
    tip['pin'] = {'offset': 0.004, 'radius': 0.001, 'nucleus_offset': 0.0048,
                  'nucleus_radius': 0.00042, 'material': 'M', 'scale_keys': [[1, 1.0], [300, 2.0]]}
    tip['edge'] = {'shaft_d': 0.003, 'head_len': 0.02, 'head_base_d': 0.016, 'material': 'M',
                   'names': {'shaft': 'Canoe shaft edge', 'head': 'Canoe tip edge'},
                   'drawn_runs': [[1, 100]]}
    tip['exit_shrink'] = {'keys': [[250, 1.0], [300, 0.06]]}
    return a
def extras_plan(mut=None):
    a = extras_fixture()
    if mut: mut(a['tip_arrows']['items'][0])
    return AL.plan_tip_arrows(a, BHUBS)[0]
EP = extras_plan()
ok('tip extras plan pin/edge/shrink/floor + names',
   EP['pin']['radius'] == 0.001 and EP['edge']['names']['shaft'] == 'Canoe shaft edge'
   and EP['exit_shrink']['keys'][-1] == (300, 0.06) and EP['screen_floor_px'] == 1.6
   and EP['names']['pin'] == 'Pin | canoe' and EP['names']['edge_head'] == 'Canoe tip edge')
ok('sphere mesh closed-ish counts', len(AL.sphere_mesh(1.0)[0]) == 2 + 9 * 16)
ok('pin look single material smooth', AL.mesh_look(EP, 'pin')[0] == ['M']
   and all(AL.mesh_look(EP, 'pin')[2]))
ok('anim colour on pin/edge allowed, scale on pin refused',
   AL.anim_problems({'arrows': [EP]}, [{'owner': 'Pin | canoe', 'path': 'color', 'index': 3, 'keys': []},
                                       {'owner': 'Canoe tip edge', 'path': 'color', 'index': 3, 'keys': []}]) == []
   and AL.anim_problems({'arrows': [EP]}, [{'owner': 'Pin | canoe', 'path': 'scale', 'index': 0, 'keys': []}]))
# floor geometry: radial x2 shaft passes, radial x0.5 refused, head moved refused
_sw, _hw = AL.world_points(EP, 'shaft'), AL.world_points(EP, 'head')
def _radial(pts, k):
    tail, d = EP['tail'], EP['dir']; out = []
    for pt in pts:
        v = [pt[i] - tail[i] for i in range(3)]; a = sum(v[i] * d[i] for i in range(3))
        out.append(tuple(tail[i] + a * d[i] + k * (v[i] - a * d[i]) for i in range(3)))
    return out
ok('floor-enlarged shaft geometry passes', AL.geometry_problems(EP, _radial(_sw, 2.0), _hw) == [])
ok('KB under-floor shaft geometry refused', bool(AL.geometry_problems(EP, _radial(_sw, 0.5), _hw)))
def x_floor_low(t): t['screen_floor_px'] = 1.0
refused('KB screen floor below 1.5px refused', lambda: extras_plan(x_floor_low), 'screen_floor_px')
def x_floor_bool(t): t['screen_floor_px'] = True
refused('KB screen floor bool refused', lambda: extras_plan(x_floor_bool), 'screen_floor_px')
def x_pin_nuc(t): t['pin']['nucleus_radius'] = 0.002
refused('KB nucleus not smaller refused', lambda: extras_plan(x_pin_nuc), 'nucleus_radius')
def x_pin_keys(t): t['pin']['scale_keys'] = [[50, 1.0], [60, 1.0]]
refused('KB pin scale_keys not covering drawn refused', lambda: extras_plan(x_pin_keys), 'scale_keys')
def x_pin_extra(t): t['pin']['colour'] = 'red'
refused('KB pin unknown key refused', lambda: extras_plan(x_pin_extra), 'colour')
def x_pin_falsy(t): t['pin'] = []
refused('KB pin falsy list refused', lambda: extras_plan(x_pin_falsy), 'pin')
def x_edge_small(t): t['edge']['shaft_d'] = 0.001
refused('KB edge not larger than shaft refused', lambda: extras_plan(x_edge_small), 'edge shaft_d')
def x_edge_runs(t): t['edge']['drawn_runs'] = [[100, 1]]
refused('KB edge reversed run refused', lambda: extras_plan(x_edge_runs), 'edge')
def x_shrink_up(t): t['exit_shrink'] = {'keys': [[250, 1.0], [280, 0.5], [300, 0.9]]}
refused('KB exit_shrink increasing refused', lambda: extras_plan(x_shrink_up), 'exit_shrink')
def x_shrink_start(t): t['exit_shrink'] = {'keys': [[250, 0.5], [300, 0.06]]}
refused('KB exit_shrink not starting at 1 refused', lambda: extras_plan(x_shrink_start), 'exit_shrink')
def x_shrink_nan(t): t['exit_shrink'] = {'keys': [[250, 1.0], [300, float('nan')]]}
refused('KB exit_shrink NaN refused', lambda: extras_plan(x_shrink_nan), 'exit_shrink')


# ---- head_z head-origin datum rig (U4-KIT-TIPZ; definition in spec-g11-fill geometry)
HZ_SPAN = (1, 300)
HZ_DENOM = 0.709 - 0.153 * 0.627          # houseboat length - shrunk standard head
def hz_item():
    return {'id': 'houseboat', 'shaft_d': 0.018, 'length': 0.709, 'surface_z': 0.083,
            'clearance': 0.022827602, 'head': 'standard', 'sizing': 'world',
            'overlap': {'factor': 0.627, 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'static'},
            'material': {'shaft': 'Map | houseboat | line', 'head': 'Map | houseboat | line'},
            'head_z': {'interpolation': 'linear', 'keys': [[1, 0.124], [300, 0.85]]}}
def hz_arrows(item=None):
    return {'map_arrows': {'defaults': {'seat': {'surface': 'tray', 'surface_z': 0.083, 'hub_z': 0.1442},
                                        'sizing': 'world'},
                           'items': [item or hz_item()]}}
HZ_BOATS = {'boats': [{'boat': 'houseboat', 'angle_deg': -69.0, 'length': 0.709}]}
def _k(f, v, ipo='LINEAR'):
    return {'co': [f, v], 'hl': [f, v], 'hr': [f, v], 'ipo': ipo, 'h1': 'FREE', 'h2': 'FREE'}
def hz_channels():
    q = [_k(1, 0.01), _k(60, HZ_DENOM)]
    return [{'owner': 'Head | houseboat', 'path': 'location', 'index': 0, 'owner_kind': 'OBJECT',
             'extend': 'CONSTANT', 'keys': copy.deepcopy(q)},
            {'owner': 'Length | houseboat', 'path': 'scale', 'index': 0, 'owner_kind': 'OBJECT',
             'extend': 'CONSTANT', 'keys': copy.deepcopy(q)},
            {'owner': 'Head | houseboat', 'path': 'location', 'index': 1, 'owner_kind': 'OBJECT',
             'keys': None, 'value': 0.0},
            {'owner': 'Head | houseboat', 'path': 'location', 'index': 2, 'owner_kind': 'OBJECT',
             'keys': None, 'value': 0.0},
            {'owner': 'Head | houseboat', 'path': 'scale', 'index': 0, 'owner_kind': 'OBJECT',
             'keys': None, 'value': 1.0}]
def hz_plan(item_mut=None, chan_mut=None, span=HZ_SPAN, anim='default'):
    item = hz_item()
    if item_mut:
        item_mut(item)
    chs = hz_channels()
    if chan_mut:
        chs = chan_mut(chs)
    return AL.plan_arrows(hz_arrows(item), HZ_BOATS, tuple(HUB),
                          anim=chs if anim == 'default' else anim, span=span)[0]
HZP = hz_plan()
ok('head_z: head_len includes static overlap shrink (0.153 x 0.627)', abs(HZP['head_len'] - 0.153 * 0.627) < 1e-12)
ok('head_z: stripped from plan spec, validated keys on plan',
   'head_z' not in HZP['spec'] and HZP['head_z'] == [(1, 0.124), (300, 0.85)])
ok('head_z: input_only_anim is exactly the q pair',
   HZP['input_only_anim'] == {('Head | houseboat', 'location', 0), ('Length | houseboat', 'scale', 0)})
ok('head_z: axis_z = H(span end).z, rest_x = |H(end)-hub| (s_root 1)',
   abs(HZP['axis_z'] - 0.85) < 1e-12 and abs(HZP['rest_x'] - math.dist(
       (HUB[0] + HZP['dir'][0] * HZ_DENOM, HUB[1] + HZP['dir'][1] * HZ_DENOM, 0.85), HUB)) < 1e-9)
ok('head_z: rest quat = _aim_quat(u(end)), builder keys span the builder span',
   HZP['quat'] == AL._aim_quat(HZP['rest_dir']) and HZP['head_z_anim_keys'][0][0] == 1
   and HZP['head_z_anim_keys'][-1][0] == 300 and HZP['head_z_max_err'] <= 5e-5)
ok('head_z: quaternion sign continuity across builder keys',
   all(sum(a[1][i] * b[1][i] for i in range(4)) >= 0
       for a, b in zip(HZP['head_z_anim_keys'], HZP['head_z_anim_keys'][1:])))
def hz_H(f):
    qv = 0.01 + (HZ_DENOM - 0.01) * (min(max(f, 1), 60) - 1) / 59.0
    return (HUB[0] + HZP['dir'][0] * qv, HUB[1] + HZP['dir'][1] * qv,
            0.124 + (0.85 - 0.124) * (f - 1) / 299.0)
def hz_built(f):
    ks = HZP['head_z_anim_keys']
    (fa, qa, xa), (fb, qb, xb) = ks[0], ks[-1]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= f <= b[0]:
            (fa, qa, xa), (fb, qb, xb) = a, b
            break
    t = 0.0 if fb == fa else (f - fa) / (fb - fa)
    q = [qa[i] + t * (qb[i] - qa[i]) for i in range(4)]
    n = math.sqrt(sum(c * c for c in q)); q = [c / n for c in q]
    d = (1 - 2 * (q[2] ** 2 + q[3] ** 2), 2 * (q[1] * q[2] + q[0] * q[3]), 2 * (q[1] * q[3] - q[0] * q[2]))
    x = xa + t * (xb - xa)
    return tuple(HUB[i] + x * d[i] for i in range(3))
ok('head_z: built Head origin within 5e-5 u of H(t) every integer frame (independent model)',
   max(math.dist(hz_built(f), hz_H(f)) for f in range(1, 301)) <= 5e-5)
ok('head_z: anim_problems passes the declared disposition (q pair exempt, not double-keyed)',
   AL.anim_problems({'arrows': [HZP], 'curve_arcs': []}, hz_channels()) == [])
ok('head_z: geometry vs plan passes; moved head refused (tray-seat gate n/a)',
   AL.geometry_problems(HZP, AL.world_points(HZP, 'shaft'), AL.world_points(HZP, 'head')) == []
   and bool(AL.geometry_problems(HZP, AL.world_points(HZP, 'shaft'),
                                 [(x, y, z + 1e-3) for x, y, z in AL.world_points(HZP, 'head')])))
_tip = AL.world_points(HZP, 'head')[AL.SEGMENTS]
ok('head_z: cone tip = H(end) + head_len*u(end) at rest (tip not datum, base is H)',
   math.dist(_tip, tuple(hz_H(300)[i] + HZP['head_len'] * HZP['rest_dir'][i] for i in range(3))) < 1e-9)
# keyed uniform s_root/head_scale sources keyed as-is; rest follows span end
def hz_scale_chs(chs):
    for idx in range(3):
        chs.append({'owner': 'Vector | houseboat', 'path': 'scale', 'index': idx, 'owner_kind': 'OBJECT',
                    'extend': 'CONSTANT', 'keys': [_k(1, 1.0), _k(300, 1.2)]})
        chs.append({'owner': 'Head | houseboat', 'path': 'scale', 'index': idx, 'owner_kind': 'OBJECT',
                    'extend': 'CONSTANT', 'keys': [_k(1, 1.0), _k(300, 0.9)]})
    return [c for c in chs if not (c['owner'] == 'Head | houseboat' and c['path'] == 'scale'
                                  and c['index'] == 0 and c.get('keys') is None)]
HZS = hz_plan(chan_mut=hz_scale_chs)
ok('head_z: keyed uniform s_root/head_scale planned, rest scale follows span end',
   abs(HZS['s_root_end'] - 1.2) < 1e-12 and abs(HZS['head_scale_end'] - 0.9) < 1e-12
   and AL.rest_pose(HZS)[('Vector | houseboat', 'scale', 0)] == 1.2
   and HZS['head_z_max_err'] <= 5e-5
   and AL.anim_problems({'arrows': [HZS], 'curve_arcs': []}, hz_scale_chs(hz_channels())) == [])
# fake build: QUATERNION root, builder keys on root quat + Length/Head x, nothing else keyed
class _KP:
    pass
class _KPs(list):
    def clear(s): del s[:]
    def add(s, n): s.extend(_KP() for _ in range(n))
class _FC:
    def __init__(s, path, index): s.data_path, s.array_index, s.keyframe_points, s.extrapolation = path, index, _KPs(), None
    def update(s): pass
class _FCs(list):
    def find(s, path, index=0):
        return next((f for f in s if f.data_path == path and f.array_index == index), None)
    def new(s, path, index=0):
        f = _FC(path, index); s.append(f); return f
class _Action:
    def __init__(s, n): s.name, s.fcurves = n, _FCs()
class _Actions:
    def new(s, n): return _Action(n)
class _AD:
    def __init__(s): s.action = None
class _HzObj(_Obj):
    def __init__(s, n, data):
        super().__init__(n, data); s.animation_data = None; s.rotation_quaternion = (1, 0, 0, 0)
    def animation_data_create(s):
        s.animation_data = _AD(); return s.animation_data
class _HzObjs(_Objs):
    def new(s, n, data): o = _HzObj(n, data); s[n] = o; return o
class HzFakeBpy:
    class data:
        objects = _HzObjs(); meshes = _Meshes(); materials = [_Mat('Map | houseboat | line')]
        actions = _Actions()
_hzmade = AL.build_arrows(HzFakeBpy, {'arrows': [HZP]}, _Coll())['houseboat']
def _fc_names(ob):
    return sorted((f.data_path, f.array_index) for f in ob.animation_data.action.fcurves) if ob.animation_data else []
ok('head_z fake build: QUATERNION root at hub, rest x on Length/Head, builder keys exactly quat+Length x+Head x',
   _hzmade['root'].rotation_mode == 'QUATERNION' and tuple(_hzmade['root'].location) == tuple(HUB)
   and _hzmade['length'].scale == (HZP['rest_x'], 1.0, 1.0)
   and _hzmade['headpivot'].location == (HZP['rest_x'], 0.0, 0.0)
   and _fc_names(_hzmade['root']) == [('rotation_quaternion', i) for i in range(4)]
   and _fc_names(_hzmade['length']) == [('scale', 0)] and _fc_names(_hzmade['headpivot']) == [('location', 0)]
   and _fc_names(_hzmade['shaft']) == [] and _fc_names(_hzmade['head']) == [])
_lfc = _hzmade['length'].animation_data.action.fcurves[0]
_hfc = _hzmade['headpivot'].animation_data.action.fcurves[0]
ok('head_z fake build: Length/Head builder keys identical LINEAR, handles at co, CONSTANT extrapolation',
   [tuple(p.co) for p in _lfc.keyframe_points] == [tuple(p.co) for p in _hfc.keyframe_points]
   == [(float(f), x) for f, _q, x in HZP['head_z_anim_keys']]
   and all(p.interpolation == 'LINEAR' and tuple(p.handle_left) == tuple(p.co) for p in _lfc.keyframe_points)
   and _lfc.extrapolation == 'CONSTANT')
# hostile plants refused by name (review REV-U4-C1-G11-FIX-REDO2 + archive spellings)
def hz_item_mut(**kw):
    def m(it): it['head_z'].update(kw)
    return m
refused("KB head_z interpolation 'Linear' capitalised", lambda: hz_plan(hz_item_mut(interpolation='Linear')), 'houseboat', 'interpolation')
refused('KB head_z z string', lambda: hz_plan(hz_item_mut(keys=[[1, '0.124'], [300, 0.85]])), 'houseboat', 'z must be')
refused('KB head_z frame bool', lambda: hz_plan(hz_item_mut(keys=[[True, 0.124], [300, 0.85]])), 'houseboat', 'frame must be')
refused('KB head_z frame float', lambda: hz_plan(hz_item_mut(keys=[[1.0, 0.124], [300, 0.85]])), 'houseboat', 'frame must be')
refused('KB head_z keys dict', lambda: hz_plan(hz_item_mut(keys={'1': 0.124})), 'houseboat', 'keys')
refused('KB head_z z NaN', lambda: hz_plan(hz_item_mut(keys=[[1, float('nan')], [300, 0.85]])), 'houseboat', 'finite')
refused('KB head_z last key leaves span uncovered (1961-style)', lambda: hz_plan(hz_item_mut(keys=[[1, 0.124], [299, 0.85]])), 'houseboat', 'do not cover')
refused('KB head_z extra subkey source', lambda: hz_plan(hz_item_mut(source='fill')), 'houseboat', 'subkeys')
refused('KB head_z duplicate key frame', lambda: hz_plan(hz_item_mut(keys=[[1, 0.124], [1, 0.2], [300, 0.85]])), 'houseboat', 'strictly increase')
refused('KB head_z without anim/span supplied', lambda: hz_plan(anim=None), 'houseboat', 'must be supplied')
def hz_add(ch):
    return lambda chs: chs + [ch]
def hz_chan(owner, path, index, keys=None, value=None):
    c = {'owner': owner, 'path': path, 'index': index, 'owner_kind': 'OBJECT', 'extend': 'CONSTANT'}
    if keys is not None: c['keys'] = keys
    if value is not None: c['value'] = value
    return c
refused("KB anim path 'Location' capitalised", lambda: hz_plan(chan_mut=hz_add(hz_chan('Head | houseboat', 'Location', 1, keys=[_k(1, 0.0)]))), 'houseboat', 'Location', 'refused')
refused('KB Shaft color[3] on head_z arrow', lambda: hz_plan(chan_mut=hz_add(hz_chan('Shaft | houseboat', 'color', 3, keys=[_k(1, 1.0)]))), 'houseboat', 'Shaft', 'color', 'refused')
refused('KB Shaft hide_render on head_z arrow (presence in hide layer)', lambda: hz_plan(chan_mut=hz_add(hz_chan('Shaft | houseboat', 'hide_render', 0, keys=[_k(1, 0.0)]))), 'houseboat', 'hide_render', 'refused')
refused('KB Arrowhead color on head_z arrow', lambda: hz_plan(chan_mut=hz_add(hz_chan('Arrowhead | houseboat', 'color', 0, keys=[_k(1, 1.0)]))), 'houseboat', 'Arrowhead', 'refused')
refused('KB root rotation_quaternion anim', lambda: hz_plan(chan_mut=hz_add(hz_chan('Vector | houseboat', 'rotation_quaternion', 0, keys=[_k(1, 1.0)]))), 'houseboat', 'rotation_quaternion', 'refused')
refused('KB root rotation_euler anim', lambda: hz_plan(chan_mut=hz_add(hz_chan('Vector | houseboat', 'rotation_euler', 2, keys=[_k(1, 0.0)]))), 'houseboat', 'rotation_euler', 'refused')
refused('KB root location anim', lambda: hz_plan(chan_mut=hz_add(hz_chan('Vector | houseboat', 'location', 2, keys=[_k(1, 0.124)]))), 'houseboat', 'location', 'refused')
refused('KB static q source', lambda: hz_plan(chan_mut=lambda chs: [dict(c, keys=None, value=HZ_DENOM) if c['owner'] == 'Head | houseboat' and c['index'] == 0 else c for c in chs]), 'houseboat', 'Head location[0]', 'keyed')
refused('KB missing q source (chunk scope dropped it)', lambda: hz_plan(chan_mut=lambda chs: [c for c in chs if not (c['owner'] == 'Head | houseboat' and c['path'] == 'location' and c['index'] == 0)]), 'houseboat', 'missing', 'q source')
refused('KB missing Length cross-check', lambda: hz_plan(chan_mut=lambda chs: [c for c in chs if c['owner'] != 'Length | houseboat']), 'houseboat', 'missing', 'Length')
refused('KB duplicate index 0.0', lambda: hz_plan(chan_mut=hz_add(hz_chan('Head | houseboat', 'location', 0.0, keys=[_k(1, 0.01)]))), 'houseboat', 'duplicate')
refused('KB index bool True (archive spelling)', lambda: hz_plan(chan_mut=hz_add(hz_chan('Head | houseboat', 'scale', True, value=1.0))), 'houseboat', 'index', 'integer')
refused("KB owner 'Head|houseboat' no spaces (archive spelling)", lambda: hz_plan(chan_mut=hz_add(hz_chan('Head|houseboat', 'location', 0, keys=[_k(1, 0.01)]))), 'houseboat', 'Head|houseboat', 'near-miss')
refused('KB keys=[]+value static-rest (archive spelling)', lambda: hz_plan(chan_mut=lambda chs: [dict(c, keys=[]) if c['owner'] == 'Head | houseboat' and c['path'] == 'location' and c['index'] == 1 else c for c in chs]), 'houseboat', 'keys')
refused('KB Length != Head evaluated', lambda: hz_plan(chan_mut=lambda chs: [dict(c, keys=[_k(1, 0.02), _k(60, HZ_DENOM)]) if c['owner'] == 'Length | houseboat' else c for c in chs]), 'houseboat', 'Length scale[0] != Head')
refused('KB s_root -1', lambda: hz_plan(chan_mut=hz_add(hz_chan('Vector | houseboat', 'scale', 0, value=-1.0))), 'houseboat', 'scale', 'uniform')
refused('KB non-uniform root scale', lambda: hz_plan(chan_mut=lambda chs: chs + [hz_chan('Vector | houseboat', 'scale', i, value=v) for i, v in enumerate((1.0, 1.0, 2.0))]), 'houseboat', 'uniform')
refused('KB zero head_scale', lambda: hz_plan(chan_mut=lambda chs: [dict(c, value=0.0) if c['owner'] == 'Head | houseboat' and c['path'] == 'scale' else c for c in chs]), 'houseboat', 'uniform')
refused('KB keyed Head location[1] (static-rest only)', lambda: hz_plan(chan_mut=lambda chs: [dict(c, keys=[_k(1, 0.0)], value=None) if c['owner'] == 'Head | houseboat' and c['path'] == 'location' and c['index'] == 1 else c for c in chs]), 'houseboat', 'refused')
refused('KB non-rest Length scale[1]', lambda: hz_plan(chan_mut=hz_add(hz_chan('Length | houseboat', 'scale', 1, value=2.0))), 'houseboat', 'refused')
def hz_history():
    a = hz_arrows()
    a['history_axis'] = [dict(hz_item(), id='B023 EARLIER')]
    a['history_axis_placement'] = {'B023 EARLIER': {'start': [0.1, -0.497], 'end': [0.1, 0.355]}}
    return AL.plan_arrows(a, HZ_BOATS, tuple(HUB), anim=hz_channels(), span=HZ_SPAN)
refused('KB head_z on history arrow', hz_history, 'history', 'head_z')
ok('head_z: anim_problems names a planted Shaft color channel (not silent)',
   any('Shaft' in x and 'color' in x for x in AL.anim_problems(
       {'arrows': [HZP], 'curve_arcs': []},
       hz_channels() + [hz_chan('Shaft | houseboat', 'color', 3, keys=[_k(1, 1.0)])])))
ok('head_z: ANIM_ALLOWED_HEAD_Z has no root rotation', 'rotation_euler' not in AL.ANIM_ALLOWED_HEAD_Z['root']
   and 'rotation_quaternion' not in AL.ANIM_ALLOWED_HEAD_Z['root'])


n_fail = sum(1 for r in RES if not r[1])
print('ARROW LAYER TESTS %s %d/%d' % ('PASS' if not n_fail else 'FAIL', len(RES) - n_fail, len(RES)))
sys.exit(1 if n_fail else 0)
