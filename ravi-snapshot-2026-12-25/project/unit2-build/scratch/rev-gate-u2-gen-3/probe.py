"""REV-GATE-U2-GEN-3 own probes: contract identity, FIX1/GEN provenance,
malformed shapes. In-memory mutations only; live files untouched."""
import copy, importlib.util, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
spec = importlib.util.spec_from_file_location(
    'gate', os.path.join(ROOT, 'unit2-build', 'gate_u2_gen.py'))
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
d = G.load()
meta0, fix0 = copy.deepcopy(d['meta']), copy.deepcopy(d['fix1'])
proof = json.load(open(os.path.join(ROOT, 'unit2-build/proof/gen-vs-fix1.json')))
proof.pop('gate_binding', None)
results = []

def record(name, fn):
    try:
        probs = fn()
        results.append((name, 'FAIL-named' if probs else 'PASS', str(probs[:1])[:160]))
    except Exception as e:
        results.append((name, 'CRASH %s: %s' % (type(e).__name__, e), ''))

def prov(mut):
    def f():
        d['meta'], d['fix1'] = copy.deepcopy(meta0), copy.deepcopy(fix0)
        mut(d['meta'], d['fix1'])
        try:
            return G.check_provenance(d)[0]
        finally:
            d['meta'], d['fix1'] = copy.deepcopy(meta0), copy.deepcopy(fix0)
    return f

def contract(mut):
    def f():
        c = copy.deepcopy(proof); mut(c)
        return G.compare_contract_problems(c, d)
    return f

# --- positive controls
record('live provenance', prov(lambda m, x: None))
record('live contract', contract(lambda c: None))

# --- contract identity (round-2 holes + novel)
record('required 42 copies row0', contract(lambda c: c.__setitem__('required', [c['required'][0]] * 42)))
record('required ok=1 int', contract(lambda c: c['required'][0].__setitem__('ok', 1)))
record('required row extra key', contract(lambda c: c['required'][0].__setitem__('extra', 1)))
record('points_judged=1', contract(lambda c: c['camera'].__setitem__('points_judged', 1)))
record('points_judged=True', contract(lambda c: c['camera'].__setitem__('points_judged', True)))
record('points_judged float exact', contract(lambda c: c['camera'].__setitem__('points_judged', 1060434.0)))
record('mapped deleted', contract(lambda c: c.__setitem__('mapped', {})))
record('mapped count True (CAM-RIG=1)', contract(lambda c: c['mapped']['U2-CAM-RIG'].__setitem__('count', True)))
record('n_fails=False', contract(lambda c: c.__setitem__('n_fails', False)))
record('n_fails=0.0', contract(lambda c: c.__setitem__('n_fails', 0.0)))
def fake_rows(c):
    for cat, e in c['mapped'].items():
        e['rows'] = [dict(key='FAKE | %s %d' % (cat, i), frames=[1, 1],
                          detail='fabricated %d' % i) for i in range(len(e['rows']))]
record('mapped rows fabricated identity (counts/lengths exact)', contract(fake_rows))
record('worst_px=0.0 fabricated', contract(lambda c: c['camera'].__setitem__('worst_px', 0.0)))
record('worst_px=tol exactly', contract(lambda c: c['camera'].__setitem__('worst_px', 0.05)))
record('stats compared bool-ish float', contract(lambda c: c['stats'].__setitem__('compared', 1161.0)))
record('required check renamed one char', contract(
    lambda c: c['required'][0].__setitem__('check', c['required'][0]['check'] + ' ')))

# --- provenance: round-2 holes spot-check
record('fix1 eval_mode fcurve', prov(lambda m, x: x.__setitem__('eval_mode', 'fcurve')))
record('fix1 not_evaluated +1 fake', prov(lambda m, x: x['not_evaluated'].append('Fake | x')))
record('fix1 not_evaluated -1', prov(lambda m, x: x['not_evaluated'].pop()))
record('fix1 shapes deleted', prov(lambda m, x: x.pop('shapes')))
record('fix1 res 640x360', prov(lambda m, x: x.__setitem__('res', [640, 360])))
record('shapes entry int (gen)', prov(lambda m, x: m['shapes'].__setitem__('mw.f32', 5)))
record('type value list (gen)', prov(lambda m, x: m['types'].__setitem__(m['keys'][0], ['MESH'])))

# --- provenance novel malformed / unvalidated fields
record('gen channels=5 int', prov(lambda m, x: m.__setitem__('channels', 5)))
record('gen channels=True', prov(lambda m, x: m.__setitem__('channels', True)))
record('gen keys=5 int', prov(lambda m, x: m.__setitem__('keys', 5)))
record('fix1 keys=5 int', prov(lambda m, x: x.__setitem__('keys', 5)))
record('gen types list', prov(lambda m, x: m.__setitem__('types', ['MESH'])))
record('gen shapes list', prov(lambda m, x: m.__setitem__('shapes', ['mw.f32'])))
record('gen not_evaluated dict', prov(lambda m, x: m.__setitem__('not_evaluated', {})))
record('fix1 late_keys list', prov(lambda m, x: x.__setitem__('late_keys', [])))
def meta_nonsense(m, x):
    for mm in (m, x):
        mm.update(job='NOPE', label='zzz', source='/tmp/other.blend',
                  method='hand-typed', look_mode='none', libraries=['//evil.blend'],
                  seconds=-5, camera_key='No such camera')
record('both metas job/label/source/method/look_mode/libraries/seconds/camera_key nonsense',
       prov(meta_nonsense))
def fix1_only_retype(m, x):
    only = [k for k in x['keys'] if k not in m['types'] and x['types'][k] == 'MESH']
    x['types'][only[0]] = 'EMPTY'
    print('  (fix1-only retyped:', only[0], ')')
record('fix1-only MESH->EMPTY', prov(fix1_only_retype))
def both_retype(m, x):
    k = [k for k in m['keys'] if k in x['types'] and m['types'][k] == 'MESH'][0]
    m['types'][k] = x['types'][k] = 'EMPTY'
    print('  (both retyped:', k, ')')
record('shared MESH->EMPTY both sides', prov(both_retype))
record('gen res float integral', prov(lambda m, x: m.__setitem__('res', [1280.0, 720.0])))
record('gen shapes dims float integral', prov(
    lambda m, x: m['shapes'].__setitem__('pres.u8', [2748.0, 1315.0])))
record('gen frames float', prov(lambda m, x: m.__setitem__('frames', [1.0, 2748])))
record('gen sha uppercase', prov(lambda m, x: (m.__setitem__('sha256_before', m['sha256_before'].upper()),
                                              m.__setitem__('sha256_after', m['sha256_after'].upper()))))

# --- check_compare malformed result containers (fake compare_fn, no write)
def cc(mut):
    def f():
        c = copy.deepcopy(proof); mut(c)
        return G.check_compare(d, compare_fn=lambda dd: c, write=False)[0]
    return f
record('check_compare required=int', cc(lambda c: c.__setitem__('required', 42)))
record('check_compare stats=list', cc(lambda c: c.__setitem__('stats', [1, 2])))
record('check_compare camera=list', cc(lambda c: c.__setitem__('camera', [1, 2])))
record('check_compare result=list', lambda: G.check_compare(
    d, compare_fn=lambda dd: [1], write=False)[0])

for name, verdict, detail in results:
    print('%-72s %s %s' % (name, verdict, detail))
