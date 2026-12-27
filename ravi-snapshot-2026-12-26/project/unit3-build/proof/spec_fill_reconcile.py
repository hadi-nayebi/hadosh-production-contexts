"""U3-SPEC-FILL reconciliation: every fill-map marker is filled-with-source,
an owned TODO row in spec/TODO-FILL.tsv, or a descriptive skeleton field the
merge proof (proof/spec-merge.json) declares dropped at merge, with every
copied successor key present in the merged spec. Read-only.

The skeleton named camera rig inputs (rig.moves, rig.keys) that merge-2
replaced with the fitted rig the builder reads (camera_rail, dolly_keys, ...);
the merge proof records them under camera.dropped_descriptive. A marker under
a declared-dropped key counts dropped only while that key stays absent and
every camera.copied key is present -- the declaration is read from the merge
proof, never a hand exemption list here, and a stale declaration fails.
Optional argv[1] is the unit dir (default: this script's parent's parent),
so known-bad plants run on a temp copy."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
U3 = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, '..'))

def fail(msg):
    print('FAIL', msg)
    sys.exit(1)

def load(path, what):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError) as e:
        fail('%s unreadable: %s (%s)' % (what, path, e))

fmap = load(os.path.join(U3, 'spec-fill-map.json'), 'fill map')
rows = fmap.get('rows') if isinstance(fmap, dict) else None
if not isinstance(rows, list) or not rows:
    fail('fill map rows missing or not a non-empty list')
paths = [r.get('path') if isinstance(r, dict) else None for r in rows]
if any(not isinstance(p, str) or not p for p in paths):
    fail('fill map row without a path string')
if len(set(paths)) != len(paths):
    fail('fill map duplicate marker paths: %s' %
         sorted(p for p in set(paths) if paths.count(p) > 1))

spec = {}
specdir = os.path.join(U3, 'spec')
try:
    names = sorted(os.listdir(specdir))
except OSError as e:
    fail('spec dir unreadable: %s (%s)' % (specdir, e))
for f in names:
    if f.endswith('.json') and f not in ('CONSUMED-PINS.json', 'catalogue-allow.json'):
        spec[f] = load(os.path.join(specdir, f), 'spec file')
try:
    with open(os.path.join(specdir, 'TODO-FILL.tsv')) as fh:
        tsv = {l.split('\t')[0] for l in fh if l.strip()}
except OSError as e:
    fail('TODO-FILL.tsv unreadable (%s)' % e)

# Merge declaration: absent proof = pre-merge shape, markers must all resolve.
dropped_keys, copied_keys = [], []
merge_path = os.path.join(U3, 'proof', 'spec-merge.json')
if os.path.exists(merge_path):
    merge = load(merge_path, 'merge proof')
    cam = merge.get('camera') if isinstance(merge, dict) else None
    if not isinstance(cam, dict):
        fail('merge proof camera section missing or not an object')
    for field in ('dropped_descriptive', 'copied'):
        v = cam.get(field)
        if not isinstance(v, list) or any(not isinstance(x, str) or not x for x in v):
            fail('merge proof camera.%s is not a list of key strings' % field)
    dropped_keys, copied_keys = cam['dropped_descriptive'], cam['copied']
    if len(set(dropped_keys)) != len(dropped_keys) or set(dropped_keys) & set(copied_keys):
        fail('merge proof camera dropped/copied keys overlap or repeat')

def get(path):
    f, rest = path.split('.json', 1)
    node = spec[f + '.json']
    if rest.startswith('.inputs.'):
        return node['inputs'][rest[len('.inputs.'):]]
    toks = []
    cur = ''
    for ch in rest.lstrip('.'):
        if ch == '.':
            if cur: toks.append(cur); cur = ''
        elif ch == '[':
            if cur: toks.append(cur); cur = ''
        elif ch == ']':
            toks.append(int(cur)); cur = ''
        else:
            cur += ch
    if cur: toks.append(cur)
    for t in toks:
        node = node[t]
    return node

rig = spec.get('camera.json', {}).get('rig') if isinstance(spec.get('camera.json'), dict) else None
filled, owned, dropped, bad = [], [], [], []
for p in paths:
    # consumer rename (KIT-BUILD-ARROWS-GRID-2): leader look route is
    # `material` (a library name), `colour` refused by arrow_layer.plan_leaders
    q = p
    if q.startswith('leaders.json.items[') and q.endswith('].colour'):
        q = q[:-len('colour')] + 'material'
    try:
        v = get(q)
    except Exception as e:
        # A declared-dropped descriptive key: absent by merge declaration,
        # proven only while every copied successor key is present.
        key = None
        if q.startswith('camera.json.rig.'):
            key = q[len('camera.json.rig.'):].split('.')[0].split('[')[0]
        if key in dropped_keys and isinstance(rig, dict) and key not in rig:
            missing = [k for k in copied_keys if k not in rig]
            if missing:
                bad.append((p, 'declared dropped but copied successor keys missing: %s' % missing))
            elif p in tsv:
                bad.append((p, 'dropped at merge but still in TODO-FILL.tsv'))
            else:
                dropped.append(p)
        else:
            bad.append((p, repr(e)))
        continue
    if isinstance(v, str) and v.startswith('TODO_DUMP'):
        owned.append(p)
        if p not in tsv:
            bad.append((p, 'owned TODO not in TODO-FILL.tsv'))
    else:
        filled.append(p)
        if p in tsv:
            bad.append((p, 'filled but still in TODO-FILL.tsv'))
for key in dropped_keys:
    if isinstance(rig, dict) and key in rig:
        bad.append(('camera.json.rig.' + key, 'declared dropped at merge but present in merged spec'))
extra = tsv - set(owned)
if extra:
    bad.append(('TODO-FILL.tsv', 'rows not owned markers: %s' % sorted(extra)))
print('markers %d filled %d owned %d dropped %d bad %s' %
      (len(paths), len(filled), len(owned), len(dropped), bad))
for p in owned:
    print('OWNED', p)
for p in dropped:
    print('DROPPED', p)
sys.exit(1 if bad or len(filled) + len(owned) + len(dropped) != len(paths) else 0)
