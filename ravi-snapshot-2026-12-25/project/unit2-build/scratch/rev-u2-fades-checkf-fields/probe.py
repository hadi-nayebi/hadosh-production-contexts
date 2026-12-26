import copy, json, sys
sys.path.insert(0, 'unit2-build')
from roundtrip import validate_fades
L = lambda n: json.load(open('unit2-build/spec/%s.json' % n))
fades, f18 = L('fades'), L('fades18')
intended, order = L('intended-differences'), L('INDEX')['order']
anim = L('anim'); layout = L('layout')
owners = sorted({c['owner'] for c in anim['channels'] if c.get('replaced_by') == 'U2-DISSOLVE'})
children = {}
for n, o in layout['objects'].items():
    children.setdefault(o['parent'], []).append(n)
V = lambda b: validate_fades(b, f18, owners, children, intended, order)
print('live:', V(copy.deepcopy(fades)))
cases = [
 ("path 'Driver'", lambda b: b['groups'][0].update(path='Driver')),
 ("path 'driver '", lambda b: b['groups'][0].update(path='driver ')),
 ("path 1", lambda b: b['groups'][0].update(path=1)),
 ("path None", lambda b: b['groups'][0].update(path=None)),
 ("hide_after 'true'", lambda b: b['groups'][0].update(hide_after='true')),
 ("hide_after None", lambda b: b['groups'][0].update(hide_after=None)),
 ("alpha reversed", lambda b: b['measured_alpha'].update(alpha=b['measured_alpha']['alpha'][::-1])),
 ("alpha rotated 1f", lambda b: b['measured_alpha'].update(alpha=b['measured_alpha']['alpha'][1:] + [1.0])),
 ("alpha 17 values", lambda b: b['measured_alpha']['alpha'].append(1.0)),
 ("alpha string elem", lambda b: b['measured_alpha']['alpha'].__setitem__(3, '0.1')),
 ("alpha >1", lambda b: b['measured_alpha']['alpha'].__setitem__(15, 1.5)),
 ("measured_alpha list", lambda b: b.update(measured_alpha=[1453, 1468])),
 ("frames extra", lambda b: b['measured_alpha'].update(frames=[1453, 1468, 1469])),
 ("alpha perturbed 1e-4", lambda b: b['measured_alpha']['alpha'].__setitem__(8, b['measured_alpha']['alpha'][8] + 1e-4)),
]
ok = True
for name, mut in cases:
    b = copy.deepcopy(fades); mut(b); p = V(b)
    print(('FAIL-as-wanted' if p else 'SILENT PASS !!'), name, '->', p[0][:90] if p else '')
    ok = ok and bool(p)
print('ALL CAUGHT' if ok else 'HOLE FOUND')
