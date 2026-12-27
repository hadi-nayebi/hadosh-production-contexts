"""KIT-WIRE-ARROW-LAYER probes for arrow_layer.chunk_zero_map_ok / plan_layer on a chunk with zero map arrows."""
import sys, os, json, shutil, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'kit'))
import arrow_layer as AL
SRC = os.path.join(os.path.dirname(__file__), '..', '..', 'unit3-build', 'spec-chunk-0001-0842')
fails = []
def case(name, mutate, want_ok, want_msg=None):
    t = tempfile.mkdtemp(prefix='zm-'); d = os.path.join(t, 'spec'); shutil.copytree(SRC, d)
    os.symlink(os.path.abspath(os.path.join(SRC, '..', 'spec-hub-fill.json')), os.path.join(t, 'spec-hub-fill.json'))
    mutate(d)
    try:
        plan = AL.plan_layer(d); ok, msg = True, 'plan %s' % [p['id'] for p in plan['arrows']]
    except AL.LayerError as e:
        ok, msg = False, str(e)
    good = ok == want_ok and (want_msg is None or want_msg in msg)
    print('%-58s %s  %s' % (name, 'PASS' if good else 'FAIL', msg[:140]))
    if not good: fails.append(name)
    shutil.rmtree(t)
def j(d, n, f):
    p = os.path.join(d, n + '.json'); x = json.load(open(p)); f(x); json.dump(x, open(p, 'w'))
case('C1 scoped copy as written: history rods only', lambda d: None, True, "B023 EARLIER")
case('no SCOPE.json (full build) + empty map list refuses', lambda d: os.remove(os.path.join(d, 'SCOPE.json')), False, 'non-empty')
case('SCOPE kept_map_arrows non-empty refuses', lambda d: j(d, 'SCOPE', lambda s: s.update(kept_map_arrows=['galleon'])), False, 'disagree')
case('SCOPE names no skipped map arrow refuses', lambda d: j(d, 'SCOPE', lambda s: s.update(skipped=[r for r in s['skipped'] if 'map_arrows' not in str(r)])), False, 'names no skipped')
case('SCOPE range malformed refuses', lambda d: j(d, 'SCOPE', lambda s: s.update(range='1-842')), False, 'malformed')
case('boats_map still lists boats refuses', lambda d: j(d, 'boats_map', lambda b: b.update(boats=[{'boat': 'galleon', 'angle_deg': 10, 'length': 1}])), False, 'scope must drop both')
case('skipped rows as plain strings accepted', lambda d: j(d, 'SCOPE', lambda s: s.update(skipped=[r['row'] if isinstance(r, dict) else r for r in s['skipped']])), True)
case('map_arrows.items not a list refuses', lambda d: j(d, 'arrows', lambda a: a['map_arrows'].update(items={})), False, 'non-empty')
print('ZERO-MAP PROBES', 'ALL PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
