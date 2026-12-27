"""Reviewer plants for REV-KIT-ARROW-LAYER-HARDEN. Run from PROJ."""
import copy, json, os, sys
from decimal import Decimal
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
def load(n): return json.load(open(os.path.join(SPEC, n + '.json')))
ARROWS, BOATS, LEADERS = load('arrows'), load('boats_map'), load('leaders')
HUB = json.load(open(os.path.join(ROOT, 'unit3-build', 'spec-hub-fill.json')))['hub']['point']
fails, notes = [], []
def expect(name, fn, want, *words):
    try:
        r = fn()
    except Exception as e:
        ok = want and all(w.lower() in str(e).lower() for w in words)
        print('PASS' if ok else 'FAIL', name, '->', type(e).__name__, str(e)[:120])
        if not ok: fails.append(name)
        return
    if want and isinstance(r, list) and r and all(any(w.lower() in s.lower() for s in r) for w in words):
        print('PASS', name, '->', r[:1]); return
    print('PASS' if not want else 'FAIL', name, '-> returned', repr(r)[:90])
    if want: fails.append(name)
def note(name, fn):
    try:
        r = fn(); print('NOTE', name, '-> returned', repr(r)[:110]); notes.append((name, repr(r)[:110]))
    except Exception as e:
        print('NOTE', name, '->', type(e).__name__, str(e)[:110]); notes.append((name, type(e).__name__ + ' ' + str(e)[:110]))
def pa(mut):
    a, b = copy.deepcopy(ARROWS), copy.deepcopy(BOATS); a.pop('overlap_episodes', None); mut(a, b)
    return AL.plan_arrows(a, b, HUB)
def pl(mut):
    l = copy.deepcopy(LEADERS); mut(l); return AL.plan_leaders(l)

# falsy wrong-shape containers (builder hostile used truthy lists only)
note('defaults []', lambda: pa(lambda a, b: a['map_arrows'].__setitem__('defaults', [])))
note('defaults 0', lambda: pa(lambda a, b: a['map_arrows'].__setitem__('defaults', 0)))
note('seat []', lambda: pa(lambda a, b: a['map_arrows']['defaults'].__setitem__('seat', [])))
note('seat ""', lambda: pa(lambda a, b: a['map_arrows']['defaults'].__setitem__('seat', '')))
note('leaders defaults []', lambda: pl(lambda l: l.__setitem__('defaults', [])))
note('leaders defaults 0', lambda: pl(lambda l: l.__setitem__('defaults', 0)))
# vocabulary variants
expect('keys NONE', lambda: pl(lambda l: l['defaults'].__setitem__('keys', 'NONE')), True, 'defaults.keys')
expect('keys leading space', lambda: pl(lambda l: l['defaults'].__setitem__('keys', ' none')), True, 'defaults.keys')
note('keys none + contradictory prose', lambda: pl(lambda l: l['defaults'].__setitem__('keys', 'none scale keys on every leader')))
expect('surface Tray', lambda: pa(lambda a, b: a['map_arrows']['defaults']['seat'].__setitem__('surface', 'Tray')), True, 'seat.surface')
expect('surface True', lambda: pa(lambda a, b: a['map_arrows']['defaults']['seat'].__setitem__('surface', True)), True, 'seat.surface')
note('surface None', lambda: pa(lambda a, b: a['map_arrows']['defaults']['seat'].__setitem__('surface', None)))
# doc prose shapes
note('patterns []', lambda: pa(lambda a, b: a.__setitem__('patterns', [])))
expect('patterns [[]]', lambda: pa(lambda a, b: a.__setitem__('patterns', [[]])), True, 'patterns', 'prose')
expect('known_bad dict of items', lambda: pa(lambda a, b: a.__setitem__('known_bad', {'x': [{'id': 1}]})), True, 'known_bad', 'prose')
expect('_status number', lambda: pa(lambda a, b: a.__setitem__('_status', 3)), True, '_status', 'prose')
expect('leaders patterns items', lambda: pl(lambda l: l.__setitem__('patterns', [{'id': 1}])), True, 'patterns', 'prose')
note('boats_map top-level doc items', lambda: pa(lambda a, b: b.__setitem__('patterns', [{'id': 1}])))
note('boats_map top-level extra key', lambda: pa(lambda a, b: b.__setitem__('colour', 'red')))
# extra keys wearing doc names
expect('boat row patterns key', lambda: pa(lambda a, b: b['boats'][0].__setitem__('patterns', ['x'])), True, 'boats_map')
expect('placement rules key', lambda: pa(lambda a, b: list(a['history_axis_placement'].values())[0].__setitem__('rules', ['x'])), True, 'history_axis_placement')
# verify_grid shapes
plan = {'hub': HUB, 'grid': {'size': 0.6}, 'arrows': []}
I = [[1, 0, 0, HUB[0]], [0, 1, 0, HUB[1]], [0, 0, 1, HUB[2]], [0, 0, 0, 1]]
G = [[0.6, 0, 0, HUB[0]], [0, 0.6, 0, HUB[1]], [0, 0, 0.6, HUB[2]], [0, 0, 0, 1]]
expect('honest verify_grid clean', lambda: AL.verify_grid(plan, I, G), False)
expect('Decimal NaN entry', lambda: AL.verify_grid(plan, [[Decimal('NaN'), 0, 0, HUB[0]]] + I[1:], G), True, 'hub', 'finite')
expect('row as string', lambda: AL.verify_grid(plan, ['abcd'] + I[1:], G), True, 'hub', 'finite')
expect('5-row hub', lambda: AL.verify_grid(plan, I + [[0, 0, 0, 1]], G), True, 'hub', 'finite')
expect('bool plan size', lambda: AL.verify_grid({'hub': HUB, 'grid': {'size': True}, 'arrows': []}, I, G), True, 'grid', 'finite')
expect('string plan size', lambda: AL.verify_grid({'hub': HUB, 'grid': {'size': '0.6'}, 'arrows': []}, I, G), True, 'grid', 'finite')
expect('bool plan hub entry', lambda: AL.verify_grid({'hub': [True, HUB[1], HUB[2]], 'grid': {'size': 0.6}, 'arrows': []}, I, G), True, 'hub', 'finite')
note('plan missing grid', lambda: AL.verify_grid({'hub': HUB, 'arrows': []}, I, G))
note('plan missing hub', lambda: AL.verify_grid({'grid': {'size': 0.6}, 'arrows': []}, I, G))
note('reflected grid diag(-.6,.6,.6)', lambda: AL.verify_grid(plan, I, [[-0.6, 0, 0, HUB[0]]] + G[1:]))
note('reflected hub diag(-1,1,1)', lambda: AL.verify_grid(plan, [[-1, 0, 0, HUB[0]]] + I[1:], G))
print('FAILS', fails); print('NOTES', len(notes))
sys.exit(1 if fails else 0)
