"""Extra hostile shapes for KIT-ARROW-LAYER-HARDEN. Run from PROJ: python3 work/kit-arrow-layer-harden/hostile.py"""
import copy, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
def load(n): return json.load(open(os.path.join(SPEC, n + '.json')))
ARROWS, BOATS, LEADERS = load('arrows'), load('boats_map'), load('leaders')
HUB = json.load(open(os.path.join(ROOT, 'unit3-build', 'spec-hub-fill.json')))['hub']['point']
fails = []
def expect(name, fn, want, *words):
    try:
        r = fn()
    except Exception as e:
        ok = want and all(w.lower() in str(e).lower() for w in words)
        print('PASS' if ok else 'FAIL', name, '->', type(e).__name__, str(e)[:130])
        if not ok: fails.append(name)
        return
    if want and isinstance(r, list) and r and all(isinstance(s, str) for s in r) \
            and all(any(w.lower() in s.lower() for s in r) for w in words):
        print('PASS', name, '->', r[:1]); return
    print('PASS' if not want else 'FAIL', name, '-> returned', repr(r)[:80])
    if want: fails.append(name)
def pa(mut):
    a, b = copy.deepcopy(ARROWS), copy.deepcopy(BOATS); a.pop('overlap_episodes', None); mut(a, b)
    return AL.plan_arrows(a, b, HUB)
def pl(mut):
    l = copy.deepcopy(LEADERS); mut(l); return AL.plan_leaders(l)

expect('arrows list', lambda: AL.plan_arrows([], BOATS, HUB), True, 'arrows.json')
expect('boats_map list', lambda: pa(lambda a, b: None) if False else AL.plan_arrows(
    {k: v for k, v in copy.deepcopy(ARROWS).items() if k != 'overlap_episodes'}, [], HUB), True, 'boats_map')
expect('defaults list', lambda: pa(lambda a, b: a['map_arrows'].__setitem__('defaults', [{'seat': {}}])), True, 'defaults')
expect('seat list', lambda: pa(lambda a, b: a['map_arrows']['defaults'].__setitem__('seat', ['tray'])), True, 'seat')
expect('leaders defaults list', lambda: pl(lambda l: l.__setitem__('defaults', [{'keys': 'none'}])), True, 'defaults')
expect('keys none-ish', lambda: pl(lambda l: l['defaults'].__setitem__('keys', 'none-ish, some scale')), True, 'defaults.keys')
expect('keys None value', lambda: pl(lambda l: l['defaults'].__setitem__('keys', None)), False)
expect('surface absent', lambda: pa(lambda a, b: a['map_arrows']['defaults']['seat'].pop('surface')), False)
expect('doc nested list of items', lambda: pa(lambda a, b: a.__setitem__('rules', {'x': [{'id': 1}]})), True, 'rules')
expect('doc number value', lambda: pa(lambda a, b: a.__setitem__('layer', 3)), True, 'layer')
expect('doc dict of prose', lambda: pa(lambda a, b: a.__setitem__('rules', {'x': 'prose', 'y': ['a', 'b']})), False)
plan = {'hub': HUB, 'grid': {'size': 0.6}, 'arrows': []}
I = [[1, 0, 0, HUB[0]], [0, 1, 0, HUB[1]], [0, 0, 1, HUB[2]], [0, 0, 0, 1]]
G = [[0.6, 0, 0, HUB[0]], [0, 0.6, 0, HUB[1]], [0, 0, 0.6, HUB[2]], [0, 0, 0, 1]]
expect('verify_grid None hub', lambda: AL.verify_grid(plan, None, G), True, 'hub', 'finite')
expect('verify_grid NaN plan hub', lambda: AL.verify_grid({'hub': [float('nan')] * 3, 'grid': {'size': 0.6}, 'arrows': []}, I, G), True, 'hub', 'finite')
expect('verify_grid NaN plan size', lambda: AL.verify_grid({'hub': HUB, 'grid': {'size': float('nan')}, 'arrows': []}, I, G), True, 'grid', 'finite')
expect('verify_grid huge int entry', lambda: AL.verify_grid(plan, [[10**400, 0, 0, HUB[0]]] + I[1:], G), True, 'hub')
print('FAILS', fails); sys.exit(1 if fails else 0)
