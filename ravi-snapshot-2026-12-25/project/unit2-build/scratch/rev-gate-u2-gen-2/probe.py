"""REV-GATE-U2-GEN-2 probes: novel shapes beyond builder selftest. In-memory only."""
import copy, importlib.util, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
spec = importlib.util.spec_from_file_location('gate', os.path.join(ROOT, 'unit2-build/gate_u2_gen.py'))
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
d = G.load(); m = d['meta']
results = []
def probe(name, fn, mutate, restore):
    mutate()
    try:
        probs, _ = fn(d); out = 'FAIL(named): ' + probs[0][:110] if probs else 'PASS'
    except Exception as e:
        out = 'CRASH %s: %s' % (type(e).__name__, str(e)[:110])
    finally:
        restore()
    results.append((name, out)); print('%-58s %s' % (name, out))

# provenance novel shapes
saved = m['shapes']['mw.f32']
probe('shapes mw dims float integral', G.check_provenance,
      lambda: m['shapes'].__setitem__('mw.f32', [float(x) for x in saved]),
      lambda: m['shapes'].__setitem__('mw.f32', saved))
probe('shapes mw dims bool-ish [2748,1315,True]', G.check_provenance,
      lambda: m['shapes'].__setitem__('mw.f32', [d['F'], d['N'], True]),
      lambda: m['shapes'].__setitem__('mw.f32', saved))
probe('shapes mw = 123 (non-container)', G.check_provenance,
      lambda: m['shapes'].__setitem__('mw.f32', 123),
      lambda: m['shapes'].__setitem__('mw.f32', saved))
probe('shapes mw = dict', G.check_provenance,
      lambda: m['shapes'].__setitem__('mw.f32', {'a': 1}),
      lambda: m['shapes'].__setitem__('mw.f32', saved))
mesh_key = next(k for k in m['keys'] if m['types'][k] == 'MESH' and k in d['fix1']['types'])
probe('type value = [MESH] unhashable', G.check_provenance,
      lambda: m['types'].__setitem__(mesh_key, ['MESH']),
      lambda: m['types'].__setitem__(mesh_key, 'MESH'))
probe('type value = GREASEPENCIL (Blender 4.3 vocab?)', G.check_provenance,
      lambda: m['types'].__setitem__(mesh_key, 'GREASEPENCIL'),
      lambda: m['types'].__setitem__(mesh_key, 'MESH'))
# fix1 (reference) provenance: gate hashes it, does it validate it?
fx = d['fix1']; saved_fx = {k: fx.get(k) for k in ('eval_mode', 'not_evaluated', 'shapes', 'res')}
def mut_fx():
    fx['eval_mode'] = 'fcurve'; fx['not_evaluated'] = ['X']; fx.pop('shapes', None); fx['res'] = [640, 360]
def res_fx(): fx.update(saved_fx)
probe('FIX1 eval_mode=fcurve+not_evaluated+no shapes+res 640', G.check_provenance, mut_fx, res_fx)
probe('FIX1 types extra fake key FOO', G.check_provenance,
      lambda: fx['types'].__setitem__('No such key', 'FOO'),
      lambda: fx['types'].pop('No such key'))
# camera_key_exact pointing at the non-scene base camera
saved_ck = m['camera_key_exact']
probe('camera_key_exact = base camera (not scene.camera)', G.check_camera,
      lambda: m.__setitem__('camera_key_exact', 'Camera | Wide \u2192 Tray'),
      lambda: m.__setitem__('camera_key_exact', saved_ck))
# presence: declared reason empty
decl = 'B007 | LANGUAGE MODELS'; saved_decl = G.PRESENCE_DECLARED[decl]
probe('declared presence reason empty string', G.check_presence,
      lambda: G.PRESENCE_DECLARED.__setitem__(decl, (1, '')),
      lambda: G.PRESENCE_DECLARED.__setitem__(decl, saved_decl))
# fades: measured_alpha alpha as strings / frames bool
fs = d['spec']['fades']; ma0 = fs['measured_alpha']
probe('measured_alpha alpha strings', G.check_fades,
      lambda: fs.__setitem__('measured_alpha', dict(ma0, alpha=['0.5'] * len(ma0['alpha']))),
      lambda: fs.__setitem__('measured_alpha', ma0))
# compare contract identity pinning (rep from live proof file, no rerun)
rep0 = json.load(open(os.path.join(ROOT, 'unit2-build/proof/gen-vs-fix1.json')))
def cprobe(name, mutate):
    bad = copy.deepcopy(rep0); mutate(bad)
    try:
        probs = G.compare_contract_problems(bad, d)
        out = 'FAIL(named): ' + probs[0][:110] if probs else 'PASS'
    except Exception as e:
        out = 'CRASH %s: %s' % (type(e).__name__, str(e)[:110])
    results.append((name, out)); print('%-58s %s' % (name, out))
cprobe('contract live rep (control)', lambda b: None)
cprobe('contract required = 42 copies of row0', lambda b: b.update(required=[copy.deepcopy(b['required'][0])] * 42))
cprobe('contract points_judged = 1', lambda b: b['camera'].update(points_judged=1))
cprobe('contract points_judged = True', lambda b: b['camera'].update(points_judged=True))
cprobe('contract mapped deleted', lambda b: b.pop('mapped', None))
cprobe('contract mapped counts all zero', lambda b: b.update(mapped={k: {'count': 0, 'rows': []} for k in b['mapped']}))
cprobe('contract camera worst_frame deleted', lambda b: b['camera'].pop('worst_frame', None))
cprobe('contract n_fails = False', lambda b: b.update(n_fails=False))
cprobe('contract required row ok = 1 (int)', lambda b: b['required'][0].update(ok=1))
cprobe('contract stats keys_ref drifted', lambda b: b['stats'].update(keys_ref=1))
print('PROBES DONE', len(results))
