"""Known-bad / known-good probe for KIT-ARROW-LAYER-HARDEN. Run from PROJ:
python3 work/kit-arrow-layer-harden/probe.py   (exit 0 = every case as expected)"""
import copy, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL

SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
def load(n): return json.load(open(os.path.join(SPEC, n + '.json')))
ARROWS, BOATS, LEADERS = load('arrows'), load('boats_map'), load('leaders')
HUB = json.load(open(os.path.join(ROOT, 'unit3-build', 'spec-hub-fill.json')))['hub']['point']
SIZE = load('sets')['grid']['instance']['size']

fails = []
def expect(name, fn, want_refuse, *words):
    try:
        r = fn()
    except Exception as e:
        if want_refuse and all(w.lower() in str(e).lower() for w in words):
            print('PASS', name, '-> refused:', str(e)[:140]); return
        print('FAIL', name, '-> raised', type(e).__name__, str(e)[:200]); fails.append(name); return
    if want_refuse:
        # verify_grid returns a problem list instead of raising
        if isinstance(r, list) and r and all(isinstance(s, str) for s in r) and all(any(w.lower() in s.lower() for s in r) for w in words):
            print('PASS', name, '-> problems:', r[:2]); return
        print('FAIL', name, '-> NOT refused, returned', repr(r)[:200]); fails.append(name)
    else:
        print('PASS', name, '-> accepted'); 

def plan_arrows(mut=None):
    a, b = copy.deepcopy(ARROWS), copy.deepcopy(BOATS)
    a.pop('overlap_episodes', None)   # live value is an unfilled TODO string (refused by name, other owner)
    if mut: mut(a, b)
    return AL.plan_arrows(a, b, HUB)
def plan_leaders(mut=None):
    l = copy.deepcopy(LEADERS)
    if mut: mut(l)
    return AL.plan_leaders(l)

# known-good live shapes
expect('live arrows+boats plan', lambda: plan_arrows(), False)
expect('live leaders plan', lambda: plan_leaders(), False)

# 1 verify_grid NaN/inf/bool/string entries
plan = {'hub': HUB, 'grid': {'size': SIZE}, 'arrows': []}
def mat(scale=1.0, off=None):
    m = [[scale if r == c else 0.0 for c in range(4)] for r in range(4)]
    m[3][3] = 1.0
    for r in range(3): m[r][3] = HUB[r]
    if off: m[off[0]][off[1]] = off[2]
    return m
expect('verify_grid honest hub+grid', lambda: AL.verify_grid(plan, mat(), mat(SIZE)), False)
for nm, m, which in [
    ('hub NaN scale', mat(off=(0, 0, float('nan'))), 'hub'),
    ('hub NaN origin', mat(off=(1, 3, float('nan'))), 'hub'),
    ('grid NaN scale', mat(SIZE, (2, 2, float('nan'))), 'grid'),
    ('grid inf entry', mat(SIZE, (0, 1, float('inf'))), 'grid'),
    ('hub bool entry', mat(off=(0, 1, True)), 'hub'),
    ('grid string entry', mat(SIZE, (1, 0, 'x')), 'grid'),
    ('hub last row NaN', mat(off=(3, 0, float('nan'))), 'hub'),
]:
    hub_m, grid_m = (m, mat(SIZE)) if which == 'hub' else (mat(), m)
    expect('KB verify_grid ' + nm, lambda h=hub_m, g=grid_m: AL.verify_grid(plan, h, g), True, which, 'finite')

# 2 leaders.defaults.keys value
expect('KB leaders.defaults.keys list', lambda: plan_leaders(lambda l: l['defaults'].__setitem__('keys', ['scale'])), True, 'defaults.keys')
expect('KB leaders.defaults.keys other prose', lambda: plan_leaders(lambda l: l['defaults'].__setitem__('keys', 'scale keys on every leader')), True, 'defaults.keys')
expect('KB leaders.defaults.keys dict', lambda: plan_leaders(lambda l: l['defaults'].__setitem__('keys', {'scale': 1})), True, 'defaults.keys')

# 3 defaults.seat.surface
expect('KB seat.surface other name', lambda: plan_arrows(lambda a, b: a['map_arrows']['defaults']['seat'].__setitem__('surface', 'floor')), True, 'seat.surface')
expect('KB seat.surface list', lambda: plan_arrows(lambda a, b: a['map_arrows']['defaults']['seat'].__setitem__('surface', ['tray'])), True, 'seat.surface')
expect('KB seat.surface number', lambda: plan_arrows(lambda a, b: a['map_arrows']['defaults']['seat'].__setitem__('surface', 3)), True, 'seat.surface')

# 4 extra keys boats_map rows / placement entries
expect('KB boats_map row extra key', lambda: plan_arrows(lambda a, b: b['boats'][0].__setitem__('colour', 'red')), True, 'boats_map', 'colour')
expect('KB placement entry extra key', lambda: plan_arrows(lambda a, b: list(a['history_axis_placement'].values())[0].__setitem__('z', 9)), True, 'history_axis_placement')

# 5 DOC_KEYS values that are lists of items (dicts), in arrows + leaders
expect('KB arrows patterns list of items', lambda: plan_arrows(lambda a, b: a.__setitem__('patterns', [{'id': 'extra arrow'}])), True, 'patterns')
expect('KB arrows known_bad list of items', lambda: plan_arrows(lambda a, b: a.__setitem__('known_bad', [{'id': 'x'}])), True, 'known_bad')
expect('KB leaders rules list of items', lambda: plan_leaders(lambda l: l.__setitem__('rules', [{'id': 'x'}])), True, 'rules')
expect('honest DOC patterns list of strings', lambda: plan_arrows(lambda a, b: a.__setitem__('patterns', ['P1', 'P2'])), False)

print('FAILS', fails)
sys.exit(1 if fails else 0)
