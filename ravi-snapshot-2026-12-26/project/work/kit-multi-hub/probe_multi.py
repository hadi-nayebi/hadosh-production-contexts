"""KIT-MULTI-HUB probes. From PROJ: python3 work/kit-multi-hub/probe_multi.py  (writes nothing outside work/kit-multi-hub/tmp)
Base = FROZEN Unit 3 chunk C1 spec (work/kit-multi-hub/frozen/unit3-build/spec-chunk-0001-0842 + spec-hub-fill.json),
converted to multi mode. A: one hub 'Hub | tray' in multi form plans and dry-run-builds the same scene as single mode.
B: two hubs, overlapping windows across hubs, Z on the late window -> both grids built on their own hubs.
C: grid-only (no arrows.json). KB: every known-bad refused BY NAME. V: verify_grids on synthetic matrices."""
import copy, json, os, shutil, sys, io, contextlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL, dryrun_build as DR  # noqa: E402
F = os.path.join(ROOT, 'work', 'kit-multi-hub', 'frozen', 'unit3-build')
TMP = os.path.join(ROOT, 'work', 'kit-multi-hub', 'tmp')
RES = []


def ok(name, cond, info=''):
    RES.append((name, bool(cond)))
    print('%s %s %s' % ('PASS' if cond else 'FAIL', name, '' if cond else info))


def make(tag, mut=None, multi=True, base='spec-chunk-0001-0842'):
    root = os.path.join(TMP, tag, 'unit3-build')
    if os.path.exists(os.path.dirname(root)):
        shutil.rmtree(os.path.dirname(root))
    shutil.copytree(os.path.join(F, base), os.path.join(root, 'spec'))
    shutil.copy(os.path.join(F, 'spec-hub-fill.json'), os.path.join(root, 'spec-hub-fill.json'))
    d = os.path.join(root, 'spec')
    fx = {n: json.load(open(os.path.join(d, n + '.json'))) for n in ('sets', 'arrows')}
    fx['fill'] = json.load(open(os.path.join(root, 'spec-hub-fill.json')))
    if base == 'spec':          # full Unit 3: its overlap_episodes is a pre-existing TODO (owner LOCK-U3) -> taken out
        fx['arrows'].pop('overlap_episodes', None)
    if multi:
        ins = dict(fx['sets'].pop('grid')['instance'])
        pt = ins.pop('origin')
        ins.update(hub='Hub | tray', env='workshop')
        fx['sets'].update(hubs={'Hub | tray': pt}, grids=[ins], z_story_frame=None)
        fx['fill']['hubs'] = {'Hub | tray': pt}
    raw = None
    if mut:
        raw = mut(fx)
    json.dump(fx['sets'], open(os.path.join(d, 'sets.json'), 'w'), indent=1)
    if callable(raw):
        txt = open(os.path.join(d, 'sets.json')).read()
        open(os.path.join(d, 'sets.json'), 'w').write(raw(txt))
    if fx['arrows'] is None:
        os.remove(os.path.join(d, 'arrows.json'))
    else:
        json.dump(fx['arrows'], open(os.path.join(d, 'arrows.json'), 'w'), indent=1)
    json.dump(fx['fill'], open(os.path.join(root, 'spec-hub-fill.json'), 'w'), indent=1)
    return d


def refused(name, mut, *words, multi=True, base='spec-chunk-0001-0842'):
    d = make('kb', mut, multi, base)
    try:
        AL.plan_layer(d)
    except AL.LayerError as e:
        m = str(e)
        ok(name, all(w.lower() in m.lower() for w in words), 'message %r lacks %r' % (m[:240], words))
        return
    except Exception as e:
        ok(name, False, 'crash %s: %s' % (type(e).__name__, e))
        return
    ok(name, False, 'not refused')


def quiet(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        return fn(*a)


# ---------------------------------------------------------------- A: one hub, multi form == single mode
d_single = make('single', multi=False)
d_multi = make('multi1')
ps, pm = AL.plan_layer(d_single), AL.plan_layer(d_multi)
ok('A plan: multi form has hubs/grids, hub=None grid=None', pm['hub'] is None and pm['grid'] is None
   and list(pm['hubs']) == ['Hub | tray'] and len(pm['grids']) == 1)
strip = [{k: v for k, v in p.items() if k != 'hub'} for p in pm['arrows']]
ok('A plan: arrows equal single mode (minus the hub name), %d arrows' % len(strip),
   json.dumps(strip, sort_keys=True, default=str) == json.dumps(ps['arrows'], sort_keys=True, default=str))
ok('A plan: every multi arrow names Hub | tray', all(p['hub'] == 'Hub | tray' for p in pm['arrows']))
g1 = {k: v for k, v in pm['grids'][0].items() if k not in ('hub', 'env')}
ok('A plan: grid window equals the single grid (origin = hub point)', g1 == ps['grid'],
   '%r != %r' % (g1, ps['grid']))
ok('A plan: leaders and arrow_children equal', pm['leaders'] == ps['leaders'] and pm['arrow_children'] == ps['arrow_children'])
rs, rm = quiet(DR.run_spec, d_single), quiet(DR.run_spec, d_multi)
ok('A dryrun: both build ok (layers L2c/L6c)', rs['ok'] and rm['ok'], (rs['ok'], rm['ok']))
ok('A dryrun: library seed census identical (seed counts only, not built objects)', json.dumps(rs['census'], sort_keys=True, default=str)
   == json.dumps(rm['census'], sort_keys=True, default=str))
ls = [l for l in rs['log'] if 'L2c' not in l and 'L6c' not in l and 'spec-chunk' not in l]
lm = [l for l in rm['log'] if 'L2c' not in l and 'L6c' not in l and 'spec-chunk' not in l]
ok('A dryrun: log identical apart from the L2c/L6c hub lines', ls == lm,
   [x for x in zip(ls, lm) if x[0] != x[1]][:3])
print('   single L2c/L6c:', [l for l in rs['log'] if 'L2c arrows ok' in l or 'L6c grid ok' in l])
print('   multi  L2c/L6c:', [l for l in rm['log'] if 'L2c arrows ok' in l or 'L6c grid ok' in l])

pfs, pfm = AL.plan_layer(make('fsingle', multi=False, base='spec')), AL.plan_layer(make('fmulti', base='spec'))
ok('A plan (full Unit 3, %d map arrows): multi arrows equal single mode minus hub' % sum(p['kind'] == 'map' for p in pfs['arrows']),
   json.dumps([{k: v for k, v in p.items() if k != 'hub'} for p in pfm['arrows']], sort_keys=True, default=str)
   == json.dumps(pfs['arrows'], sort_keys=True, default=str))

# ---------------------------------------------------------------- B: two hubs (Unit 5 shape)
FAR = None


def two(fx, z_late=True):
    pt = fx['sets']['hubs']['Hub | tray']
    far = [pt[0] + 0.5906, pt[1] + 0.5906, pt[2]]           # 1.023 * (0.57735, 0.57735) in XY; z kept for the boats
    fx['sets']['hubs'] = {'Hub | local': pt, 'Hub | distant': far}
    fx['fill']['hubs'] = dict(fx['sets']['hubs'])
    g = fx['sets']['grids'][0]
    g.update(hub='Hub | local', name='Origin local 1', appear=98, leave=700, env='computer')
    g['pulses'] = []
    g2 = dict(g, hub='Hub | distant', name='Origin distant 1', appear=650, leave=840, z_axis=z_late,
              z_axis_reason='probe: Z introduced at 600', reason='probe distant window (slide overlap 650-700)')
    fx['sets']['grids'].append(g2)
    fx['sets']['z_story_frame'] = 600
    for e in fx['arrows']['map_arrows']['items'] + fx['arrows'].get('history_axis', []):
        e['hub'] = 'Hub | local'


d2 = make('two', two)
d2d = make('two-dry', lambda fx: two(fx, z_late=False))   # dry run: Z off (the fake bpy has no computer-env Z ruler
#  path -- gn_screen_dash needs real modifiers; the Z-on window is proven in real Blender: blender_proof.py)
p2 = AL.plan_layer(d2)
ok('B plan: two hubs, two windows, cross-hub overlap 650-700 allowed', list(p2['hubs']) == ['Hub | local', 'Hub | distant']
   and [g['hub'] for g in p2['grids']] == ['Hub | local', 'Hub | distant'])
r2 = quiet(DR.run_spec, d2d)
ok('B dryrun: build ok', r2['ok'], [l for l in r2['log'] if 'FAIL' in l or 'Error' in l][:3])
gl = [l for l in r2['log'] if 'L6c grid ok' in l]
print('   ', gl)
ok('B dryrun: one grid per window, each on its own hub', len(gl) == 2 and 'on Hub | local' in gl[0]
   and 'on Hub | distant' in gl[1])
l2 = [l for l in r2['log'] if 'L2c arrows ok' in l]
ok('B dryrun: L2c built both hub empties (log names them), no Hub | tray', len(l2) == 1 and "'Hub | local'" in l2[0]
   and "'Hub | distant'" in l2[0] and 'Hub | tray' not in l2[0], l2)
ok('B dryrun: L6c built grid objects named per window (Origin grid | <window>), z_axis false on both',
   gl == ['L6c grid ok: Origin grid | Origin local 1 on Hub | local [98-700] z_axis False',
          'L6c grid ok: Origin grid | Origin distant 1 on Hub | distant [650-840] z_axis False'], gl)

# ---------------------------------------------------------------- C: grid-only unit (no arrows.json)
def gridonly(fx):
    two(fx)
    fx['arrows'] = None
    os.remove(os.path.join(TMP, 'gridonly', 'unit3-build', 'spec', 'leaders.json')) if os.path.exists(
        os.path.join(TMP, 'gridonly', 'unit3-build', 'spec', 'leaders.json')) else None


dc = make('gridonly', gridonly)
pc = AL.plan_layer(dc)
ok('C plan: grid-only multi unit plans its grids with no arrows', pc is not None and pc['arrows'] == [] and len(pc['grids']) == 2)
d_single_noarrows = make('single-noarrows', lambda fx: fx.update(arrows=None), multi=False)
if os.path.exists(os.path.join(d_single_noarrows, 'leaders.json')):
    os.remove(os.path.join(d_single_noarrows, 'leaders.json'))
ok('C single mode without arrows.json is still a no-op (None)', AL.plan_layer(d_single_noarrows) is None)

# ---------------------------------------------------------------- KB: known-bad, each refused by name
def S(fx): return fx['sets']


refused('KB grid hub undeclared', lambda fx: S(fx)['grids'][0].update(hub='Hub | nowhere'), 'not declared in sets.hubs')
refused('KB grid hub unhashable (list)', lambda fx: S(fx)['grids'][0].update(hub=['Hub | tray']), 'not declared in sets.hubs')
refused('KB duplicate hub key in sets.json text', lambda fx: (lambda t: t.replace('"hubs": {', '"hubs": {"Hub | tray": [0, 0, 0], ', 1)),
        'duplicate key', 'Hub | tray')
refused('KB two hubs at one point', lambda fx: (S(fx)['hubs'].update({'Hub | other': list(S(fx)['hubs']['Hub | tray'])}),
                                                fx['fill']['hubs'].update(S(fx)['hubs'])), 'same point')
refused('KB fill without hubs', lambda fx: fx['fill'].pop('hubs'), 'hubs', 'unreadable')
refused('KB fill hubs not an object', lambda fx: fx['fill'].update(hubs=[1, 2, 3]), 'must be an object')
refused('KB fill point disagrees', lambda fx: fx['fill']['hubs'].update({'Hub | tray': [0.1, -0.58, 0.15]}), 'reviewed point')
refused('KB fill hub names differ', lambda fx: fx['fill']['hubs'].update({'Hub | x': [1, 1, 1]}), 'one set of named hubs')
refused('KB grid and hubs together', lambda fx: S(fx).update(grid={'instance': {}}), 'both "grid"')
refused('KB hubs empty object', lambda fx: S(fx).update(hubs={}), 'non-empty object')
refused('KB hubs a list', lambda fx: S(fx).update(hubs=[[0, 0, 0]]), 'non-empty object')
refused('KB hubs null (z_story_frame present)', lambda fx: S(fx).update(hubs=None), 'non-empty object')
refused('KB hub point 2 numbers', lambda fx: S(fx)['hubs'].update({'Hub | tray': [0.1, 0.2]}), 'expected 3 numbers')
refused('KB hub point a dict', lambda fx: S(fx)['hubs'].update({'Hub | tray': {'x': 1}}), 'expected 3 numbers')
refused('KB hub name without "Hub | "', lambda fx: (S(fx).update(hubs={'tray': S(fx)['hubs']['Hub | tray']}),),
        '"Hub | <space>"')
refused('KB hubs TODO', lambda fx: S(fx).update(hubs='TODO_DUMP: hubs (owner U5-SPEC-EXTRACT)'), 'sets.hubs')
refused('KB grids missing', lambda fx: S(fx).pop('grids'), 'sets.grids must be')
refused('KB grids empty list', lambda fx: S(fx).update(grids=[]), 'non-empty list')
refused('KB grid window a list', lambda fx: S(fx).update(grids=[[1, 2]]), 'not an object')
refused('KB grid window carries origin', lambda fx: S(fx)['grids'][0].update(origin=[0, 0, 0]), '"origin" refused')
refused('KB grid env bad', lambda fx: S(fx)['grids'][0].update(env='garage'), 'env', 'computer')
refused('KB grid env missing', lambda fx: S(fx)['grids'][0].pop('env'), 'env')
refused('KB grid reason missing', lambda fx: S(fx)['grids'][0].pop('reason'), 'reason missing')
refused('KB grid unknown key', lambda fx: S(fx)['grids'][0].update(z_from=500), "unknown key 'z_from'")
refused('KB grid z_axis not bool', lambda fx: S(fx)['grids'][0].update(z_axis='yes'), 'z_axis must be true or false')
refused('KB grid z_axis_reason blank', lambda fx: S(fx)['grids'][0].update(z_axis_reason=' '), 'z_axis_reason missing')
refused('KB z_story_frame missing', lambda fx: S(fx).pop('z_story_frame'), 'z_story_frame missing')
refused('KB z_story_frame bool', lambda fx: S(fx).update(z_story_frame=True), 'int frame or null')
refused('KB z_axis true, story never introduces Z', lambda fx: S(fx)['grids'][0].update(z_axis=True), 'before the story introduces')
refused('KB z_axis true, window opens before z_story_frame', lambda fx: (S(fx)['grids'][0].update(z_axis=True),
                                                                        S(fx).update(z_story_frame=393)), 'before the story introduces')
refused('KB grid event rules (window too short)', lambda fx: S(fx)['grids'][0].update(appear=100, leave=105, pulses=[]),
        'fails the kit grid event rules')
refused('KB duplicate grid names', lambda fx: S(fx)['grids'].append(dict(S(fx)['grids'][0], appear=4200, leave=4400, pulses=[])),
        'duplicate grid names')
refused('KB overlapping windows on one hub', lambda fx: S(fx)['grids'].append(dict(S(fx)['grids'][0], name='late', appear=4000,
                                                                                   leave=4400, pulses=[])), 'overlap on Hub | tray')
refused('KB touching windows on one hub (same frame)', lambda fx: S(fx)['grids'].append(dict(S(fx)['grids'][0], name='late',
                                                                                             appear=4108, leave=4400, pulses=[])), 'overlap on')
refused('KB unused hub', lambda fx: (S(fx)['hubs'].update({'Hub | idle': [5, 5, 5]}), fx['fill']['hubs'].update({'Hub | idle': [5, 5, 5]}),
                                     [e.update(hub='Hub | tray') for e in fx['arrows']['history_axis']]),
        'nothing builds on', 'Hub | idle')
refused('KB two hubs, arrow without hub', lambda fx: (two(fx), fx['arrows']['map_arrows']['items'][0].pop('hub')),
        'every arrow names the hub', base='spec')
refused('KB arrow hub undeclared', lambda fx: fx['arrows']['map_arrows']['items'][0].update(hub='Hub | far'), 'not declared in sets.hubs', base='spec')
refused('KB arrow hub unhashable', lambda fx: fx['arrows']['map_arrows']['items'][0].update(hub=['Hub | tray']), 'not declared in sets.hubs', base='spec')
refused('KB history rod hub undeclared', lambda fx: fx['arrows']['history_axis'][0].update(hub='Hub | far'), 'not declared in sets.hubs')


def k_far_z(fx):
    two(fx)
    S(fx)['hubs']['Hub | distant'][2] += 0.05
    fx['fill']['hubs'] = copy.deepcopy(S(fx)['hubs'])
    fx['arrows']['map_arrows']['items'][0]['hub'] = 'Hub | distant'
    fx['arrows']['map_arrows']['defaults']['seat'].pop('hub_z', None)


refused('KB arrow on a hub at another height (axis z != its hub z)', k_far_z, 'planned axis z', 'hub z', base='spec')


def k_far_hubz(fx):
    k_far_z(fx)
    fx['arrows']['map_arrows']['defaults']['seat']['hub_z'] = S(fx)['hubs']['Hub | local'][2]


refused('KB hub_z default with hubs at different heights', k_far_hubz, 'one hub_z default', base='spec')
refused('single mode unchanged: an arrow declaring hub is refused by the entry rules', lambda fx: fx['arrows']['history_axis'][0].update(hub='Hub | local'),
        'unknown arrow spec keys', 'hub', multi=False)
refused('single mode unchanged: even hub "Hub | tray" is refused (named hubs need sets.hubs)',
        lambda fx: fx['arrows']['history_axis'][0].update(hub='Hub | tray'), 'unknown arrow spec keys', multi=False)
ok('B plan: multi arrows planned without "hub" in plan spec (arrow_pair entry rules)', all('hub' not in p['spec'] for p in p2['arrows'])
   and all(p['hub'] == 'Hub | local' for p in p2['arrows']))


def k_leaders_only(fx):
    fx['arrows'] = None


refused('KB multi: leaders.json without arrows.json', k_leaders_only, 'leaders.json without arrows.json')

# ---------------------------------------------------------------- build_hubs refusal (fake bpy)
class _O:
    def __init__(s, n): s.name = n


class _Objs(dict):
    def get(s, n): return dict.get(s, n)


class _B:
    class data:
        objects = _Objs({'Hub | local': _O('Hub | local')})


try:
    AL.build_hubs(_B, p2, None)
    ok('KB build_hubs: hub already in the shot', False, 'not refused')
except AL.LayerError as e:
    ok('KB build_hubs: hub already in the shot', 'already in the shot' in str(e) and 'Hub | local' in str(e), str(e))

# ---------------------------------------------------------------- V: verify_grids (pure, synthetic matrices)
def M(t, s=1.0):
    return [[s, 0, 0, t[0]], [0, s, 0, t[1]], [0, 0, s, t[2]], [0, 0, 0, 1]]


hw = {n: M(pt) for n, pt in p2['hubs'].items()}
gw = {g['name']: M(p2['hubs'][g['hub']], g['size']) for g in p2['grids']}
lk = {g['name']: True for g in p2['grids']}
ok('V verify_grids: built as planned -> no problems', AL.verify_grids(p2, hw, gw, lk) == [], AL.verify_grids(p2, hw, gw, lk))
bad = AL.verify_grids(p2, hw, dict(gw, **{'Origin distant 1': M(p2['hubs']['Hub | local'], p2['grids'][1]['size'])}), lk)
ok('V verify_grids: distant grid on the local hub refused', any('Origin distant 1' in b and 'off the hub' in b for b in bad), bad)
bad = AL.verify_grids(p2, hw, {k: v for k, v in gw.items() if k != 'Origin local 1'}, lk)
ok('V verify_grids: missing window refused', any('planned but not built' in b for b in bad), bad)
bad = AL.verify_grids(p2, hw, dict(gw, extra=M((0, 0, 0))), lk)
ok('V verify_grids: unplanned grid refused', any('built but not planned' in b for b in bad), bad)
bad = AL.verify_grids(p2, hw, gw, dict(lk, **{'Origin local 1': False}))
ok('V verify_grids: unlinked node group refused', any('linked kit asset' in b for b in bad), bad)
bad = AL.verify_grids(p2, hw, dict(gw, **{'Origin local 1': M(p2['hubs']['Hub | local'], 2 * p2['grids'][0]['size'])}), lk)
ok('V verify_grids: wrong size refused', any('uniform planned size' in b for b in bad), bad)
p2b = copy.deepcopy(p2)
p2b['arrows'][0]['tail'] = tuple(p2['hubs']['Hub | distant'])
p2b['arrows'][0]['kind'] = 'map'          # C1 carries history rods only; a map arrow's tail must sit on its own hub
bad = AL.verify_grids(p2b, hw, gw, lk)
ok('V verify_grids: arrow tail off its own hub refused', any('tail off' in b for b in bad), bad)

n_fail = sum(1 for _, c in RES if not c)
print('KIT-MULTI-HUB PROBES %s %d/%d' % ('PASS' if not n_fail else 'FAIL', len(RES) - n_fail, len(RES)))
shutil.rmtree(TMP, ignore_errors=True)
sys.exit(1 if n_fail else 0)
