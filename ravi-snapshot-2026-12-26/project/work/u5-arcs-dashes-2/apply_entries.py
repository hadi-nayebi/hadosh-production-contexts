"""U5-ARCS-DASHES-2: consumer declarations in intended-differences.json, compare
vocabulary (unit6-build/compare_u6.py bucket logic): gen_only = GEN must draw +
alpha>0 every judged frame in span, ref does not draw it; removed_v6/
must_not_draw_gen = ref may draw, GEN must not. Spans are GEN frames, census.py:
ref drawn = pres==1 and max column norm > 1e-3, retimed v7->GEN."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'unit5-build/spec/intended-differences.json')
raw = open(p).read(); d = json.loads(raw)
if json.dumps(d, indent=1, ensure_ascii=False) + '\n' != raw:
    sys.exit('roundtrip mismatch: refusing to rewrite intended-differences.json')
assert 'entries' not in d, 'entries already present'
BOATS = ['canoe', 'carrack', 'coracle', 'cutter', 'galleon', 'houseboat', 'hovercraft',
         'kayak', 'longship', 'runabout', 'speedboat', 'trireme', 'yacht']
E = []
def add(obj, span, kind, reason):
    E.append({'object': obj, 'channel': 'presence', 'span_gen': span, 'kind': kind, 'reason': reason})
for b in BOATS:
    add('Arc | %s' % b, [1814, 2155], 'gen_only',
        'U5-ARCS-DASHES kit GN Bezier arc FAR->tip replacing v7 Arc | %s 0-32 rods '
        '(only segment 32 compare-drawn); alpha 1 in span' % b)
    add('Arc | %s 32' % b, [1814, 2155], 'removed_v6/must_not_draw_gen',
        'v7 arc front segment replaced by kit Arc | %s; ref drawn GEN 1814-2155, GEN drops it' % b)
    add('Dash | %s' % b, [1715, 1942], 'gen_only',
        'U5-ARCS-DASHES FA-J32 GN screen-constant dashes FAR->tip overlaying shaft/arc as v7; '
        'alpha endpoints 0.0015 (gen_only alpha>0 rule)')
    add('Glow run | %s' % b, [1, 1612], 'removed_v6/must_not_draw_gen',
        'same-name kit glow tube: ref pres+scale all frames at alpha 0 outside GEN 1613-1654, '
        'GEN hide_render there')
    add('Glow run | %s' % b, [1655, 3380], 'removed_v6/must_not_draw_gen',
        'same-name kit glow tube: ref pres+scale all frames at alpha 0 outside GEN 1613-1654, '
        'GEN hide_render there')
for nm in ('landed-size-plus', 'landed-size-minus', 'landed-history-plus',
           'landed-history-minus', 'landed-speed-plus', 'landed-speed-minus'):
    add('Axis dash | %s' % nm, [3219, 3380], 'gen_only',
        'U5-ARCS-DASHES landed half-axis O +/- 1.5L FA-J32 GN dashes; alpha start 0.0015 '
        '(gen_only alpha>0 rule)')
add('Mean • shaft edge', [2446, 3380], 'removed_v6/must_not_draw_gen',
    'v7 mean shaft outline replaced by kit Mean • shaft tube; GEN drops the edge')
add('Mean • tip edge', [1, 3355], 'removed_v6/must_not_draw_gen',
    'v7 mean tip outline replaced by kit Mean • head; ref drawn GEN 1-3355 (alpha 0 to 2445), GEN drops it')
add('Arrow base | Mean • head', [1, 2445], 'removed_v6/must_not_draw_gen',
    'v7 mean head base, no kit equivalent; ref drawn at alpha 0, GEN drops it')
add('Arrow base | Mean • head', [2447, 3355], 'removed_v6/must_not_draw_gen',
    'v7 mean head base, no kit equivalent; GEN drops it')
add('Mean • head', [1, 2445], 'removed_v6/must_not_draw_gen',
    'same-name kit mean head: ref drawn at alpha 0 before entrance, GEN hide_render to GEN 2446')
d['entries'] = E
d['_status'] += '; entries added U5-ARCS-DASHES-2 (bend-piece consumer declarations)'
open(p, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
import collections
print('entries', len(E), collections.Counter(e['kind'] for e in E))
