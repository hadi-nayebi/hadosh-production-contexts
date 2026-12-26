import copy, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import preflight_build as P

U2 = os.path.join(ROOT, 'unit2-build', 'spec')
U1 = os.path.join(ROOT, 'unit1-build', 'spec')

def full(spec, mutate):
    tmp, dst = P._mutated(spec, mutate)
    try:
        return P.run_preflight(dst)  # execute=True
    finally:
        import shutil; shutil.rmtree(tmp, ignore_errors=True)

def show(label, rep, needles):
    print(label, 'ok=', rep['ok'])
    for layer, needle in needles:
        hits = [x for x in rep['rows'].get(layer, []) if needle in x]
        print('  ', layer, repr(needle), 'NAMED' if hits else '*** NOT NAMED ***',
              hits[:1])

# A: combined invalid enum values, full preflight
def badA(dst):
    P._edit(dst, 'render.json', lambda d: (d.__setitem__('look', 'Medium Contrast'),
                                           d['world'].__setitem__('color', [float('inf'), 0, 0])))
    P._edit(dst, 'camera.json', lambda d: d['rig'].update(
        track='track_negative_z', up='UP_W', constraint='track_to'))
show('A invalid enums full', full(U2, badA),
     [('L0_render', 'not a view_settings.look value'),
      ('L0_render', 'world.color is not exactly 3'),
      ('L6_camera', 'track_axis vocabulary'),
      ('L6_camera', 'up_axis vocabulary'),
      ('L6_camera', 'rig constraint vocabulary')])

# B: valid controls full (U1: constraint declared TRACK_TO, up UP_Z, track TRACK_X)
def goodB(dst):
    P._edit(dst, 'camera.json', lambda d: d['rig'].update(
        track='TRACK_X', up='UP_Z', constraint='TRACK_TO'))
    P._edit(dst, 'render.json', lambda d: d['world'].__setitem__('color', [0.1, 0.2, 0.3]))
rep = full(U1, goodB)
print('B valid controls full ok=', rep['ok'], rep['problems'][:4])

# C: look spellings static
S = P._load_spec(U2)
for v in ('none', 'None ', 'NONE', 'AgX - Punchy', '', None, 0):
    s = copy.deepcopy(S); s['render']['look'] = v
    print('C look', repr(v), [x for x in P._probe_L0(s) if 'look' in x][:1])
for v in ('TRACK_NEGATIVE_Z', 'TRACK_W', ''):
    s = copy.deepcopy(S); s['camera']['rig']['track'] = v
    print('C track', repr(v), [x for x in P._probe_L6(s) if 'track' in x][:1])
# up declared invalid under DAMPED_TRACK (U2 live constraint)
s = copy.deepcopy(S); s['camera']['rig']['up'] = 'FOO'
print('C up FOO under DAMPED_TRACK', [x for x in P._probe_L6(s) if 'up_axis' in x])

# D: duplicate identity shapes static (_probe_L4)
def row(kind, **kw):
    r = dict(owner='Obj', owner_kind='OBJECT', path='location', index=0, action='A')
    r.update(kw)
    if kind == 'keyed':
        r['keys'] = [dict(co=[1, 0.0], hl=[1, 0.0], hr=[1, 0.0], ipo='CONSTANT')]
    elif kind == 'static':
        r['value'] = 0.5
    return r
def dup(label, channels, static):
    s = {'anim': {'channels': channels, 'static': static}}
    print('D', label, [x for x in P._probe_L4(s) if 'duplicat' in x])
dup('keyed+static same triple', [row('keyed')], [row('static')])
dup('static in channels then keyed', [row('static'), row('keyed')], [])
dup('keyed then static in channels', [row('keyed'), row('static')], [])
dup('static+static diff lists', [row('static')], [row('static')])
dup('same triple diff owner_kind OBJECT vs MATERIAL',
    [row('keyed')], [row('static', owner_kind='MATERIAL')])
dup('same triple diff owner_kind DATA vs OBJECT keyed+keyed',
    [row('keyed'), row('keyed', owner_kind='DATA')], [])
dup('diff index control', [row('keyed')], [row('static', index=1)])
dup('replaced_by control', [row('keyed')], [row('static', replaced_by='X')])
dup('keys=[] row + static same triple',
    [dict(row('none'), keys=[])], [row('static')])
dup('keys+value row + static same triple',
    [dict(row('keyed'), value=9.9)], [row('static')])
dup('three rows same triple', [row('keyed'), row('static'), row('keyed')], [])
# bool index (True == 1 hash) vs index 1
dup('bool index True vs index 1', [row('keyed', index=True)], [row('static', index=1)])
print('D bool index problems', P._probe_L4({'anim': {'channels': [row('keyed', index=True)], 'static': []}}))
