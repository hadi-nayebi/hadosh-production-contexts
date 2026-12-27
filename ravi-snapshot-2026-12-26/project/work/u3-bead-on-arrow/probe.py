"""U3-BEAD-ON-ARROW hostile probes: declared_arrow_children + chunk scoping.
Run from PROJ: python3 work/u3-bead-on-arrow/probe.py"""
import copy, json, os, sys
sys.path.insert(0, 'kit')
import arrow_layer as AL
import chunk_scope as CS

arrows = json.load(open('unit3-build/spec/arrows.json'))
arrows['overlap_episodes'] = []   # scoped form; live TODO string is U3-SPEC-FILL's, chunk_scope clears it
boats = json.load(open('unit3-build/spec/boats_map.json'))
sets = json.load(open('unit3-build/spec/sets.json'))
hub = sets['grid']['instance']['origin']
plans = AL.plan_arrows(arrows, boats, hub)
kids = AL.declared_arrow_children(arrows, plans)
assert len(kids) == 1 and kids[0]['object'] == 'Shimmer bead | speedboat | rim', kids
print('honest arrow_children PASS', kids[0]['object'], '->', kids[0]['parent'])

def bad(mut, why):
    a = copy.deepcopy(arrows); mut(a)
    try:
        AL.plan_arrows(a, boats, hub)
    except AL.LayerError as e:
        print('refused by name (%s): %s' % (why, str(e)[:110])); return
    raise AssertionError('accepted known-bad: ' + why)

bad(lambda a: a['arrow_children'][0].update(parent='Vector | kayak'), 'wrong parent')
bad(lambda a: a['arrow_children'][0].update(arrow='nope'), 'unknown arrow')
bad(lambda a: a['arrow_children'].append(dict(a['arrow_children'][0])), 'duplicate child')
bad(lambda a: a['arrow_children'][0].update(mpi=[[1e-5,0,0,0],[0,1e-5,0,0],[0,0,1e-5,0],[0,0,0,1]]), 'pop-scale mpi')
bad(lambda a: a['arrow_children'][0].update(mpi=[[-1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]), 'reflected mpi')
bad(lambda a: a['arrow_children'][0].update(mpi=[[float('nan'),0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]), 'NaN mpi')
bad(lambda a: a['arrow_children'][0].pop('reason'), 'missing reason')
bad(lambda a: a['arrow_children'][0].update(extra=1), 'unknown key')
bad(lambda a: a.update(arrow_children='bead'), 'container not a list')
bad(lambda a: a['arrow_children'][0].update(object=''), 'empty object')

# chunk scoping: c01 range (no map arrow drawn) drops the bead child by name;
# c06 range keeps it. Spans fixture: only speedboat rig drawn 3462-4084.
spec = {'arrows': copy.deepcopy(arrows), 'boats_map': copy.deepcopy(boats)}
spans = {}
for aid in [it['id'] for it in arrows['map_arrows']['items']]:
    spans['Vector | ' + aid] = [(3462, 4084)] if aid == 'speedboat' else [(1303, 2188)]
    spans['Shaft | ' + aid] = spans['Vector | ' + aid]
    spans['Head | ' + aid] = spans['Vector | ' + aid]
    spans['Length | ' + aid] = spans['Vector | ' + aid]
    spans['Arrowhead | ' + aid] = spans['Vector | ' + aid]
sp, rep = CS.plan_scope(copy.deepcopy(spec), 1, 842, spans)
assert sp['arrows']['arrow_children'] == [], sp['arrows']['arrow_children']
assert any('arrow_children' in r['row'] for r in rep['skipped']), rep['skipped']
print('scope c01 drops arrow child by name PASS')
sp, rep = CS.plan_scope(copy.deepcopy(spec), 3462, 4084, spans)
assert len(sp['arrows']['arrow_children']) == 1, sp['arrows']['arrow_children']
print('scope c06 keeps arrow child PASS')
print('PROBE ALL PASS')
