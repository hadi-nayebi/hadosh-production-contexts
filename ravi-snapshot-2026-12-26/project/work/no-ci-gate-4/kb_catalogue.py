"""KIT-BUILD-NO-CI-GATE-4: known-bad catalogue (ops/known_bad_shapes) on the four round-4 verdict readers of film_gate:
proof_problem (n_fails etc.), gen_seal_problem (dump header seal), inputs_shape_problem+inputs_problem (pin inputs),
trace_problem (open-trace). Live files are only READ (Unit 2 spec inputs, Unit 2 pin/gen.json header); the seal check
uses a throwaway dump folder under work/no-ci-gate-4."""
import json, os, sys, tempfile, hashlib, shutil
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(P, 'draft')); sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import film_gate as G
import known_bad_shapes as kb
W = tempfile.mkdtemp(prefix='kb4-', dir=os.path.join(P, 'work', 'no-ci-gate-4'))
mode = sys.argv[1] if len(sys.argv) > 1 else 'probe'
def run(name, check, base, **kw):
    kw = dict(kw)
    if mode == 'probe':
        r = kb.probe(check, base)
        r = {k: {'passed_wrong': v['passed_wrong'], 'crashed': v['crashed']} for k, v in r.items() if isinstance(v, dict) and (v.get('passed_wrong') or v.get('crashed'))} if isinstance(r, dict) else r
        surv = [(m['shape'], m['label']) for m in r.get('mutants', []) if m.get('outcome') == 'survived'] if isinstance(r, dict) else r
        print(name, json.dumps(r, default=str)[:3000])
    else:
        na = tuple(sid for sid, v in kb.probe(check, base).items() if isinstance(v, dict) and v.get('not_applicable'))
        rep = kb.assert_all_fail(check, base, allow_not_applicable=na, **kw)
        n = sum(v.get('mutants', 0) for v in rep.values() if isinstance(v, dict))
        print('%s assert_all_fail OK: %d mutants, %d equivalent allowed, not applicable (no such structure in this input): %s'
              % (name, n, len(kw.get('allow_surviving', {})), ', '.join(na)))
PROOF_KW = SEAL_KW = INPUTS_KW = TRACE_KW = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kb_allows.py')).read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kb_allows.py')) else None
try:
    # A proof
    pin = {'proof_job': 'U2-COMPARE'}; m = {'start': 1, 'end': 598}
    def proof_ok(x):
        p = os.path.join(W, 'proof.json'); json.dump(x, open(p, 'w')); return G.proof_problem(p, pin, m) is None
    run('proof', proof_ok, **PROOF_KW, base={'job': 'U2-COMPARE', 'verdict': 'PASS', 'n_fails': 0, 'frames': [1, 2748]})
    # B seal
    dd = os.path.join(W, 'dump'); os.makedirs(dd)
    seal = {}
    for x in G.DATA_EXT:
        open(os.path.join(dd, 'gen.' + x), 'wb').write(x.encode() * 4); seal['gen.' + x] = hashlib.sha256(x.encode() * 4).hexdigest()
    def seal_ok(h):
        return isinstance(h, dict) and G.gen_seal_problem(dd, 'gen', h) is None
    sizes = {x: [len(x) * 4 // G.DATA_ITEMSIZE[x]] for x in G.DATA_EXT}
    base_h = {'sha256_before': 'b' * 64, 'sha256_after': 'b' * 64, 'frames': [1, 2], 'keys': ['k1', 'k2'], 'shapes': sizes, 'files_sha256': seal}
    base_h['head_sha256'] = G.head_digest(base_h)
    run('seal', seal_ok, base_h, **SEAL_KW)
    # C pin inputs (live Unit 2 pin, read only)
    live = json.load(open(os.path.join(P, 'draft', 'u2', 'compare.json')))
    def inputs_ok(x):
        if not isinstance(x, dict) or set(x) != {'inputs_sha256'}:
            return False
        p = dict(live, inputs_sha256=x['inputs_sha256'])
        return G.inputs_shape_problem(p) is None and G.inputs_problem(p, 'after') is None
    run('inputs', inputs_ok, {'inputs_sha256': live['inputs_sha256']}, **INPUTS_KW)
    # D trace (live Unit 2 pin, read only)
    rd = lambda r: os.path.join(P, r)
    proof = os.path.join(W, 'proof.json')
    base_t = {'reads': [rd(live['script'])] + [rd(r) for r in live['inputs_sha256']] + [rd('unit2-build/dump/gen.json'), rd('unit2-build/dump/gen.mw.f32'), rd('unit2-build/dump/fix1.json')],
              'processes': [], 'listings': [], 'writes': [proof], 'exit': 0,
              'script': os.path.join(P, live['script']), 'cwd': P, 'pycache_prefix': '/tmp/fg-pyc-x/'}
    def trace_ok(t):
        p = os.path.join(W, 'trace.json'); json.dump(t, open(p, 'w')); return G.trace_problem(p, live, proof) is None
    if mode != 'probe' and 'TRACE_LATE' in globals():
        TRACE_KW = {'allow_surviving': _allows(trace_ok, base_t, _trace_reason)}
    run('trace', trace_ok, base_t, **TRACE_KW)
finally:
    shutil.rmtree(W, ignore_errors=True)
