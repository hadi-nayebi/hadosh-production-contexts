"""Known-bad probes: each plant must be caught by the same predicates check_c3.py uses (temp copies only)."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3lib as L
base = {n: L.spec(n) for n in ('anim.json', 'look.json', 'u4-hide-render.json', 'intended-differences.json')}
fill = L.J(os.path.join(L.U4, 'spec-rows-C3-fill.json'))
results = []
def probe(name, entries, predicate):
    try:
        specs = L.c2lib.apply(entries, base)
        caught = not predicate(specs)
    except Exception as e:
        caught = True
    results.append((name, caught)); print(name, 'CAUGHT' if caught else 'SURVIVED')

def fourth_ok(s):
    c = L.channel(s, 'anim.json', 'B046 | FOURTH underline', 'scale', 0)
    return L.eval_keys(c['keys'], 1599) == 1.0 and all(
        L.eval_keys(c['keys'], f) == 0.0 for f in range(1299, 1592)) \
        and s['u4-hide-render.json']['objects']['Indicator | FOURTH']['runs'][0][0] == 1592
def register_ok(s):
    return s['u4-hide-render.json']['objects']['Ink | SIZE.001']['runs'][0][0] == 1325
def cutter_dim_ok(s):
    for p in base['look.json']['params']:
        if p['owner'].startswith('Map | cutter | ') and not p['owner'].endswith('| ink'):
            got = L.channel(s, 'look.json', p['owner'], p['path'], p['index'])
            want = L.eval_keys(p['keys'], 1298)
            if any(abs(L.eval_keys(got['keys'], f) - want) > 1e-9 for f in range(1299, 1963)):
                return False
    return True

probe('good fill passes predicates', fill['entries'],
      lambda s: fourth_ok(s) and register_ok(s) and cutter_dim_ok(s))
results[-1] = (results[-1][0], not results[-1][1])  # good fill must NOT be caught
probe('drop BT-2 entries (v3 early FOURTH)', [e for e in fill['entries'] if e['row'] != 'BT-2'], fourth_ok)
probe('drop SO-3 entries (register f1305)', [e for e in fill['entries'] if e['row'] != 'SO-3'], register_ok)
probe('drop one cutter channel (glow left focus)',
      [e for e in fill['entries'] if not (e['row'] == 'CUTTER-DIM' and 'glow' in e['select'].get('owner',''))],
      cutter_dim_ok)
mut = copy.deepcopy(fill['entries'])
for e in mut:
    if e['row'] == 'CUTTER-DIM' and e['op'] == 'splice_keys':
        for k in e['value']:
            k['co'][1] += 0.2; k['hl'][1] += 0.2; k['hr'][1] += 0.2
probe('cutter values shifted toward focus (silent option B)', mut, cutter_dim_ok)
mut = copy.deepcopy(fill['entries'])
for e in mut:
    if e['row'] == 'BT-2' and e['op'] == 'replace_runs':
        e['value'][0][0] = 1531
probe('FOURTH hide start back to f1531', mut, fourth_ok)
# hostile shapes refuse by name through c3lib.J / channel
for name, fn in [('missing fill file', lambda: L.J('/nonexistent/spec-rows-C3-fill.json')),
                 ('unknown channel', lambda: L.channel(base, 'anim.json', 'Nope', 'scale', 0))]:
    try:
        fn(); print(name, 'SURVIVED'); results.append((name, False))
    except L.Refused as e:
        print(name, 'CAUGHT refused by name:', e); results.append((name, True))
bad = [n for n, ok in results if not ok]
print('PROBES', 'ALL OK' if not bad else 'BAD %s' % bad, 'cases', len(results))
sys.exit(1 if bad else 0)
