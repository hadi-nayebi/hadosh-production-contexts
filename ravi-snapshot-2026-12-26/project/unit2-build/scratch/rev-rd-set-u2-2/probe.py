"""REV-RD-SET-U2-2 probe: check verdict vs build_unit.py L1_sets semantics.
Build model (kit/build_unit.py L1_sets): base collection linked once; each
rigid_movers entry instances exactly ONE collection:
cname = v.get('collection') or v['how'].split("'")[1]. Key g is unused.
Draws: 'Workshop set'->{sign,tray}, 'Back bench sign'->{sign},
'Ceramic tray'->{tray}, 'Workshop environment'->{}."""
import copy, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import check_set_link as c
spec0 = json.load(open(os.path.join(ROOT, 'unit2-build/spec/sets.json')))
DRAWS = {'Workshop set': {'bench_sign','tray'}, 'Back bench sign': {'bench_sign'},
         'Ceramic tray': {'tray'}, 'Workshop environment': set()}
def build_draws(coll, movers):
    counts = {a: 0 for a in ('bench_sign','tray')}
    for a in DRAWS.get(coll, set()): counts[a] += 1
    if not isinstance(movers, dict): return None  # build .items() crashes
    for g, v in movers.items():
        if not isinstance(v, dict): return None    # build v.get crashes
        cname = v.get('collection')
        if not cname:
            how = v.get('how') or ''
            parts = how.split("'")
            if len(parts) < 3: return None          # build IndexError
            cname = parts[1]
        for a in DRAWS.get(cname, set()): counts[a] += 1
    return counts
S={'collection':'Back bench sign','members':['s']}; T={'collection':'Ceramic tray','members':['t']}
cases = {
 'U2 decision: set, no movers': ('Workshop set', {}),
 'set + both movers': ('Workshop set', {'bench_sign':S,'tray':T}),
 'set + renamed sign': ('Workshop set', {'sign2':S}),
 'set + whole-set mover': ('Workshop set', {'set2':{'collection':'Workshop set','members':['x']}}),
 'set + whole-set mover via how': ('Workshop set', {'set2':{'how':"asset collection 'Workshop set' linked",'members':['x']}}),
 'env + both movers (U1 form)': ('Workshop environment', {'bench_sign':S,'tray':T}),
 'env + key/collection mismatch (bench_sign key, tray collection)':
   ('Workshop environment', {'bench_sign':{'collection':'Ceramic tray','members':['t']}}),
 'env + one mover, how quotes tray then sign':
   ('Workshop environment', {'m':{'how':"asset collection 'Ceramic tray' plus 'Back bench sign'",'members':['t']}}),
 'env + one mover, collection sign + how quotes tray':
   ('Workshop environment', {'m':{'collection':'Back bench sign','how':"asset collection 'Ceramic tray' linked",'members':['s']}}),
 'env + key-only bench_sign, other collection + tray mover':
   ('Workshop environment', {'bench_sign':{'collection':'05 terminal & keyboard','members':['x']},'tray':T}),
 'env + whole-set mover': ('Workshop environment', {'set2':{'collection':'Workshop set','members':['x']}}),
 'env + renamed both': ('Workshop environment', {'a':S,'b':T}),
 'set + env mover (env twice, sign/tray once)':
   ('Workshop set', {'env2':{'collection':'Workshop environment','members':['x']}}),
}
bad = 0
for name,(coll,movers) in cases.items():
    m = copy.deepcopy(spec0); m['library']['collection']=coll
    m['groups']['rigid_movers']=copy.deepcopy(movers)
    probs = c.problems(m); draws = build_draws(coll, movers)
    exactly_once = draws == {'bench_sign':1,'tray':1}
    agree = (probs == []) == exactly_once
    if not agree: bad += 1
    print(('AGREE ' if agree else 'MISMATCH ') + name)
    print('   check:', 'PASS' if not probs else probs)
    print('   build draws:', draws)
print('mismatches:', bad, 'of', len(cases))
