"""Frozen Units 1-4 equiv with KIT-DASH-DRYRUN-IDENTITY's three fake additions
removed in-process (Identity, FakeModifiers.__getitem__, FakeVar type/targets),
everything else identical to the live kit. Compare against frozen-after/."""
import json, os, sys, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import dryrun_build as DR, arrow_layer as AL
del DR.FakeMatrix.Identity
del DR.FakeModifiers.__getitem__
DR.FakeVar.type = 'SINGLE_PROP'   # plain attr: assignment no longer resizes targets
F = os.path.join(ROOT, 'work', 'kit-multi-hub', 'frozen')
SPECS = [('u1-full', 'unit1-build/spec'), ('u2-full', 'unit2-build/spec'), ('u3-full', 'unit3-build/spec'),
         ('u3-c1', 'unit3-build/spec-chunk-0001-0842'), ('u4-full', 'unit4-build/spec')]
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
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
        rec['plan_layer'] = AL.plan_layer(d)
    except Exception as e:
        rec['plan_layer'] = 'REFUSED %s: %s' % (type(e).__name__, e)
    s = json.dumps(rec, indent=1, sort_keys=True, default=str)
    open(os.path.join(out, tag + '.json'), 'w').write(s)
    print(tag, 'sha', hashlib.sha256(s.encode()).hexdigest()[:16])
