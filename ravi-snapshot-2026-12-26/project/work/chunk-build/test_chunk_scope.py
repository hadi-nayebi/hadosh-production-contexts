"""Tests for kit/chunk_scope.py (KIT-CHUNK-SCOPED-BUILD). Plain Python, seconds.
Kept OUT of kit/ on purpose: kit/ci.py discovery fails CI on an unlisted kit/test_*.py, and ci.py is being edited by
other jobs right now; the ci.py owner adds this file to CHECKS (flagged in the job report).
Run: python3 work/chunk-build/test_chunk_scope.py"""
import copy, glob, json, os, re, sys, tempfile
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.environ.get('CSDIR', os.path.join(ROOT, 'kit')))
import chunk_scope as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SPANS = json.load(open(os.path.join(HERE, 'drawn-spans-v6.json')))['spans']   # from drawn_spans.py, same rule
FAIL = []


def load(d):
    return {f[:-5]: json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d))
            if f.endswith('.json') and f not in C.NOT_SPEC}


def ok(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' -- ' + str(detail) if detail and not cond else ''))
    if not cond:
        FAIL.append(name)


def refuses(name, fn, must):
    try:
        fn()
    except C.ScopeError as e:
        ok(name, re.search(must, str(e)) is not None, 'wrong reason: %s' % str(e)[:200]); return
    ok(name, False, 'did not refuse')


U3 = load(os.path.join(ROOT, 'unit3-build', 'spec'))
# the C1 probe base: live spec with ONLY in-range rows filled the way merge will (camera rig rows + label_rescale);
# boats_map / overlap_episodes stay TODO exactly as in the live spec.
base = copy.deepcopy(U3)
cf = json.load(open(os.path.join(ROOT, 'unit3-build', 'spec-camera-fill.json')))
for k, v in cf['rig'].items():
    if k not in ('method', 'moves', 'keys'):
        base['camera']['rig'][k] = v
base['assets']['label_rescale'] = {}

# 1. C1 builds with later-chunk TODOs present
sp, rep = C.plan_scope(base, 1, 842, SPANS)
rows = [s['row'] for s in rep['skipped']]
ok('C1 scope passes with boats_map/overlap TODO (out of range)', True)
ok('C1 skips all 12 map arrows', sum(r.startswith('arrows.map_arrows.items[') for r in rows) == 12, rows)
ok('C1 skips boats_map + overlap + reframe', {'boats_map.boats', 'arrows.overlap_episodes',
                                              'camera.rig.reframe_for_map_true_xy'} <= set(rows), rows)
ok('C1 keeps galleon leader (drawn 203-2469)', [i['id'] for i in sp['leaders']['more_items']] == ['Leader | galleon'])
ok('C1 skips the three late leaders', {'leaders.items[B035 | Copper line]', 'leaders.items[Leader thread | houseboat]',
                                       'leaders.items[Leader thread | carrack]'} <= set(rows))
ok('C1 keeps history axis whole', sp['arrows']['history_axis'] == base['arrows']['history_axis'])
untouched = [n for n in base if n not in ('arrows', 'boats_map', 'leaders', 'camera') and sp[n] != base[n]]
ok('C1 every other layer kept whole', not untouched, untouched)
ok('post-build rows listed, not refused', sorted(x['row'] for x in rep['post_build_rows'])
   == ['camera.proof.worst_px', 'u3-hide-render.intended_diff_frames'])
ok('source dict not mutated', base['boats_map']['boats'] == U3['boats_map']['boats'])

# 2. known-bads
refuses('KB in-range TODO: range 1-1400 includes galleon arrow f1376 -> boats_map TODO refuses',
        lambda: C.plan_scope(base, 1, 1400, SPANS), r'in-range TODO.*boats_map\.boats')
refuses('KB full unit 1-4084 refuses (boats_map/overlap in range)',
        lambda: C.plan_scope(base, 1, 4084, SPANS), r'boats_map\.boats')
b2 = copy.deepcopy(base); b2['render']['look'] = 'TODO_DUMP:x'
refuses('KB in-range TODO in a kept layer refuses by path', lambda: C.plan_scope(b2, 1, 842, SPANS), r'render\.look')
refuses('KB live spec (camera rig TODO) refuses C1 by name',
        lambda: C.plan_scope(U3, 1, 842, SPANS), r'camera\.rig\.controller')
b3 = copy.deepcopy(base); b3['leaders']['more_items'][0]['id'] = 'Leader | nosuch'
refuses('KB owner unknown to the dump refuses (never treated as off-screen)',
        lambda: C.plan_scope(b3, 1, 842, SPANS), r'not in the drawn-spans dump')
real = C._drawn_in
C._drawn_in = lambda spans, o, a, b: (o in spans) and False   # mutant: decision says "never drawn"
try:
    refuses('KB object drawn in range but skipped -> independent re-check refuses',
            lambda: C.plan_scope(base, 1, 842, SPANS), r'skipped row .* is drawn in')
finally:
    C._drawn_in = real
b4 = copy.deepcopy(base)
b4['boats_map']['boats'] = [{'boat': 'galleon', 'angle_deg': 1, 'length': 1}]
sp4, rep4 = C.plan_scope(b4, 1, 842, SPANS)
ok('filled boats rows of skipped arrows are dropped and declared', sp4['boats_map']['boats'] == []
   and 'boats_map.boats' in [s['row'] for s in rep4['skipped']])
for bad in ('842', '0-10', '10-5', 'a-b', ''):
    refuses('KB parse_range %r' % bad, lambda bad=bad: C.parse_range(bad), r'range')

# 3. POST_BUILD rows are truly not consumed by kit code (else they must refuse)
srcs = [p for p in glob.glob(os.path.join(ROOT, 'kit', '*.py'))
        if not os.path.basename(p).startswith(('test_', 'chunk_scope'))]
# a READ is a subscript/get of the key (selftest_checks builds its own result dict(worst_px=...) -- a write, not a read)
hits = [(os.path.basename(p), k) for p in srcs for k in ('worst_px', 'intended_diff_frames')
        if re.search(r'''(\[\s*['"]%s['"]|get\(\s*['"]%s['"])''' % (k, k), open(p, encoding='utf-8', errors='replace').read())]
ok('POST_BUILD rows read by no kit module', not hits, hits)

# 4. Unit 2: a spec with no arrows/leaders is unchanged by any range (no-op), so Unit 2 builds as before
U2 = load(os.path.join(ROOT, 'unit2-build', 'spec'))
sp2, rep2 = C.plan_scope(U2, 1, 2748, {})
ok('Unit 2 full range: identical spec, nothing skipped', sp2 == U2 and rep2['skipped'] == [] and not rep2['post_build_rows'])

# 5. writer: never over the source; scoped copy next to spec (hub fill found), SCOPE.json written
refuses('KB refuses to write scoped spec over the source',
        lambda: C.scope_spec(os.path.join(ROOT, 'unit3-build', 'spec'), 1, 842,
                             os.path.join(ROOT, 'unit3-build', 'dump'), out_dir=os.path.join(ROOT, 'unit3-build', 'spec')),
        r'over the source')

print('TEST chunk_scope %s (%d failed)' % ('PASS' if not FAIL else 'FAIL', len(FAIL)))
sys.exit(1 if FAIL else 0)
