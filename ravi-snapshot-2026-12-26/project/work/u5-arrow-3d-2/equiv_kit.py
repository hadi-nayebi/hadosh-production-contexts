"""Equivalence harness (KIT-SETS-OPTIONAL / KIT-MULTI-HUB): run build_unit's real layer code path (kit/dryrun_build.run_spec,
recording fake bpy) and arrow_layer.plan_layer on FROZEN copies of the Unit 1-4 specs, and write one JSON per spec.
Usage (from PROJ): python3 work/kit-multi-hub/equiv.py OUTDIR. Compare two OUTDIRs with: diff -r A B."""
import json, os, sys, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.environ.get('EQUIV_KIT', os.path.join(ROOT, 'kit')))
F = os.path.join(ROOT, 'work', 'kit-multi-hub', 'frozen')
SPECS = [('u1-full', 'unit1-build/spec'), ('u2-full', 'unit2-build/spec'), ('u3-full', 'unit3-build/spec'),
         ('u3-c1', 'unit3-build/spec-chunk-0001-0842'), ('u4-full', 'unit4-build/spec')]
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
import dryrun_build as DR, arrow_layer as AL
for tag, rel in SPECS:
    d = os.path.join(F, rel)
    rec = {}
    try:
        rep = DR.run_spec(d)
        rec['dryrun'] = dict(ok=rep['ok'], layers=rep['layers'], log=rep['log'], accessed=rep['accessed'],
                             census=rep['census'], seed_problems=rep['seed_problems'])
    except Exception as e:
        rec['dryrun'] = 'CRASH %s: %s' % (type(e).__name__, e)
    try:
        p = AL.plan_layer(d)
        rec['plan_layer'] = p
    except Exception as e:
        rec['plan_layer'] = 'REFUSED %s: %s' % (type(e).__name__, e)
    s = json.dumps(rec, indent=1, sort_keys=True, default=str)
    open(os.path.join(out, tag + '.json'), 'w').write(s)
    print(tag, 'dryrun_ok', rec['dryrun']['ok'] if isinstance(rec['dryrun'], dict) else rec['dryrun'][:90],
          'plan', (type(rec['plan_layer']).__name__ if not isinstance(rec['plan_layer'], str) else rec['plan_layer'][:110]),
          'sha', hashlib.sha256(s.encode()).hexdigest()[:16])
