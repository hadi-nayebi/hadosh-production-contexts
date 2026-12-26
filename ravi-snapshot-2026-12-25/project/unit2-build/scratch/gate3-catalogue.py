"""Known-bad catalogue self-probe for GATE-U2-GEN-3 gate inputs.

Base = the scalar/container fields the gate judges in the gen/fix1
provenance metas + compare contract. The big identity containers
(keys/channels/types 1315-1705 entries, required 42 rows, mapped rows,
FIX1 not_evaluated 297) are filled from the live dump/proof by check():
catalogue generators deepcopy the base per mutant and OOM/time out on
the full metas (measured 2026-12-25 12:48 EST, OOM-killed); those
containers are enumerated per-shape in gate_u2_gen.py --selftest
(118 known-bads) instead. Surviving mutants triaged in ALLOW below.
"""
import copy, importlib.util, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import known_bad_shapes as KB
spec = importlib.util.spec_from_file_location(
    'gate', os.path.join(ROOT, 'unit2-build/gate_u2_gen.py'))
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
d = G.load()
rep = json.load(open(os.path.join(ROOT, 'unit2-build/proof/gen-vs-fix1.json')))
SMALL = ('eval_mode', 'frames', 'n_frames', 'res', 'late_keys', 'unreadable',
         'shapes', 'sha256_before', 'sha256_after', 'camera_key_exact')
base = {'gen': {k: copy.deepcopy(d['meta'][k]) for k in SMALL},
        'fix1': {k: copy.deepcopy(d['fix1'][k]) for k in SMALL},
        'compare': {k: copy.deepcopy(rep[k]) for k in
                    ('verdict', 'n_fails', 'fails', 'unmapped', 'frames',
                     'stats', 'camera')}}

def check(x):
    if not isinstance(x, dict) or set(x) != {'gen', 'fix1', 'compare'}:
        return False
    def fill(meta, live):
        if not isinstance(meta, dict):
            return meta
        filled = {k: live[k] for k in G.META_FIELDS if k not in SMALL}
        return dict(meta, **filled)
    comp = dict(x['compare'], job=rep['job'], required=rep['required'], mapped=rep['mapped']) \
        if isinstance(x['compare'], dict) else x['compare']
    probs = (G._side_provenance(d, 'gen', fill(x['gen'], d['meta']))[0]
             + G._side_provenance(d, 'fix1', fill(x['fix1'], d['fix1']))[0]
             + G.compare_contract_problems(comp, d))
    if isinstance(x['gen'], dict) and x['gen'].get('sha256_before') != d['blend_sha']:
        probs.append('gen sha != blend')
    if isinstance(x['fix1'], dict) and x['fix1'].get('sha256_before') != G.FIX1_SHA256:
        probs.append('fix1 sha != pinned reference')
    return not probs

ALLOW = {('tolerance_perturbation', 'compare.camera.worst_px value x(1+0.0005)'):
             'worst_px is a measured value judged <= tol_px; a within-tol '
             'perturbation is an equivalent mutant, not a hole',
         ('tolerance_perturbation', 'compare.camera.worst_px value x(1+0.004)'):
             'worst_px is a measured value judged <= tol_px; a within-tol '
             'perturbation is an equivalent mutant, not a hole'}
NA = ('duplicate_keep_last', 'boundary_and_span', 'timestamp_value',
      'matrix_improper', 'extent_vs_origin')

if __name__ == '__main__':
    if '--probe' in sys.argv:
        report = KB.probe(check, base)
        for sid, r in report.items():
            print('%-32s mutants %4d passed_wrong %d crashed %d na %s'
                  % (sid, r['mutants'], len(r['passed_wrong']),
                     len(r['crashed']), r['not_applicable']))
            for label in r['passed_wrong']:
                print('    SURVIVED', label)
            for label in r['crashed']:
                print('    CRASHED', label, r['crashed_detail'][label])
    else:
        report = KB.assert_all_fail(check, base, allow_surviving=ALLOW,
                                    allow_not_applicable=NA)
        tot = sum(r['mutants'] for r in report.values())
        print('CATALOGUE PASS', tot, 'mutants,',
              sum(len(r.get('allowed_surviving', [])) for r in report.values()),
              'allowed surviving (triaged), na:',
              [s for s, r in report.items() if r['not_applicable']])
