import copy, json, math, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import test_arrow_logic as T
import arrow_pair as PR
live = json.load(open(os.path.join(PROJ, 'unit3-build/spec/arrows.json')))['history_axis']
def judge(entries):
    return PR.check_unit_arrows(entries, [T._seat_rec6(e) for e in entries], [T._world_rec6(e) for e in entries])
print('live derived:', judge(live))
# derivation follows spec, not hand copy: change every bound value
m = copy.deepcopy(live)
for e in m: e.update(shaft_d=0.02, length=1.1, surface_z=0.05, clearance=0.01)
print('mutated spec values derived:', judge(m))
# static overlap declared
m = copy.deepcopy(live)
for e in m: e['overlap'] = {'factor':0.612,'mode':'shrink','source':'world_overlap','timing':'static'}
print('static overlap derived:', judge(m))
# episode overlap: README named limit says fails loudly, not silently
m = copy.deepcopy(live)
for e in m: e['overlap'] = {'factor':0.612,'mode':'shrink','source':'world_overlap','timing':'episode','span':[10,15]}
try: print('episode overlap derived:', judge(m))
except Exception as ex: print('episode overlap derived: RAISED', type(ex).__name__, ex)
# clearance missing in spec
m = copy.deepcopy(live)
for e in m: e.pop('clearance', None)
print('clearance missing spec derived:', judge(m))
# dims order swapped vs gate_records [hl,hb,hb]
seats=[T._seat_rec6(e) for e in live]; worlds=[T._world_rec6(e) for e in live]
print('world dims:', worlds[0]['dims'])
w2=copy.deepcopy(worlds)
for w in w2: w['dims']={f:[v[2],v[0],v[1]] for f,v in w['dims'].items()}
print('dims rotated [hl,hb,hb]:', PR.check_unit_arrows(live, seats, w2))
w3=copy.deepcopy(worlds)
for w in w3: w['dims']={f:[v[0]*2,v[1],v[2]] for f,v in w['dims'].items()}
print('dims x doubled:', PR.check_unit_arrows(live, seats, w3))
# second entry stale (mutations in test only touch entry 0)
s2=copy.deepcopy(seats); s2[1]['shaft_d']=0.014
print('second entry stale shaft_d:', PR.check_unit_arrows(live, s2, worlds)[:1])
# TODO / NaN live spec through derivation (fail closed?)
for label, val in (('TODO', 'TODO_DUMP:x'), ('NaN', float('nan')), ('bool', True), ('missing-length', None)):
    m=copy.deepcopy(live)
    if label=='missing-length':
        for e in m: e.pop('length')
    else:
        for e in m: e['shaft_d']=val
    try: print(label, 'spec derived:', judge(m)[:2])
    except Exception as ex: print(label, 'spec derived: RAISED', type(ex).__name__, str(ex)[:120])
m = copy.deepcopy(live)
for e in m: e['overlap'] = {'factor':0.612,'mode':'shrink','source':'world_overlap','timing':'episode'}
try: print('episode overlap (real shape) derived:', judge(m))
except Exception as ex: print('episode overlap (real shape) derived: RAISED', type(ex).__name__, ex)
