import copy, json, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import arrow_seat as S, arrow_pair as PR
live = json.load(open(os.path.join(PROJ, 'unit3-build/spec/arrows.json')))['history_axis']
print('live spec:', [(e['id'], e['shaft_d'], e['length'], e['surface_z'], e.get('clearance'), e['overlap']) for e in live])

def seat_rec(e):
    p = S.plan_arrow(e)
    return dict(id=e['id'], shaft_d=e['shaft_d'], length=e['length'], overlap=copy.deepcopy(e['overlap']),
                head_len=p['head_len'], head_base_d=p['head_base_d'], axis_z=p['axis_z'],
                surface_z=e['surface_z'], clearance=e.get('clearance', 0.0))
def world_rec(e):
    hl, hb = S.expected_head(e['shaft_d'], e['length'], e['overlap'], e['id'])
    return dict(name=e['id'], shaft_d=e['shaft_d'], length=e['length'], overlap=copy.deepcopy(e['overlap']),
                sizing='world', life=(1, 2), fcurves=[], dims={1: [hb, hb, hl], 2: [hb, hb, hl]})

# OLD construction (the failing one): synthetic pair6 seat/world (SD6=0.014, L6=0.5, TR6=0.086, static overlap), id renamed only
hl, hb = S.standard_head(0.014, 0.5); rk = 0.612
old_seat = dict(id='', shaft_d=0.014, length=0.5, overlap={'factor':0.612,'mode':'shrink','source':'world_overlap','timing':'static'},
                head_len=hl*rk, head_base_d=hb*rk, surface_z=0.086, axis_z=0.086+hb*rk/2)
old_world = dict(name='', shaft_d=0.014, length=0.5, overlap=copy.deepcopy(old_seat['overlap']), sizing='world',
                 life=(10,15), fcurves=[], dims={f:[hb*rk,hb*rk,hl*rk] for f in range(10,16)})
old = PR.check_unit_arrows(live, [dict(old_seat, id=e['id']) for e in live], [dict(old_world, name=e['id']) for e in live])
print('OLD synthetic-record problems:', old)

seats = [seat_rec(e) for e in live]; worlds = [world_rec(e) for e in live]
print('derived seats:', seats)
new = PR.check_unit_arrows(live, seats, worlds)
print('DERIVED problems:', new)

# every seat record field mutated -> refused by name; bound fields also in world
fails = []
def mut(field, fn, where='seat'):
    ss, ww = copy.deepcopy(seats), copy.deepcopy(worlds)
    fn(ss[0] if where=='seat' else ww[0])
    r = PR.check_unit_arrows(live, ss, ww)
    print('mutate', where, field, '->', r[:1])
    if not r: fails.append((where, field))
mut('id', lambda r: r.update(id='B023 WRONG'))
mut('shaft_d', lambda r: r.update(shaft_d=0.014))
mut('shaft_d', lambda r: r.update(shaft_d=0.014), 'world')
mut('length', lambda r: r.update(length=r['length']*1.05))
mut('length', lambda r: r.update(length=r['length']*1.05), 'world')
ov = {'factor':0.612,'mode':'shrink','source':'world_overlap','timing':'static'}
mut('overlap', lambda r: r.update(overlap=dict(ov)))
mut('overlap', lambda r: r.update(overlap=dict(ov)), 'world')
mut('head_len', lambda r: r.update(head_len=r['head_len']*1.1))
mut('head_base_d', lambda r: r.update(head_base_d=r['head_base_d']*1.1))
mut('axis_z', lambda r: r.update(axis_z=r['axis_z']+0.01))
mut('surface_z', lambda r: r.update(surface_z=r['surface_z']+0.01))
mut('clearance', lambda r: r.update(clearance=r['clearance']+0.01))
for f in ('shaft_d','length','overlap','surface_z'):
    mut(f+' missing', lambda r, f=f: r.pop(f, None))
# clearance absent = shared 0.0 default on both sides (arrow_pair SEAT_BOUND); with a non-zero spec clearance it refuses
ss = copy.deepcopy(seats); ss[0].pop('clearance')
print('mutate seat clearance missing (spec 0.0) ->', PR.check_unit_arrows(live, ss, worlds))
live_cl = copy.deepcopy(live); live_cl[0]['clearance'] = 0.01
r = PR.check_unit_arrows(live_cl, ss, worlds)
print('mutate seat clearance missing (spec 0.01) ->', r[:1])
if not r: fails.append(('seat','clearance missing vs spec 0.01'))
# TODO skeleton still refused by name
todo = copy.deepcopy(live)
for e in todo: e['shaft_d'] = 'TODO_DUMP:unit3-build/dump/dump-v6.json'
print('TODO problems:', PR.check_unit_arrows(todo, seats, worlds))
print('FAILS', fails)
assert old and 'shaft_d differs' in old[0], 'known-bad must reproduce'
assert new == [] and not fails
print('PROBE PASS')
