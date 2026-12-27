"""U3-SPEC-FILL reconciliation: every one of the 128 fill-map markers is now
filled-with-source or an owned TODO row in spec/TODO-FILL.tsv. Read-only."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
U3 = os.path.normpath(os.path.join(HERE, '..'))
fmap = json.load(open(os.path.join(U3, 'spec-fill-map.json')))
rows = fmap['rows']
assert len(rows) == 128, len(rows)
spec = {}
for f in os.listdir(os.path.join(U3, 'spec')):
    if f.endswith('.json') and f not in ('CONSUMED-PINS.json', 'catalogue-allow.json'):
        spec[f] = json.load(open(os.path.join(U3, 'spec', f)))
tsv = {l.split('\t')[0] for l in open(os.path.join(U3, 'spec', 'TODO-FILL.tsv')) if l.strip()}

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

filled, owned, bad = [], [], []
for r in rows:
    p = r['path']
    # consumer rename (KIT-BUILD-ARROWS-GRID-2): leader look route is
    # `material` (a library name), `colour` refused by arrow_layer.plan_leaders
    if p.startswith('leaders.json.items[') and p.endswith('].colour'):
        p = p[:-len('colour')] + 'material'
    try:
        v = get(p)
    except Exception as e:
        bad.append((p, repr(e))); continue
    if isinstance(v, str) and v.startswith('TODO_DUMP'):
        owned.append(p)
        if p not in tsv:
            bad.append((p, 'owned TODO not in TODO-FILL.tsv'))
    else:
        filled.append(p)
        if p in tsv:
            bad.append((p, 'filled but still in TODO-FILL.tsv'))
extra = tsv - set(owned)
if extra:
    bad.append(('TODO-FILL.tsv', 'rows not owned markers: %s' % sorted(extra)))
print('markers 128 filled %d owned %d bad %s' % (len(filled), len(owned), bad))
for p in owned:
    print('OWNED', p)
sys.exit(1 if bad or len(filled) + len(owned) != 128 else 0)
